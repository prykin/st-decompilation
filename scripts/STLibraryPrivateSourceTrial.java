// Full game export controls inside the existing rollback-only private trial.
// Never publishes the accepted corpus, saves Program, or edits generated source.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.*;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.Function;
import ghidra.program.model.pcode.PcodeBlockBasic;

public final class STLibraryPrivateSourceTrial extends STLibraryPrivateParameterTrial {
    @Override protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        Path repository = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path plan = Path.of(getScriptArgs()[0]).toRealPath();
        Path stage = Path.of(getScriptArgs()[1]).getParent().toRealPath();
        try (STLibraryCorpusControl control = new STLibraryCorpusControl(repository, plan, stage,
                currentProgram.getName(), (name, args) -> runScript(name, args))) {
            println("Full game source control: before; isolated export, no Program save");
            control.before();
            super.applyProposals(proposals);
            try {
                println("Full game source control: after; isolated export, no Program save");
                control.after();
            }
            catch (Exception rejection) {
                // The enclosing trial has not dumped its after High graph yet.
                // Keep exact failure-time SSA for diagnosis before rollback;
                // neither this capture nor its success accepts the candidate.
                try { captureFailureViews(plan, control.root().resolve("rejected-high")); }
                catch (Exception diagnostic) { rejection.addSuppressed(diagnostic); }
                throw rejection;
            }
        }
    }

    private void captureFailureViews(Path plan, Path output) throws Exception {
        Files.createDirectory(output);
        List<Function> selected = new ArrayList<>();
        for (var row : STLibraryScope.rows(plan.resolve("functions.tsv"))) {
            Function f = getFunctionAt(toAddr(row.get("address")));
            if (f == null || f.isExternal()) throw new IllegalStateException("Missing diagnostic function");
            selected.add(f);
        }
        STLibraryViewFacts facts = new STLibraryViewFacts();
        List<String> functions = new ArrayList<>(), blocks = new ArrayList<>();
        STLibraryControlFlowView view = new STLibraryControlFlowView(currentProgram, selected);
        view.setOptions(new DecompileOptions()); view.toggleCCode(true); view.toggleSyntaxTree(true);
        view.setSimplificationStyle("decompile");
        try {
            if (!view.openProgram(currentProgram)) throw new IllegalStateException(view.getLastMessage());
            for (Function function : selected) {
                monitor.checkCancelled();
                DecompileResults result = view.decompileFunction(function, 120, monitor);
                if (!result.decompileCompleted() || result.getHighFunction() == null ||
                        result.getDecompiledFunction() == null || !view.failures.isEmpty())
                    throw new IllegalStateException("Incomplete failure-time High capture: " + function.getEntryPoint());
                String address = function.getEntryPoint().toString().toUpperCase(Locale.ROOT);
                Path body = output.resolve("functions").resolve(address);
                Files.createDirectories(body);
                Files.writeString(body.resolve("decomp.c"), result.getDecompiledFunction().getC());
                facts.collect(currentProgram, function, result);
                functions.add(STLibraryViewFacts.row(address, function.getName(true), function.getPrototypeString(false, false)));
                for (PcodeBlockBasic block : result.getHighFunction().getBasicBlocks()) {
                    List<String> next = new ArrayList<>();
                    for (int i = 0; i < block.getOutSize(); i++) next.add(Integer.toString(block.getOut(i).getIndex()));
                    blocks.add(STLibraryViewFacts.row(address, block.getIndex(), block.getStart(), block.getStop(), String.join("|", next)));
                }
            }
            if (!view.requested.equals(view.sites.keySet())) throw new IllegalStateException("Incomplete failure-time trap coverage");
        } finally { view.dispose(); }
        writeDiagnostic(output, "functions.tsv", "address\tname\tprototype", functions);
        writeDiagnostic(output, "high_ops.tsv", "function\tanchor\tsequence\topcode\toutput\tinputs", facts.ops);
        writeDiagnostic(output, "tokens.tsv", "function\tline\tindex\tkind\ttext\tanchor\topcode\tnode\tvariable\ttype\tlength\tfield_offset", facts.tokens);
        writeDiagnostic(output, "blocks.tsv", "function\tindex\tstart\tstop\tsuccessors", blocks);
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", output.resolve("state").toString()});
        List<String> binding = new ArrayList<>();
        binding.add(STLibraryViewFacts.row("schema", "st-rejected-library-high-v1"));
        binding.add(STLibraryViewFacts.row("status", "diagnostic_only_not_accepted"));
        binding.add(STLibraryViewFacts.row("source_binding_sha256", STLibraryScope.sha(plan.resolve("source_binding.tsv"))));
        for (var entry : STLibraryCorpusControl.fileHashes(output).entrySet()) binding.add(STLibraryViewFacts.row(entry.getKey(), entry.getValue()));
        writeDiagnostic(output, "manifest.tsv", "key\tvalue", binding);
    }

    private void writeDiagnostic(Path output, String name, String header, List<String> rows) throws Exception {
        Files.writeString(output.resolve(name), header + "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"));
    }

}
