// Opt-in, read-only reference decompilation of an exact receipt-bound library scope.
// Listing types remain quarantined: this is not an ABI or recovery acceptance gate.
// @category SubmarineTitans.Export
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;

public class STLibraryBodyExport extends GhidraScript {
    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2)
            throw new IllegalArgumentException("Usage: STLibraryBodyExport.java <verified-scope> <empty-staging>");
        Path scopePath = Path.of(getScriptArgs()[0]), out = Path.of(getScriptArgs()[1]);
        if (Files.exists(out)) throw new IllegalArgumentException("Body staging must not already exist");
        Files.createDirectories(out);
        long modification = currentProgram.getModificationNumber();
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        String semantic = Files.readString(out.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
        STLibraryScope scope = new STLibraryScope(scopePath, semantic);
        DecompInterface decompiler = new DecompInterface();
        // Do not load user GUI preferences; defaults plus this explicit profile are reproducible.
        decompiler.setOptions(new DecompileOptions());
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(true);
        decompiler.setSimplificationStyle("decompile");
        List<String> rows = new ArrayList<>();
        Map<String, String> hashes = new TreeMap<>();
        STLibraryViewFacts views = new STLibraryViewFacts();
        try {
            if (!decompiler.openProgram(currentProgram))
                throw new IllegalStateException(decompiler.getLastMessage());
            for (var item : scope.selected.entrySet()) {
                monitor.checkCancelled();
                Function f = getFunctionAt(toAddr(item.getKey()));
                Set<String> tags = new TreeSet<>();
                if (f != null) for (FunctionTag tag : f.getTags())
                    if (tag.getName().startsWith("LIBRARY_")) tags.add(tag.getName());
                if (f == null || f.isExternal() || !scope.includes(item.getKey(), tags))
                    throw new IllegalStateException("Library scope changed: " + item.getKey());
                println("Reference library body " + item.getKey() + " " + f.getName(true));
                DecompileResults result = decompiler.decompileFunction(f, 120, monitor);
                if (!result.decompileCompleted() || result.getDecompiledFunction() == null)
                    throw new IllegalStateException("Reference decompile failed at " + item.getKey() + ": " + result.getErrorMessage());
                String base = "functions/" + item.getKey() + "/";
                // Only trailing whitespace is normalized. No expression/ABI repair.
                write(out, base + "decomp.c", result.getDecompiledFunction().getC()
                    .replaceAll("(?m)[ \\t]+$", "").stripTrailing() + "\n", hashes);
                StringBuilder asm = new StringBuilder();
                for (Instruction ins : currentProgram.getListing().getInstructions(f.getBody(), true))
                    asm.append(ins.getAddress().toString().toUpperCase(Locale.ROOT)).append("  ").append(ins).append('\n');
                write(out, base + "disasm.txt", asm.toString(), hashes);
                views.collect(currentProgram, f, result);
                rows.add(row(item.getKey(), item.getValue(), f.getName(true), f.getSignatureSource(),
                    f.getPrototypeString(false, false), result.getDecompiledFunction().getSignature(),
                    Objects.toString(result.getErrorMessage(), ""), "reference_only"));
            }
        }
        finally { decompiler.dispose(); }
        if (currentProgram.getModificationNumber() != modification)
            throw new IllegalStateException("Reference export modified Program");
        write(out, "functions.tsv", row("address", "family", "name", "signature_source", "listing_signature",
            "decompiler_signature", "decompiler_message", "trust") + "\n" + String.join("\n", rows) + "\n", hashes);
        write(out, "tokens.tsv", row("function", "line", "index", "kind", "text", "anchor", "opcode", "node", "variable", "type", "length", "field_offset") + "\n" + String.join("\n", views.tokens) + "\n", hashes);
        write(out, "high_ops.tsv", row("function", "anchor", "sequence", "opcode", "output", "inputs") + "\n" + String.join("\n", views.ops) + "\n", hashes);
        write(out, "image_spans.tsv", row("function", "anchor", "address", "name", "writable", "status", "length", "text", "reason") + "\n" + String.join("\n", views.images) + "\n", hashes);
        hashes.put("schema", "st-library-body-machine-v2");
        hashes.put("program_semantic_sha256", semantic);
        hashes.put("scope_manifest_sha256", STLibraryScope.sha(scopePath.resolve("manifest.json")));
        hashes.put("exporter_sha256", STLibraryScope.sha(getSourceFile().getFile(false).toPath()));
        hashes.put("scope_helper_sha256", STLibraryScope.sha(getSourceFile().getFile(false).toPath().resolveSibling("STLibraryScope.java")));
        hashes.put("view_facts_sha256", STLibraryScope.sha(getSourceFile().getFile(false).toPath().resolveSibling("STLibraryViewFacts.java")));
        hashes.put("profile", "default-options;decompile;C+syntax-tree;timeout=120");
        StringBuilder manifest = new StringBuilder(row("key", "value") + "\n");
        for (var item : hashes.entrySet()) manifest.append(row(item.getKey(), item.getValue())).append('\n');
        Files.writeString(out.resolve("manifest.tsv"), manifest, StandardCharsets.UTF_8);
        println("Reference library bodies: " + rows.size() + "; Program unchanged; ABI not accepted");
    }

    private void write(Path out, String name, String text, Map<String, String> hashes) throws Exception {
        Path path = out.resolve(name); Files.createDirectories(path.getParent());
        Files.writeString(path, text, StandardCharsets.UTF_8); hashes.put(name, STLibraryScope.sha(path));
    }

    private String row(Object... values) {
        List<String> cells = new ArrayList<>();
        for (Object value : values) cells.add("\"" + Objects.toString(value, "")
            .replace("\r", " ").replace("\n", " ").replace("\"", "\"\"") + "\"");
        return String.join("\t", cells);
    }
}
