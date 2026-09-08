// Apply an exact compiler-controlled parameter candidate in its dedicated clone only.
// A new rollback probe must reproduce every prior artifact before any persistent write.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import ghidra.program.model.listing.Function;

public class STLibraryParameterApplier extends STLibraryParameterTrial {
    protected String promotionSchema() { return "st-library-parameter-clone-promotion-v1"; }
    protected String promotionStatus() { return "passed_clone_only"; }
    protected String applicationStatus() { return "applied_clone_only"; }
    protected String promotionProducer() { return "tools/st_library_parameter_promotion.py"; }

    protected static Map<String, String> pairs(Path path) throws Exception {
        Map<String, String> result = new TreeMap<>();
        for (var row : STLibraryScope.rows(path))
            if (result.put(row.get("key"), row.get("value")) != null)
                throw new IllegalStateException("Duplicate promotion binding");
        return result;
    }

    protected Path bound(Path repository, String relative, Map<String, String> files) throws Exception {
        if (relative == null || Path.of(relative).isAbsolute() || !files.containsKey(relative))
            throw new IllegalStateException("Unbound promotion input: " + relative);
        Path path = repository.resolve(relative).normalize().toRealPath();
        if (!path.startsWith(repository) || !STLibraryScope.sha(path).equals(files.get(relative)))
            throw new IllegalStateException("Changed promotion input: " + relative);
        return path;
    }

