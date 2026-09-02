// Export complete Listing reference evidence for the post-recovery linker map.
// Read-only; no decompilation, type inference, or library reclassification.
// @category SubmarineTitans.Audit
// @author OpenAI

import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;

public class STLinkSurfaceAnalyzer extends GhidraScript {
    private Path out;
    private final Map<String, String> hashes = new TreeMap<>();

    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 1)
            throw new IllegalArgumentException("Usage: STLinkSurfaceAnalyzer.java <output-directory>");
        out = Path.of(getScriptArgs()[0]);
        Files.createDirectories(out);
        long modification = currentProgram.getModificationNumber();
        // The same open read-only Program supplies both the fingerprint and graph.
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        Path fingerprint = out.resolve(currentProgram.getName()).resolve("program_semantic.sha256");
        String semantic = Files.readString(fingerprint).trim();
        List<String> rows = new ArrayList<>();
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
            AddressRangeIterator ranges = f.getBody().getAddressRanges();
            while (ranges.hasNext()) {
                AddressRange r = ranges.next();
                rows.add(row(a(f.getEntryPoint()), a(r.getMinAddress()), a(r.getMaxAddress())));
            }
        }
        write("function_ranges.tsv", "function\tstart\tend", rows);
        rows.clear();
        for (Data d : currentProgram.getListing().getDefinedData(true)) {
            monitor.checkCancelled();
            rows.add(row(a(d.getAddress()), d.getLength(), d.getDataType().getPathName()));
        }
        write("data_ranges.tsv", "address\tlength\ttype", rows);
        rows.clear();
        ReferenceManager rm = currentProgram.getReferenceManager();
        List<String> indexed = new ArrayList<>();
        AddressIterator sources = rm.getReferenceSourceIterator(currentProgram.getMemory(), true);
        while (sources.hasNext()) {
            monitor.checkCancelled();
            Address from = sources.next();
            for (Reference ref : rm.getReferencesFrom(from)) {
                Address to = ref.getToAddress();
                if (!to.isMemoryAddress() && !to.isExternalAddress()) continue;
                // Retain intra-function edges too: consumers can distinguish shared tails,
                // interior code pointers, jump tables, and ordinary internal flow.
                rows.add(row(a(from), a(to), ref.getReferenceType(), ref.getOperandIndex(),
                    ref.getSource()));
                Instruction ins = currentProgram.getListing().getInstructionAt(from);
                Data data = currentProgram.getListing().getDefinedDataContaining(to);
                if (ins != null && data != null && ref.getOperandIndex() >= 0) {
                    String operand = ins.getDefaultOperandRepresentation(ref.getOperandIndex());
                    if (operand.contains("[") && operand.matches(".*\\b(?:EAX|EBX|ECX|EDX|ESI|EDI|EBP|ESP)\\b.*"))
                        indexed.add(row(a(from), a(data.getAddress()), operand));
                }
            }
        }
        write("references.tsv", "from\tto\tkind\toperand\tprovenance", rows);
        write("indexed_data.tsv", "address\tdata\toperand", indexed);
        rows.clear();
        for (Instruction ins : currentProgram.getListing().getInstructions(true)) {
            if (!ins.getFlowType().isComputed() ||
                !(ins.getFlowType().isCall() || ins.getFlowType().isJump()) ||
                ins.getMnemonicString().startsWith("INT")) continue;
            Function f = currentProgram.getFunctionManager().getFunctionContaining(ins.getAddress());
            List<String> targets = new ArrayList<>();
            for (Address target : ins.getFlows()) targets.add(a(target));
            Collections.sort(targets);
            rows.add(row(f == null ? "" : a(f.getEntryPoint()), a(ins.getAddress()),
                ins.getFlowType(), String.join("|", targets), ins));
        }
        write("computed_flows.tsv", "function\taddress\tkind\tknown_targets\tinstruction", rows);
        rows.clear();
        ExternalManager em = currentProgram.getExternalManager();
        // getExternalLocations(library) omits locations moved into child
        // namespaces by the demangler; enumerate all external symbols instead.
        SymbolIterator externalSymbols = currentProgram.getSymbolTable().getAllSymbols(true);
        while (externalSymbols.hasNext()) {
            Symbol symbol = externalSymbols.next();
            if (symbol.isExternal()) {
                ExternalLocation loc = em.getExternalLocation(symbol);
                if (loc == null) continue;
                rows.add(row(a(loc.getExternalSpaceAddress()), a(loc.getAddress()), loc.getLibraryName(),
                    loc.getLabel(), loc.isFunction() ? "function" : "data"));
            }
        }
        write("imports.tsv", "external\tassociated_address\tlibrary\tname\tkind", rows);
        // Parse the accepted image's PE32 entry and TLS roots, not a name or fixed ST RVA.
        Address image = currentProgram.getImageBase();
        if (u16(image) != 0x5a4d) throw new IllegalStateException("Missing DOS header");
        Address pe = image.add(u32(image.add(0x3c)));
        if (u32(pe) != 0x4550 || u16(pe.add(4)) != 0x14c || u16(pe.add(24)) != 0x10b)
            throw new IllegalStateException("Expected PE32 i386 image");
        rows.clear();
        rows.add(row(a(image.add(u32(pe.add(40)))), "pe_entry", "PE32 AddressOfEntryPoint"));
        long directoryCount = u32(pe.add(24 + 92));
        List<String> imports = new ArrayList<>();
        long importRva = u32(pe.add(24 + 96 + 8));
        if (importRva != 0) {
            Address descriptor = image.add(importRva);
            boolean end = false;
            for (int i = 0; i < 4096; i++, descriptor = descriptor.add(20)) {
                long lookup = u32(descriptor), name = u32(descriptor.add(12)), iat = u32(descriptor.add(16));
                if (lookup == 0 && name == 0 && iat == 0) { end = true; break; }
                if (lookup == 0) lookup = iat;
                String dll = cstring(image.add(name));
                boolean terminated = false;
                for (int j = 0; j < 65536; j++) {
                    long value = u32(image.add(lookup + j * 4L));
                    if (value == 0) { terminated = true; break; }
                    Address slot = image.add(iat + j * 4L);
                    String label = (value & 0x80000000L) != 0 ? "ordinal:" + (value & 0xffff) :
                        cstring(image.add(value + 2));
                    List<String> targets = new ArrayList<>();
                    for (Reference ref : rm.getReferencesFrom(slot))
                        if (ref.getToAddress().isExternalAddress()) targets.add(a(ref.getToAddress()));
                    Collections.sort(targets);
                    imports.add(row(a(slot), dll, label, String.join("|", targets)));
                }
                if (!terminated) throw new IllegalStateException("Unterminated PE import lookup");
            }
            if (!end) throw new IllegalStateException("Unterminated PE import descriptors");
        }
        write("pe_imports.tsv", "iat_address\tlibrary\tname\texternal_targets", imports);
        if (directoryCount > 9) {
            long tlsRva = u32(pe.add(24 + 96 + 9 * 8));
            if (tlsRva != 0) {
                Address tls = image.add(tlsRva);
                rows.add(row(a(tls), "tls_directory", "PE32 TLS data directory"));
                long callbacks = u32(tls.add(12));
                if (callbacks != 0) {
                    Address slot = image.getNewAddress(callbacks);
                    boolean terminated = false;
                    for (int i = 0; i < 4096; i++, slot = slot.add(4)) {
                        long target = u32(slot);
                        if (target == 0) { terminated = true; break; }
                        rows.add(row(a(image.getNewAddress(target)), "tls_callback", "TLS callback at " + a(slot)));
                    }
                    if (!terminated) throw new IllegalStateException("Unterminated TLS callback array");
                }
            }
        }
        write("roots.tsv", "address\trole\tevidence", rows);
        // Relocations prove address-bearing storage, not that each value is executable.
        rows.clear();
        var relocations = currentProgram.getRelocationTable().getRelocations();
        while (relocations.hasNext()) {
            var relocation = relocations.next();
            Address slot = relocation.getAddress();
            int type = relocation.getType();
            if (type != 3) continue; // IMAGE_REL_BASED_HIGHLOW for this validated i386 image
            Address target = image.getNewAddress(u32(slot));
            rows.add(row(a(slot), a(target), type, currentProgram.getMemory().contains(target)));
        }
        write("relocations.tsv", "address\ttarget\ttype\tmapped", rows);
        if (modification != currentProgram.getModificationNumber())
            throw new IllegalStateException("Program changed during read-only linker inventory");
        rows.clear();
        rows.add(row("schema", "st-link-machine-v1"));
        rows.add(row("program_semantic_sha256", semantic));
        rows.add(row("executable_sha256", currentProgram.getExecutableSHA256()));
        rows.add(row("analyzer_sha256", hash(Files.readAllBytes(getSourceFile().getFile(false).toPath()))));
        for (var item : hashes.entrySet()) rows.add(row(item.getKey(), item.getValue()));
        write("manifest.tsv", "key\tvalue", rows);
        println("Linker machine evidence complete (read-only, no decompilation): " + out);
    }

    private int u16(Address address) throws Exception {
        return Short.toUnsignedInt(currentProgram.getMemory().getShort(address));
    }
    private String cstring(Address address) throws Exception {
        StringBuilder text = new StringBuilder();
        for (int i = 0; i < 4096; i++) {
            int value = Byte.toUnsignedInt(currentProgram.getMemory().getByte(address.add(i)));
            if (value == 0) return text.toString();
            if (value < 32 || value > 126) throw new IllegalStateException("Non-ASCII PE import name");
            text.append((char)value);
        }
        throw new IllegalStateException("Unterminated PE import name");
    }
    private long u32(Address address) throws Exception {
        return Integer.toUnsignedLong(currentProgram.getMemory().getInt(address));
    }
    private String a(Address address) {
        return address == null ? "" : address.toString().toUpperCase(Locale.ROOT);
    }
    private String row(Object... cells) {
        List<String> text = new ArrayList<>();
        for (Object cell : cells) text.add(String.valueOf(cell).replaceAll("[\\t\\r\\n]+", " "));
        return String.join("\t", text);
    }
    private String hash(byte[] bytes) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }
    private void write(String name, String header, List<String> rows) throws Exception {
        Collections.sort(rows);
        byte[] bytes = (header + "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"))
            .getBytes(StandardCharsets.UTF_8);
        Path temporary = out.resolve("." + name + ".tmp");
        Files.write(temporary, bytes);
        Files.move(temporary, out.resolve(name), StandardCopyOption.REPLACE_EXISTING);
        hashes.put(name, hash(bytes));
    }
}
