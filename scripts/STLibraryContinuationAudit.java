// Read-only High-CFG continuation evidence for exact inspected table targets.
// This is not a library body export, selection expansion or ABI applier.
//@category SubmarineTitans.Recovery

import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;

public class STLibraryContinuationAudit extends GhidraScript {
    private final Map<String, String> hashes = new TreeMap<>();

    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2)
            throw new IllegalArgumentException("Expected <inspection-plan> <empty-continuation-output>");
        Path plan = Path.of(getScriptArgs()[0]), out = Path.of(getScriptArgs()[1]);
        if (Files.exists(out)) throw new IllegalArgumentException("Staging already exists");
        Files.createDirectories(out);
        long modification = currentProgram.getModificationNumber();
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        String semantic = Files.readString(out.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
        STLibraryScope scope = new STLibraryScope(plan, semantic);
        String selection = "continuation_functions.tsv";
        if (!STLibraryScope.sha(plan.resolve(selection)).equals(scope.binding.get(selection)) ||
                !STImplementationIdentity.digest(getSourceFile().getFile(false).toPath()).equals(
                    scope.binding.get("continuation_collector_sha256")))
            throw new IllegalStateException("Stale continuation selection or collector");
        List<Function> functions = new ArrayList<>();
        Set<String> entries = new TreeSet<>();
        for (Map<String, String> row : STLibraryScope.rows(plan.resolve(selection))) {
            String address = row.get("function");
            Function f = getFunctionAt(toAddr(address));
            if (!entries.add(address) || !scope.inspected.containsKey(address) || f == null || f.isExternal())
                throw new IllegalStateException("Foreign/duplicate continuation target: " + address);
            functions.add(f);
        }
        STLibraryControlFlowView view = new STLibraryControlFlowView(currentProgram, functions);
        view.setOptions(new DecompileOptions());
        view.toggleCCode(true);
        view.toggleSyntaxTree(true);
        view.setSimplificationStyle("decompile");
        STLibraryViewFacts facts = new STLibraryViewFacts();
        List<String> rows = new ArrayList<>(), blocks = new ArrayList<>(), traps = new ArrayList<>();
        try {
            if (!view.openProgram(currentProgram)) throw new IllegalStateException(view.getLastMessage());
            for (Function f : functions) {
                monitor.checkCancelled();
                String address = f.getEntryPoint().toString().toUpperCase(Locale.ROOT);
                DecompileResults result = view.decompileFunction(f, 120, monitor);
                if (!result.decompileCompleted() || result.getHighFunction() == null ||
                        result.getDecompiledFunction() == null || !view.failures.isEmpty())
                    throw new IllegalStateException("Continuation capture failed at " + address + ": " + result.getErrorMessage() + view.failures);
                facts.collect(currentProgram, f, result);
                rows.add(STLibraryViewFacts.row(address, f.getSignatureSource(), f.getPrototypeString(false, false),
                    result.getDecompiledFunction().getSignature(), Objects.toString(result.getErrorMessage(), "")));
                for (PcodeBlockBasic block : result.getHighFunction().getBasicBlocks()) {
                    List<String> successors = new ArrayList<>();
                    for (int i = 0; i < block.getOutSize(); i++) successors.add(Integer.toString(block.getOut(i).getIndex()));
                    blocks.add(STLibraryViewFacts.row(address, block.getIndex(), block.getStart(), block.getStop(), String.join("|", successors)));
                }
            }
            if (!view.requested.equals(view.sites.keySet()))
                throw new IllegalStateException("Not every exact INT3 was consumed by the fresh session");
            for (var site : view.sites.values()) traps.add(STLibraryViewFacts.row(site.function(), site.at(), site.continuation(),
                site.originalPcode(), "CALLOTHER STLibraryBreakpoint(); fallthrough=1; no output or register definitions", "session_only"));
        }
        finally { view.dispose(); }
        if (currentProgram.getModificationNumber() != modification) throw new IllegalStateException("Program changed");
        write(out, "functions.tsv", "function\tsignature_source\tlisting_signature\tdecompiler_signature\tmessage", rows);
        write(out, "tokens.tsv", "function\tline\tindex\tkind\ttext\tanchor\topcode\tnode\tvariable\ttype\tlength\tfield_offset", facts.tokens);
        write(out, "high_ops.tsv", "function\tanchor\tsequence\topcode\toutput\tinputs", facts.ops);
        write(out, "blocks.tsv", "function\tindex\tstart\tstop\tsuccessors", blocks);
        write(out, "breakpoints.tsv", "function\taddress\tcontinuation\toriginal_pcode\tprojection\tmode", traps);
        hashes.put("schema", "st-library-continuation-machine-v1");
        hashes.put("program_semantic_sha256", semantic);
        hashes.put("plan_sha256", STLibraryScope.sha(plan.resolve("binding.tsv")));
        hashes.put("producer_sha256", scope.binding.get("continuation_collector_sha256"));
        List<String> manifest = new ArrayList<>();
        for (var item : hashes.entrySet()) manifest.add(STLibraryViewFacts.row(item.getKey(), item.getValue()));
        Files.writeString(out.resolve("manifest.tsv"), "key\tvalue\n" + String.join("\n", manifest) + "\n", StandardCharsets.UTF_8);
        println("Continuation inspection: " + functions.size() + " functions, " + traps.size() + " exact traps; no bodies exported or Program changes");
    }

    private void write(Path out, String name, String header, List<String> rows) throws Exception {
        Path path = out.resolve(name);
        Files.writeString(path, header + "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"), StandardCharsets.UTF_8);
        hashes.put(name, STLibraryScope.sha(path));
    }
}