    private String fingerprint(Path output) throws Exception {
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", output.toString()});
        return Files.readString(output.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
    }

    protected void authorizeProject(Path repository, Map<String, String> contract) throws Exception {
        Path clone = repository.resolve(contract.get("project_root")).normalize().toRealPath();
        Path allowed = repository.resolve("proj/parameter-trials").toRealPath();
        var locator = currentProgram.getDomainFile().getProjectLocator();
        if (clone.equals(allowed) || !clone.startsWith(allowed) || locator == null ||
                !Path.of(locator.getLocation()).toRealPath().equals(clone) ||
                !locator.getName().equals(contract.get("project_name")))
            throw new IllegalStateException("Parameter promotion does not authorize this project");
    }

    protected void additionalBindings(Path repository, Map<String, String> contract,
            Map<String, String> files) throws Exception { }

    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2)
            throw new IllegalArgumentException("Usage: parameter applier <exact-promotion> <empty-output>");
        Path repository = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path promotion = Path.of(getScriptArgs()[0]).toRealPath();
        Path output = Path.of(getScriptArgs()[1]).toAbsolutePath().normalize();
        if (!promotion.startsWith(repository.resolve(".st-local")) ||
                !output.getParent().toRealPath().startsWith(repository.resolve(".st-local")) || Files.exists(output))
            throw new IllegalStateException("Parameter controls require fresh ignored local output");
        Map<String, String> contract = pairs(promotion.resolve("promotion.tsv"));
        if (!promotionSchema().equals(contract.get("schema")) || !promotionStatus().equals(contract.get("status")) ||
                !STLibraryScope.sha(promotion.resolve("files.tsv")).equals(contract.get("files_sha256")))
            throw new IllegalStateException("No exact parameter promotion for this applier");
        authorizeProject(repository, contract);
        Map<String, String> files = new TreeMap<>();
        for (var row : STLibraryScope.rows(promotion.resolve("files.tsv")))
            if (files.put(row.get("path"), row.get("sha256")) != null)
                throw new IllegalStateException("Duplicate promoted file");
        for (String name : files.keySet()) { monitor.checkCancelled(); bound(repository, name, files); }
        bound(repository, "scripts/STLibraryParameterApplier.java", files);
        bound(repository, promotionProducer(), files);
        additionalBindings(repository, contract, files);
        String stageName = contract.get("control_stage");
        Path stage = repository.resolve(stageName).normalize().toRealPath();
        if (!stage.startsWith(repository.resolve(".st-local"))) throw new IllegalStateException("Foreign control stage");
        for (var item : Map.of("plan/binding.tsv", "plan_sha256", "trial/manifest.tsv", "trial_sha256",
                "game_source_gate.json", "game_gate_sha256",
                "affected-library-compiler-gate/gate.json", "library_gate_sha256").entrySet())
            if (!STLibraryScope.sha(bound(repository, stageName + "/" + item.getKey(), files)).equals(contract.get(item.getValue())))
                throw new IllegalStateException("Changed passed control: " + item.getKey());
        Files.createDirectory(output);
        Path fresh = output.resolve("fresh-trial");
        // The ordinary probe validates every protected declaration, captures
        // all Program declarations and physical types, and runs the ABI gate.
        // It rolls back before this script opens its own write transaction.
        runScript("STLibraryParameterTrial.java", new String[]{stage.resolve("plan").toString(), fresh.toString()});
        Map<String, String> expected = pairs(stage.resolve("trial/manifest.tsv"));
        if (!expected.equals(pairs(fresh.resolve("manifest.tsv"))))
            throw new IllegalStateException("Fresh parameter probe differs from the compiled candidate");
        for (var entry : expected.entrySet())
            if (entry.getKey().startsWith("before/") || entry.getKey().startsWith("after/") || entry.getKey().startsWith("abi-gate/"))
                if (!STLibraryScope.sha(fresh.resolve(entry.getKey())).equals(entry.getValue()))
                    throw new IllegalStateException("Changed fresh proof artifact: " + entry.getKey());
        if (!fingerprint(output.resolve("before-state")).equals(contract.get("before_semantic_sha256")))
            throw new IllegalStateException("Parameter predecessor is not the accepted Program");
        List<Map<String, String>> proposals = STLibraryScope.rows(stage.resolve("plan/proposals.tsv"));
        if (proposals.isEmpty()) throw new IllegalStateException("Empty parameter candidate");
        for (var row : proposals) {
            Function f = getFunctionAt(toAddr(row.get("function")));
            if (f == null || protectedSource(f.getSignatureSource()) ||
                    !f.getName(true).equals(row.get("expected_name")) ||
                    !f.getPrototypeString(false, false).equals(row.get("expected_prototype")) ||
                    !f.getSignatureSource().toString().equals(row.get("expected_source")))
                throw new IllegalStateException("Stale/protected parameter owner");
            validateProposal(f, row);
        }
        int transaction = currentProgram.startTransaction("Apply exact verified pointer-storage parameters: " + applicationStatus());
        boolean commit = false;
        Path gate = output.resolve("abi-gate");
        try {
            super.applyProposals(proposals);
            Files.createDirectory(gate);
            for (String name : List.of("export_receipt.json", "abi_fixture_baseline.tsv"))
                Files.copy(repository.resolve("recovery").resolve(currentProgram.getName()).resolve(name), gate.resolve(name));
            runScript("STAbiRegressionGate.java", new String[]{repository.resolve("decomp").resolve(currentProgram.getName()).toString(),
                gate.toString(), repository.resolve("config").toString(), "library-return-trial"});
            if (!STLibraryScope.sha(gate.resolve("abi_regression_report.tsv")).equals(expected.get("abi-gate/abi_regression_report.tsv")))
                throw new IllegalStateException("Persistent parameter ABI gate differs from the compiled candidate");
            if (!fingerprint(output.resolve("candidate-state")).equals(contract.get("candidate_semantic_sha256")))
                throw new IllegalStateException("Persistent parameter delta differs from the proved candidate");
            commit = true;
        } finally { currentProgram.endTransaction(transaction, commit); }
        if (!fingerprint(output.resolve("committed-state")).equals(contract.get("candidate_semantic_sha256")))
            throw new IllegalStateException("Committed parameter candidate was not retained");
        Map<String, String> result = new TreeMap<>(Map.of("schema", promotionSchema(), "status", applicationStatus(),
            "promotion_sha256", STLibraryScope.sha(promotion.resolve("promotion.tsv")),
            "fresh_trial_sha256", STLibraryScope.sha(fresh.resolve("manifest.tsv")),
            "abi_gate_sha256", STLibraryScope.sha(gate.resolve("abi_regression_report.tsv")),
            "candidate_semantic_sha256", contract.get("candidate_semantic_sha256")));
        StringBuilder text = new StringBuilder("key\tvalue\n");
        for (var item : result.entrySet()) text.append(STLibraryViewFacts.row(item.getKey(), item.getValue())).append('\n');
        Files.writeString(output.resolve("application.tsv"), text, StandardCharsets.UTF_8);
        println("Exact parameter candidate committed: " + applicationStatus() + "; save/reopen and publication checks remain mandatory");
    }
}
