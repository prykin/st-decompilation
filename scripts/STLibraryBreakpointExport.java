// Read-only scoped decompiler projection with machine-proved resumable INT3 semantics.
// @category SubmarineTitans.Export
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;

public class STLibraryBreakpointExport extends GhidraScript {
    private final Map<String, String> hashes = new TreeMap<>();
    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2)
            throw new IllegalArgumentException("Usage: STLibraryBreakpointExport.java <verified-scope> <empty-staging>");
        Path scopePath = Path.of(getScriptArgs()[0]), out = Path.of(getScriptArgs()[1]);
        if (Files.exists(out)) throw new IllegalArgumentException("Staging already exists");
        Files.createDirectories(out);
        long modification = currentProgram.getModificationNumber();
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        String semantic = Files.readString(out.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
        STLibraryScope scope = new STLibraryScope(scopePath, semantic);
        List<Function> functions = new ArrayList<>();
        for (String address : scope.selected.keySet()) {
            Function function = getFunctionAt(toAddr(address));
            Set<String> tags = new TreeSet<>();
            if (function != null) for (FunctionTag tag : function.getTags())
                if (tag.getName().startsWith("LIBRARY_")) tags.add(tag.getName());
            if (function == null || function.isExternal() || !scope.includes(address, tags))
                throw new IllegalStateException("Changed exact scope at " + address);
            functions.add(function);
        }
        STLibraryControlFlowView decompiler = new STLibraryControlFlowView(currentProgram, functions);
        decompiler.setOptions(new DecompileOptions());
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(true);
        decompiler.setSimplificationStyle("decompile");
        STLibraryViewFacts facts = new STLibraryViewFacts();
        List<String> rows = new ArrayList<>(), traps = new ArrayList<>(), blocks = new ArrayList<>();
        try {
            if (!decompiler.openProgram(currentProgram)) throw new IllegalStateException(decompiler.getLastMessage());
            for (Function function : functions) {
                monitor.checkCancelled();
                String address = function.getEntryPoint().toString().toUpperCase(Locale.ROOT);
                DecompileResults result = decompiler.decompileFunction(function, 120, monitor);
                if (!result.decompileCompleted() || result.getHighFunction() == null ||
                    result.getDecompiledFunction() == null || !decompiler.failures.isEmpty())
                    throw new IllegalStateException("Breakpoint view failed at " + address + ": " + result.getErrorMessage() + decompiler.failures);
                write(out, "functions/" + address + "/decomp.c", result.getDecompiledFunction().getC()
                    .replaceAll("(?m)[ \\t]+$", "").stripTrailing() + "\n");
                facts.collect(currentProgram, function, result);
                for (PcodeBlockBasic block : result.getHighFunction().getBasicBlocks()) {
                    List<String> successors = new ArrayList<>();
                    for (int i = 0; i < block.getOutSize(); i++) successors.add(Integer.toString(block.getOut(i).getIndex()));
                    blocks.add(STLibraryViewFacts.row(address, block.getIndex(), block.getStart(), block.getStop(), String.join("|", successors)));
                }
                rows.add(STLibraryViewFacts.row(address, scope.selected.get(address), function.getName(true), function.getSignatureSource(),
                    function.getPrototypeString(false, false), result.getDecompiledFunction().getSignature(),
                    Objects.toString(result.getErrorMessage(), ""), "reference_only"));
                println("Breakpoint projection " + address);
            }
            if (!decompiler.requested.equals(decompiler.sites.keySet()))
                throw new IllegalStateException("Not every proved INT3 was consumed by the fresh decompiler");
            for (var site : decompiler.sites.values()) traps.add(STLibraryViewFacts.row(site.function(), site.at(), site.continuation(),
                site.originalPcode(), "CALLOTHER STLibraryBreakpoint(); fallthrough=1; no output or register definitions", "session_only"));
        }
        finally { decompiler.dispose(); }
        if (currentProgram.getModificationNumber() != modification) throw new IllegalStateException("Program changed");
        write(out, "functions.tsv", STLibraryViewFacts.row("address", "family", "name", "signature_source", "listing_signature", "decompiler_signature", "decompiler_message", "trust") + "\n" + String.join("\n", rows) + "\n");
        write(out, "tokens.tsv", STLibraryViewFacts.row("function", "line", "index", "kind", "text", "anchor", "opcode", "node", "variable", "type", "length", "field_offset") + "\n" + String.join("\n", facts.tokens) + "\n");
        write(out, "high_ops.tsv", STLibraryViewFacts.row("function", "anchor", "sequence", "opcode", "output", "inputs") + "\n" + String.join("\n", facts.ops) + "\n");
        write(out, "image_spans.tsv", STLibraryViewFacts.row("function", "anchor", "address", "name", "writable", "status", "length", "text", "reason") + "\n" + String.join("\n", facts.images) + "\n");
        write(out, "breakpoints.tsv", STLibraryViewFacts.row("function", "address", "continuation", "original_pcode", "projection", "mode") + "\n" + String.join("\n", traps) + "\n");
        write(out, "blocks.tsv", STLibraryViewFacts.row("function", "index", "start", "stop", "successors") + "\n" + String.join("\n", blocks) + "\n");
        hashes.put("schema", "st-library-breakpoint-machine-v1");
        hashes.put("program_semantic_sha256", semantic);
        hashes.put("scope_manifest_sha256", STLibraryScope.sha(scopePath.resolve("manifest.json")));
        for (String file : List.of("STLibraryBreakpointExport.java", "STLibraryControlFlowView.java", "STLibraryViewFacts.java", "STLibraryScope.java"))
            hashes.put(file, STLibraryScope.sha(getSourceFile().getFile(false).toPath().resolveSibling(file)));
        hashes.put("profile", "default-options;decompile;C+syntax-tree;INT3-session-callback;timeout=120");
        StringBuilder manifest = new StringBuilder(STLibraryViewFacts.row("key", "value") + "\n");
        for (var item : hashes.entrySet()) manifest.append(STLibraryViewFacts.row(item.getKey(), item.getValue())).append('\n');
        Files.writeString(out.resolve("manifest.tsv"), manifest, StandardCharsets.UTF_8);
        println("Breakpoint view: " + functions.size() + " bodies, " + traps.size() + " exact traps; Program unchanged");
    }
    private void write(Path root, String name, String content) throws Exception {
        Path path = root.resolve(name);
        Files.createDirectories(path.getParent());
        Files.writeString(path, content, StandardCharsets.UTF_8);
        hashes.put(name, STLibraryScope.sha(path));
    }
}
