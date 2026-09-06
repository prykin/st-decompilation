// Rollback-only probe of independently proved library return proposals.
// Never saves or commits a prototype. Offline proof and regression gates are mandatory.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.data.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.symbol.SourceType;

public class STLibraryReturnTrial extends GhidraScript {
    private final Map<String, String> hashes = new TreeMap<>();
    private Path out;
    protected boolean persistentApplication() { return false; }
    protected String schema() { return "st-library-return-trial-v1"; }
    protected List<String> planFiles() { return List.of("proposals.tsv", "review.tsv", "functions.tsv"); }
    protected String proposalKey(Map<String, String> row) { return row.get("function"); }
    protected void validateProposal(Function f, Map<String, String> row) throws Exception {
        if (!f.getReturnType().getPathName().equals(row.get("expected_return_type")) ||
            !f.getReturn().getSource().toString().equals(row.get("expected_return_source")) ||
            !f.getReturn().getVariableStorage().toString().equals(row.get("expected_return_storage")) ||
            protectedSource(f.getReturn().getSource()) ||
            !"/uint".equals(row.get("proposed_return_type")) || !"EAX:4".equals(row.get("proposed_return_storage")))
            throw new IllegalStateException("Stale/protected/unproved return: " + row.get("function"));
    }
    protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        DataType word = currentProgram.getDataTypeManager().getDataType("/uint");
        if (word == null || word.getLength() != 4 || currentProgram.getDefaultPointerSize() != 4)
            throw new IllegalStateException("No installed exact 32-bit unsigned storage type");
        for (var row : proposals) getFunctionAt(toAddr(row.get("function"))).setReturnType(word, SourceType.ANALYSIS);
    }
    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != (persistentApplication() ? 3 : 2))
            throw new IllegalArgumentException(persistentApplication() ?
                "Usage: STLibraryReturnApplier.java <verified-plan> <empty-output> <passed-trial>" :
                "Usage: STLibraryReturnTrial.java <verified-plan> <empty-trial-output>");
        Path plan = Path.of(getScriptArgs()[0]); out = Path.of(getScriptArgs()[1]);
        if (Files.exists(out)) throw new IllegalArgumentException("Trial output already exists");
        Files.createDirectories(out);
        Map<String, String> binding = new TreeMap<>();
        for (var r : STLibraryScope.rows(plan.resolve("binding.tsv")))
            if (binding.put(r.get("key"), r.get("value")) != null) throw new IllegalArgumentException("Duplicate binding");
        if (!schema().equals(binding.get("schema")) || !"rollback_only".equals(binding.get("mode")))
            throw new IllegalArgumentException("Trial does not grant persistent mutation authority");
        for (String file : planFiles())
            if (!STLibraryScope.sha(plan.resolve(file)).equals(binding.get(file))) throw new IllegalStateException("Changed proposal input");
        Path repository = getSourceFile().getFile(false).toPath().getParent().getParent();
        for (var entry : binding.entrySet())
            if (entry.getKey().startsWith("scripts/") || entry.getKey().startsWith("tools/") ||
                entry.getKey().startsWith("config/") || entry.getKey().startsWith("recovery/") || entry.getKey().startsWith("decomp/"))
                if (!STLibraryScope.sha(repository.resolve(entry.getKey())).equals(entry.getValue()))
                    throw new IllegalStateException("Changed inference/trial tool: " + entry.getKey());
        String beforeSemantic = fingerprint("before-state");
        if (!beforeSemantic.equals(binding.get("program_semantic_sha256"))) throw new IllegalStateException("Stale accepted Program");
        Path acceptedTrial = persistentApplication() ? Path.of(getScriptArgs()[2]) : null;
        if (acceptedTrial != null) {
            Map<String, String> promotion = new TreeMap<>();
            for (var r : STLibraryScope.rows(acceptedTrial.getParent().resolve("promotion.tsv")))
                if (promotion.put(r.get("key"), r.get("value")) != null) throw new IllegalStateException("Duplicate promotion binding");
            if (!"st-library-return-promotion-v1".equals(promotion.get("schema")) ||
                !"passed".equals(promotion.get("status")) ||
                !STLibraryScope.sha(plan.resolve("binding.tsv")).equals(promotion.get("plan_sha256")) ||
                !STLibraryScope.sha(acceptedTrial.resolve("manifest.tsv")).equals(promotion.get("trial_sha256")) ||
                !STLibraryScope.sha(acceptedTrial.getParent().resolve("compiler-gate/gate.json")).equals(promotion.get("compiler_gate_sha256")) ||
                !STLibraryScope.sha(acceptedTrial.getParent().resolve("promotion_files.tsv")).equals(promotion.get("files_sha256")) ||
                !STLibraryScope.sha(repository.resolve("tools/st_library_trial_compile.py")).equals(promotion.get("compiler_driver_sha256")))
                throw new IllegalStateException("No exact passed compiler/readability promotion");
            Set<String> paths = new TreeSet<>();
            for (var row : STLibraryScope.rows(acceptedTrial.getParent().resolve("promotion_files.tsv"))) {
                Path path = repository.resolve(row.get("path")).normalize();
                if (!paths.add(row.get("path")) || Path.of(row.get("path")).isAbsolute() ||
                    !path.toRealPath().startsWith(repository.toRealPath()) ||
                    !STLibraryScope.sha(path).equals(row.get("sha256")))
                    throw new IllegalStateException("Changed compiled/promotion input: " + row.get("path"));
            }
            if (paths.isEmpty()) throw new IllegalStateException("Empty promotion file coverage");
        }
        List<Map<String, String>> proposals = STLibraryScope.rows(plan.resolve("proposals.tsv"));
        if (proposals.isEmpty()) throw new IllegalStateException("No independently proved ABI proposals");
        Set<String> changed = new TreeSet<>(), keys = new TreeSet<>();
        for (var row : proposals) {
            Function f = getFunctionAt(toAddr(row.get("function")));
            if (f == null || !keys.add(proposalKey(row)) || !"proposed".equals(row.get("status")) ||
                !f.getName(true).equals(row.get("expected_name")) ||
                !f.getPrototypeString(false, false).equals(row.get("expected_prototype")) ||
                !f.getSignatureSource().toString().equals(row.get("expected_source")) ||
                protectedSource(f.getSignatureSource()))
                throw new IllegalStateException("Stale/protected declaration: " + row.get("function"));
            validateProposal(f, row);
            changed.add(row.get("function"));
        }
        List<Function> selected = new ArrayList<>();
        for (var row : STLibraryScope.rows(plan.resolve("functions.tsv"))) {
            Function f = getFunctionAt(toAddr(row.get("address")));
            if (f == null || f.isExternal()) throw new IllegalStateException("Missing trial function");
            selected.add(f);
        }
        String typeState = typeState();
        dump("before", selected);
        int transaction = currentProgram.startTransaction(persistentApplication() ?
            "Apply exactly verified machine return ABI" : "Probe independently proved return ABI (always rollback)");
        boolean commit = false;
        try {
            applyProposals(proposals);
            dump("after", selected);
            if (!typeState.equals(typeState())) throw new IllegalStateException("Trial changed physical datatype definitions");
            Path gate = out.resolve("abi-gate"); Files.createDirectories(gate);
            for (String name : List.of("export_receipt.json", "abi_fixture_baseline.tsv"))
                Files.copy(repository.resolve("recovery").resolve(currentProgram.getName()).resolve(name), gate.resolve(name));
            runScript("STAbiRegressionGate.java", new String[]{repository.resolve("decomp").resolve(currentProgram.getName()).toString(),
                gate.toString(), repository.resolve("config").toString(), "library-return-trial"});
            hashes.put("abi-gate/abi_regression_report.tsv", STLibraryScope.sha(gate.resolve("abi_regression_report.tsv")));
            String candidateSemantic = fingerprint("candidate-state");
            hashes.put("candidate_semantic_sha256", candidateSemantic);
            if (acceptedTrial != null) {
                for (var entry : hashes.entrySet())
                    if (entry.getKey().startsWith("before/") || entry.getKey().startsWith("after/"))
                        if (!entry.getValue().equals(STLibraryScope.sha(acceptedTrial.resolve(entry.getKey()))))
                            throw new IllegalStateException("Fresh application differs from passed trial: " + entry.getKey());
                if (!candidateSemantic.equals(Files.readString(acceptedTrial.resolve("candidate-state").resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim()))
                    throw new IllegalStateException("Applied semantic delta differs from passed trial");
                commit = true;
            }
        }
        finally { currentProgram.endTransaction(transaction, commit); }
        String finalSemantic = fingerprint("restored-state");
        if (!(commit ? hashes.get("candidate_semantic_sha256") : beforeSemantic).equals(finalSemantic))
            throw new IllegalStateException("Final Program differs from the trial/rollback contract");
        hashes.put("schema", schema());
        hashes.put("plan_sha256", STLibraryScope.sha(plan.resolve("binding.tsv")));
        hashes.put("rollback_verified", Boolean.toString(!commit));
        hashes.put("persistent_application", Boolean.toString(commit));
        hashes.put("datatype_definitions_unchanged", "true");
        StringBuilder m = new StringBuilder(STLibraryViewFacts.row("key", "value") + "\n");
        for (var item : hashes.entrySet()) m.append(STLibraryViewFacts.row(item.getKey(), item.getValue())).append('\n');
        Files.writeString(out.resolve("manifest.tsv"), m, StandardCharsets.UTF_8);
        println("ABI stage complete: " + proposals.size() + " proposals in " + changed.size() + " functions; persistent application=" + commit);
    }

    private String fingerprint(String subdirectory) throws Exception {
        Path root = out.resolve(subdirectory);
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", root.toString()});
        return Files.readString(root.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
    }
    protected boolean protectedSource(SourceType source) { return source == SourceType.USER_DEFINED || source == SourceType.IMPORTED; }
    private String at(Function f) { return f.getEntryPoint().toString().toUpperCase(Locale.ROOT); }
    private String variable(Variable v) {
        return STLibraryViewFacts.row(v.getName(), v.getDataType().getPathName(), v.getVariableStorage(), v.getSource(), v.getFirstUseOffset());
    }
    private String typeState() throws Exception {
        List<String> definitions = new ArrayList<>();
        Iterator<DataType> iterator = currentProgram.getDataTypeManager().getAllDataTypes();
        while (iterator.hasNext()) {
            DataType t = iterator.next();
            definitions.add(t.getPathName() + "|" + t.getLength() + "|" + t.toString() + "|" + t.getDescription());
        }
        Collections.sort(definitions);
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(String.join("\n", definitions).getBytes(StandardCharsets.UTF_8)));
    }
    private void dump(String phase, List<Function> functions) throws Exception {
        List<String> abi = new ArrayList<>();
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
            List<String> params = new ArrayList<>(), locals = new ArrayList<>(), tags = new ArrayList<>();
            for (Parameter p : f.getParameters()) params.add(variable(p));
            for (Variable v : f.getLocalVariables()) locals.add(variable(v));
            for (FunctionTag tag : f.getTags()) tags.add(tag.getName());
            Collections.sort(locals); Collections.sort(tags);
            abi.add(STLibraryViewFacts.row(at(f), f.getName(true), f.getSymbol().getSource(), f.getSignatureSource(),
                f.getCallingConventionName(), f.hasCustomVariableStorage(), f.hasVarArgs(), f.hasNoReturn(),
                f.isThunk() ? at(f.getThunkedFunction(false)) : "", String.join("|", params), String.join("|", locals),
                String.join("|", tags), f.getReturnType().getPathName(), f.getReturn().getSource(),
                f.getReturn().getVariableStorage(), f.getPrototypeString(false, false)));
        }
        write(phase, "abi.tsv", "function\tname\tsymbol_source\tsignature_source\tconvention\tcustom\tvarargs\tnoreturn\tthunk\tparameters\tlocals\ttags\treturn_type\treturn_source\treturn_storage\tprototype", abi);
        STLibraryControlFlowView decompiler = new STLibraryControlFlowView(currentProgram, functions);
        decompiler.setOptions(new DecompileOptions()); decompiler.toggleCCode(true); decompiler.toggleSyntaxTree(true);
        decompiler.setSimplificationStyle("decompile");
        STLibraryViewFacts facts = new STLibraryViewFacts();
        List<String> rows = new ArrayList<>(), traps = new ArrayList<>(), blocks = new ArrayList<>();
        try {
            if (!decompiler.openProgram(currentProgram)) throw new IllegalStateException(decompiler.getLastMessage());
            for (Function f : functions) {
                monitor.checkCancelled();
                DecompileResults r = decompiler.decompileFunction(f, 120, monitor);
                if (!r.decompileCompleted() || r.getDecompiledFunction() == null || r.getHighFunction() == null || !decompiler.failures.isEmpty())
                    throw new IllegalStateException("Trial decompile failed: " + at(f) + " " + r.getErrorMessage());
                writeText(phase + "/functions/" + at(f) + "/decomp.c", r.getDecompiledFunction().getC().replaceAll("(?m)[ \\t]+$", "").stripTrailing() + "\n");
                facts.collect(currentProgram, f, r);
                for (PcodeBlockBasic b : r.getHighFunction().getBasicBlocks()) {
                    List<String> next = new ArrayList<>();
                    for (int i = 0; i < b.getOutSize(); i++) next.add(Integer.toString(b.getOut(i).getIndex()));
                    blocks.add(STLibraryViewFacts.row(at(f), b.getIndex(), b.getStart(), b.getStop(), String.join("|", next)));
                }
                rows.add(STLibraryViewFacts.row(at(f), f.getName(true), f.getSignatureSource(), f.getPrototypeString(false, false), r.getDecompiledFunction().getSignature(), r.getErrorMessage()));
            }
            if (!decompiler.requested.equals(decompiler.sites.keySet())) throw new IllegalStateException("Missing trial breakpoint coverage");
            for (var site : decompiler.sites.values()) traps.add(STLibraryViewFacts.row(site.function(), site.at(), site.continuation(), site.originalPcode(), "CALLOTHER STLibraryBreakpoint(); fallthrough=1; no output or register definitions", "session_only"));
        } finally { decompiler.dispose(); }
        write(phase, "functions.tsv", "address\tname\tsignature_source\tlisting_signature\tdecompiler_signature\tdecompiler_message", rows);
        write(phase, "tokens.tsv", "function\tline\tindex\tkind\ttext\tanchor\topcode\tnode\tvariable\ttype\tlength\tfield_offset", facts.tokens);
        write(phase, "high_ops.tsv", "function\tanchor\tsequence\topcode\toutput\tinputs", facts.ops);
        write(phase, "image_spans.tsv", "function\tanchor\taddress\tname\twritable\tstatus\tlength\ttext\treason", facts.images);
        write(phase, "breakpoints.tsv", "function\taddress\tcontinuation\toriginal_pcode\tprojection\tmode", traps);
        write(phase, "blocks.tsv", "function\tindex\tstart\tstop\tsuccessors", blocks);
    }
    private void write(String phase, String file, String header, List<String> rows) throws Exception {
        writeText(phase + "/" + file, header + "\n" + String.join("\n", rows) + "\n");
    }
    private void writeText(String file, String text) throws Exception {
        Path p = out.resolve(file); Files.createDirectories(p.getParent());
        Files.writeString(p, text, StandardCharsets.UTF_8); hashes.put(file, STLibraryScope.sha(p));
    }
}
