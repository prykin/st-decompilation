// Full game export controls inside the existing rollback-only private trial.
// Never publishes the accepted corpus, saves Program, or edits generated source.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.Function;
import ghidra.program.model.pcode.PcodeBlockBasic;

public final class STLibraryPrivateSourceTrial extends STLibraryPrivateParameterTrial {
    @Override protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        Path repository = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path plan = Path.of(getScriptArgs()[0]).toRealPath();
        Path stage = Path.of(getScriptArgs()[1]).getParent().toRealPath();
        if (!plan.startsWith(repository.resolve(".st-local")) || !stage.startsWith(repository.resolve(".st-local")))
            throw new IllegalStateException("Full source trial must remain in ignored local staging");
        Map<String, String> binding = new TreeMap<>();
        for (var row : STLibraryScope.rows(plan.resolve("source_binding.tsv")))
            if (binding.put(row.get("key"), row.get("value")) != null) throw new IllegalStateException("Duplicate source binding");
        if (!"st-library-private-source-trial-v1".equals(binding.get("schema")) ||
                !STLibraryScope.sha(plan.resolve("binding.tsv")).equals(binding.get("private_plan_sha256")) ||
                !STLibraryScope.sha(plan.resolve("source_files.tsv")).equals(binding.get("source_files_sha256")))
            throw new IllegalStateException("No exact full-source trial binding");
        for (var row : binding.entrySet()) {
            String key = row.getKey();
            if (key.startsWith("scripts/") || key.startsWith("tools/") || key.startsWith("config/") ||
                    key.startsWith("recovery/") || key.startsWith("decomp/") || key.startsWith("src/")) {
                Path source = repository.resolve(key).normalize();
                if (!source.toRealPath().startsWith(repository) || !STLibraryScope.sha(source).equals(row.getValue()))
                    throw new IllegalStateException("Changed full-source trial input: " + key);
            }
        }
        Path root = stage.resolve("full-source");
        if (Files.exists(root)) throw new IllegalStateException("Full source trial output already exists");
        Files.createDirectory(root);
        Path original = repository.resolve("decomp").resolve(currentProgram.getName());
        Map<String, String> inventory = new TreeMap<>();
        for (var row : STLibraryScope.rows(plan.resolve("source_files.tsv"))) {
            String name = row.get("path");
            if (Path.of(name).isAbsolute() || !original.resolve(name).normalize().startsWith(original) ||
                    inventory.put(name, row.get("sha256")) != null)
                throw new IllegalStateException("Unsafe/duplicate source inventory");
        }
        if (inventory.isEmpty() || !fileHashes(original).equals(inventory))
            throw new IllegalStateException("Accepted corpus differs from sealed source control");
        try {
            Path before = exportControl(repository, root, "before", original, original);
            super.applyProposals(proposals);
            try { exportControl(repository, root, "after", before, before); }
            catch (Exception rejection) {
                // The enclosing trial has not dumped its after High graph yet.
                // Keep exact failure-time SSA for diagnosis before rollback;
                // neither this capture nor its success accepts the candidate.
                try { captureFailureViews(plan, root.resolve("rejected-high")); }
                catch (Exception diagnostic) { rejection.addSuppressed(diagnostic); }
                throw rejection;
            }
        }
        finally {
            // A refused export is precisely when the original needs checking.
            // Retain the complete negative control without inventing a passed
            // receipt or allowing its source tree to be generated.
            if (!fileHashes(original).equals(inventory)) throw new IllegalStateException("Source trial changed accepted corpus bytes");
            List<String> files = new ArrayList<>();
            files.add(STLibraryViewFacts.row("path", "sha256"));
            for (var entry : fileHashes(root).entrySet()) files.add(STLibraryViewFacts.row(entry.getKey(), entry.getValue()));
            Files.writeString(root.resolve("files.tsv"), String.join("\n", files) + "\n");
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
        for (var entry : fileHashes(output).entrySet()) binding.add(STLibraryViewFacts.row(entry.getKey(), entry.getValue()));
        writeDiagnostic(output, "manifest.tsv", "key\tvalue", binding);
    }

    private void writeDiagnostic(Path output, String name, String header, List<String> rows) throws Exception {
        Files.writeString(output.resolve(name), header + "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"));
    }

    private Path exportControl(Path repository, Path root, String phase, Path seed, Path baseline) throws Exception {
        Path phaseRoot = root.resolve(phase);
        Path corpusRoot = phaseRoot.resolve("decomp");
        Path corpus = corpusRoot.resolve(currentProgram.getName());
        copyTree(seed, corpus); // Real copies: an exporter bug cannot alter the accepted inode.
        Path recoveryRoot = phaseRoot.resolve("recovery");
        Path recovery = recoveryRoot.resolve(currentProgram.getName());
        Files.createDirectories(recovery);
        Files.copy(repository.resolve("recovery").resolve(currentProgram.getName()).resolve("local_lifetime_proposals.tsv"),
            recovery.resolve("local_lifetime_proposals.tsv"));
        println("Full game source control: " + phase + "; isolated export, no Program save");
        runScript("STDecompExport.java", new String[]{corpusRoot.toString()});
        runScript("STEvidenceLedger.java", new String[]{"record", recoveryRoot.toString()});
        runScript("STExportRegressionGate.java", new String[]{corpus.toString(), baseline.toString(), recovery.toString()});
        return corpus;
    }

    private Map<String, String> fileHashes(Path root) throws Exception {
        Map<String, String> files = new TreeMap<>();
        try (Stream<Path> paths = Files.walk(root)) {
            for (Path path : paths.sorted().toList()) {
                if (Files.isSymbolicLink(path)) throw new IllegalStateException("Source trial refuses symlinks");
                if (Files.isRegularFile(path)) files.put(root.relativize(path).toString().replace('\\', '/'), STLibraryScope.sha(path));
            }
        }
        return files;
    }

    private void copyTree(Path source, Path destination) throws Exception {
        if (Files.exists(destination)) throw new IllegalStateException("Source control destination already exists");
        try (Stream<Path> paths = Files.walk(source)) {
            for (Path path : paths.sorted().toList()) {
                if (Files.isSymbolicLink(path)) throw new IllegalStateException("Source trial refuses symlinks");
                Path target = destination.resolve(source.relativize(path));
                if (Files.isDirectory(path)) Files.createDirectories(target);
                else if (Files.isRegularFile(path)) Files.copy(path, target);
                else throw new IllegalStateException("Non-regular source control input");
            }
        }
    }
}
