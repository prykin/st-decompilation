// Rollback-only function-private recursive-prefix attachment probe.
// Reproduces the exact coupled candidate first; never accepts an ABI or saves Program.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.symbol.SourceType;

public class STLibraryPrivatePrefixTrial extends STLibraryPrivateParameterTrial {
    protected Path output;
    protected String probeMode() { return "rollback_only_attachment_probe"; }
    protected void beforeCandidate(Path plan) throws Exception {}
    protected void examineCandidate(Path plan) throws Exception {}
    protected void finishControls() throws Exception {}

    private Map<String, String> bindings(Path path) throws Exception {
        Map<String, String> values = new TreeMap<>();
        for (var row : STLibraryScope.rows(path))
            if (values.put(row.get("key"), row.get("value")) != null) throw new IllegalStateException("Duplicate binding");
        return values;
    }

    private String semantic(String phase) throws Exception {
        Path path = output.resolve(phase);
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", path.toString()});
        return Files.readString(path.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
    }

    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2 || currentProgram.getDefaultPointerSize() != 4)
            throw new IllegalArgumentException("Usage: STLibraryPrivatePrefixTrial.java <verified-plan> <empty-probe>");
        Path repo = getSourceFile().getFile(false).toPath().getParent().getParent().toRealPath();
        Path plan = Path.of(getScriptArgs()[0]).toRealPath();
        output = Path.of(getScriptArgs()[1]).toAbsolutePath().normalize();
        if (!plan.startsWith(repo.resolve(".st-local")) || !output.getParent().toRealPath().startsWith(repo.resolve(".st-local")) || Files.exists(output))
            throw new IllegalStateException("Probe must use new ignored local output");
        Files.createDirectory(output);
        Map<String, String> base = bindings(plan.resolve("binding.tsv"));
        Map<String, String> proof = bindings(plan.resolve("prefix_binding.tsv"));
        if (!schema().equals(base.get("schema")) || !"rollback_only".equals(base.get("mode")) ||
                !"st-library-private-prefix-trial-v1".equals(proof.get("schema")) ||
                !probeMode().equals(proof.get("mode")) ||
                !STLibraryScope.sha(plan.resolve("binding.tsv")).equals(proof.get("private_plan_sha256")))
            throw new IllegalStateException("No exact private/prefix probe binding");
        for (var values : List.of(base, proof)) {
            for (var entry : values.entrySet()) {
                String name = entry.getKey();
                if (name.startsWith("scripts/") || name.startsWith("tools/") || name.startsWith("config/") ||
                        name.startsWith("recovery/") || name.startsWith("decomp/")) {
                    Path path = repo.resolve(name).toRealPath();
                    if (!path.startsWith(repo) || !STLibraryScope.sha(path).equals(entry.getValue()))
                        throw new IllegalStateException("Changed probe input: " + name);
                }
            }
        }
        for (String name : planFiles()) if (!STLibraryScope.sha(plan.resolve(name)).equals(base.get(name)))
            throw new IllegalStateException("Changed private proposal: " + name);
        for (String name : List.of("prefix_records.tsv", "prefix_fields.tsv", "prefix_locals.tsv", "prefix_proofs.json"))
            if (!STLibraryScope.sha(plan.resolve(name)).equals(proof.get(name))) throw new IllegalStateException("Changed prefix proof");
        List<Map<String, String>> proposals = STLibraryScope.rows(plan.resolve("proposals.tsv"));
        Set<String> keys = new HashSet<>();
        for (var p : proposals) {
            Function f = getFunctionAt(toAddr(p.get("function")));
            if (f == null || !keys.add(proposalKey(p)) || !"proposed".equals(p.get("status")) ||
                    !f.getName(true).equals(p.get("expected_name")) ||
                    !f.getPrototypeString(false, false).equals(p.get("expected_prototype")) ||
                    !f.getSignatureSource().toString().equals(p.get("expected_source")) || protectedSource(f.getSignatureSource()))
                throw new IllegalStateException("Stale/protected coupled parameter");
            validateProposal(f, p);
        }
        String accepted = semantic("before-state");
        if (!accepted.equals(base.get("program_semantic_sha256"))) throw new IllegalStateException("Stale accepted Program");
        int transaction = currentProgram.startTransaction("Probe private recursive prefixes (always rollback)");
        try {
            beforeCandidate(plan);
            super.applyProposals(proposals);
            if (!semantic("coupled-state").equals(proof.get("coupled_semantic_sha256")))
                throw new IllegalStateException("Current coupled candidate differs from sealed failure-time proof");
            List<Map<String, String>> records = STLibraryScope.rows(plan.resolve("prefix_records.tsv"));
            List<Map<String, String>> locals = STLibraryScope.rows(plan.resolve("prefix_locals.tsv"));
            capture("before-prefix", records);
            Map<String, String> previousTypes = types();
            Map<String, String> declarations = declarations(Set.of());
            Map<String, DataType> created = createRecords(records, STLibraryScope.rows(plan.resolve("prefix_fields.tsv")));
            attach(locals, created);
            Set<String> names = new HashSet<>();
            for (var p : locals) if (!names.add(p.get("function") + ":" + p.get("new_name"))) throw new IllegalStateException("Duplicate prefix local");
            if (!declarations.equals(declarations(names))) throw new IllegalStateException("Prefix probe changed an existing Program declaration/local");
            Map<String, String> afterTypes = types();
            for (var entry : previousTypes.entrySet()) if (!entry.getValue().equals(afterTypes.remove(entry.getKey())))
                throw new IllegalStateException("Prefix probe changed an existing physical type");
            Set<String> expectedTypes = new HashSet<>();
            for (var entry : created.entrySet()) {
                expectedTypes.add(entry.getKey());
                expectedTypes.add(entry.getValue().getPathName());
            }
            if (!afterTypes.keySet().equals(expectedTypes)) throw new IllegalStateException("Unexpected physical type additions: " + afterTypes.keySet());
            capture("after-prefix", records);
            semantic("candidate-state");
            examineCandidate(plan);
        } finally {
            try {
                currentProgram.endTransaction(transaction, false);
                if (!accepted.equals(semantic("restored-state"))) throw new IllegalStateException("Private prefix probe failed to restore Program");
            } finally { finishControls(); }
        }
        List<String> inventory = new ArrayList<>();
        inventory.add(STLibraryViewFacts.row("key", "value"));
        inventory.add(STLibraryViewFacts.row("schema", "st-library-private-prefix-probe-v1"));
        inventory.add(STLibraryViewFacts.row("status", "attachment_only_no_abi_or_compiler_acceptance"));
        inventory.add(STLibraryViewFacts.row("prefix_plan_sha256", STLibraryScope.sha(plan.resolve("prefix_binding.tsv"))));
        try (Stream<Path> paths = Files.walk(output)) {
            for (Path path : paths.sorted().filter(Files::isRegularFile).toList())
                inventory.add(STLibraryViewFacts.row(output.relativize(path).toString().replace('\\', '/'), STLibraryScope.sha(path)));
        }
        Files.writeString(output.resolve("manifest.tsv"), String.join("\n", inventory) + "\n");
        println("Private prefix attachment probe complete; Program rolled back; full source/ABI/compiler acceptance still required");
    }

    private Map<String, DataType> createRecords(List<Map<String, String>> rows, List<Map<String, String>> fields) throws Exception {
        Map<String, DataType> result = new TreeMap<>();
        DataTypeManager manager = currentProgram.getDataTypeManager();
        DataType signed = manager.getDataType("/int");
        if (signed == null || signed.getLength() != 4) throw new IllegalStateException("Missing installed signed word");
        for (var r : rows) {
            String path = r.get("path");
            int extent = Integer.parseInt(r.get("extent"));
            if (!"trial_only".equals(r.get("status")) || !path.equals("/SubmarineTitans/Recovered/LibraryPrivate/" + r.get("name")) ||
                    !r.get("name").matches("PrivatePrefix_[0-9A-F]{8}_[0-9A-F]{8}") || extent < 12 || extent > 4100 ||
                    manager.getDataType(path) != null || result.containsKey(path)) throw new IllegalStateException("Unproved/existing prefix record");
            StructureDataType structure = new StructureDataType(new CategoryPath("/SubmarineTitans/Recovered/LibraryPrivate"), r.get("name"), extent, manager);
            structure.setDescription("Function-private exact recursive walk; machine-derived fields, not an original class or public ABI");
            DataType pointer = new PointerDataType(structure, manager);
            Set<Integer> bytes = new HashSet<>(); int links = 0, scalars = 0;
            for (var f : fields) if (path.equals(f.get("record"))) {
                int offset = Integer.parseInt(f.get("offset")), width = Integer.parseInt(f.get("width"));
                boolean link = "link".equals(f.get("kind"));
                if (width != 4 || offset < 0 || offset + width > extent ||
                        !(link && offset == 0 || "signed_word".equals(f.get("kind")) && offset >= 4) ||
                        !f.get("name").equals(String.format(Locale.ROOT, "field_%04X", offset)))
                    throw new IllegalStateException("Unproved prefix field");
                for (int i = offset; i < offset + width; i++) if (!bytes.add(i)) throw new IllegalStateException("Overlapping prefix fields");
                structure.replaceAtOffset(offset, link ? pointer : signed, width, f.get("name"),
                    link ? "Exact offset-zero loop-carried pointer load" : "Exact dword load and complete signed-comparison use family");
                if (link) links++; else scalars++;
            }
            if (links != 1 || scalars < 2 || Collections.max(bytes) + 1 != extent) throw new IllegalStateException("Incomplete prefix extent/fields");
            Structure installed = (Structure)manager.addDataType(structure, DataTypeConflictHandler.DEFAULT_HANDLER);
            if (!installed.getPathName().equals(path) || installed.getLength() != extent) throw new IllegalStateException("Prefix datatype collision");
            result.put(path, manager.getPointer(installed));
        }
        return result;
    }

    private void attach(List<Map<String, String>> rows, Map<String, DataType> types) throws Exception {
        Map<String, List<Map<String, String>>> grouped = new TreeMap<>();
        for (var row : rows) grouped.computeIfAbsent(row.get("function"), k -> new ArrayList<>()).add(row);
        for (var entry : grouped.entrySet()) {
            Function f = getFunctionAt(toAddr(entry.getKey()));
            HighFunction high = fresh(f).getHighFunction(), normalized = fresh(f, "normalize").getHighFunction();
            Set<HighSymbol> symbols = new HashSet<>();
            for (var p : entry.getValue()) {
                HighVariable variable = locate(high, p);
                if (!symbols.add(variable.getSymbol())) throw new IllegalStateException("Prefix rows share one lifetime");
            }
            for (var p : entry.getValue()) {
                DataType type = types.get(p.get("record"));
                if (type == null || type.getLength() != 4 || !type.getPathName().equals(p.get("proposed_type")))
                    throw new IllegalStateException("No exact proposed private pointer: " + (type == null ? "missing" : type.getPathName()) + " expected " + p.get("proposed_type"));
                Instruction ins = getInstructionAt(toAddr(p.get("binding_anchor")));
                if (ins == null || !ins.getMnemonicString().equals("MOV") ||
                        !ins.getDefaultOperandRepresentation(0).matches("E(AX|BX|CX|DX|SI|DI)"))
                    throw new IllegalStateException("Prefix anchor is not a full-register MOV");
                String operand = ins.getDefaultOperandRepresentation(1).toUpperCase(Locale.ROOT);
                if (!"link_word".equals(p.get("kind")) || !operand.matches("DWORD PTR \\[E(AX|BX|CX|DX|SI|DI)\\]"))
                    throw new IllegalStateException("Prefix raw load differs from its proof");
                Varnode early = null;
                Iterator<PcodeOpAST> ops = normalized.getPcodeOps(ins.getAddress());
                while (ops.hasNext()) {
                    PcodeOpAST op = ops.next();
                    if (op.getOutput() == null || op.getOutput().getSize() != 4 ||
                            op.getOpcode() != PcodeOp.LOAD) continue;
                    if (early != null) throw new IllegalStateException("Ambiguous normalized private load");
                    early = op.getOutput();
                }
                if (early == null) throw new IllegalStateException("Missing normalized private load: " + p.get("binding_anchor"));
                DynamicHash hash = new DynamicHash(early, normalized);
                if (hash.getHash() == 0 || !ins.getAddress().equals(hash.getAddress()) ||
                        DynamicHash.findVarnode(normalized, hash.getAddress(), hash.getHash()) != early)
                    throw new IllegalStateException("Private load hash does not reattach uniquely");
                VariableStorage storage = new VariableStorage(currentProgram, AddressSpace.HASH_SPACE.getAddress(hash.getHash()), 4);
                int firstUse = Math.toIntExact(ins.getAddress().subtract(f.getEntryPoint()));
                for (Variable old : f.getAllVariables())
                    if (old.getName().equals(p.get("new_name")) || old.getName().equals(p.get("variable")) ||
                            old.getFirstUseOffset() == firstUse && old.getVariableStorage().intersects(storage))
                        throw new IllegalStateException("Private prefix overlaps an existing Listing lifetime");
                f.addLocalVariable(new LocalVariableImpl(p.get("new_name"), firstUse, type, storage, currentProgram), SourceType.ANALYSIS);
            }
            currentProgram.flushEvents();
            DecompileResults checked = fresh(f);
            Files.createDirectories(output.resolve("attachment-diagnostics"));
            Files.writeString(output.resolve("attachment-diagnostics").resolve(entry.getKey() + ".c"), checked.getDecompiledFunction().getC());
            for (var p : entry.getValue()) {
                HighSymbol attached = null;
                Iterator<HighSymbol> all = checked.getHighFunction().getLocalSymbolMap().getSymbols();
                while (all.hasNext()) {
                    HighSymbol s = all.next();
                    if (s.getName().equals(p.get("new_name"))) {
                        if (attached != null) throw new IllegalStateException("Duplicate prefix symbol");
                        attached = s;
                    }
                }
                if (attached == null || attached.isParameter() || attached.isGlobal() || attached.getHighVariable() == null ||
                        !attached.getDataType().getPathName().equals(p.get("proposed_type")))
                    throw new IllegalStateException("Private prefix type/name did not survive fresh decompile: " + p.get("new_name"));
            }
        }
    }

    private Map<String, String> types() {
        Map<String, String> result = new TreeMap<>();
        Iterator<DataType> iterator = currentProgram.getDataTypeManager().getAllDataTypes();
        while (iterator.hasNext()) {
            DataType t = iterator.next(); result.put(t.getPathName(), t.getLength() + "|" + t + "|" + t.getDescription());
        }
        return result;
    }

    private Map<String, String> declarations(Set<String> omit) {
        Map<String, String> result = new TreeMap<>();
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
            String address = f.getEntryPoint().toString().toUpperCase(Locale.ROOT);
            List<String> values = new ArrayList<>();
            values.add(f.getName(true) + "|" + f.getSymbol().getSource() + "|" + f.getSignatureSource() + "|" +
                f.getPrototypeString(false, false) + "|" + f.getCallingConventionName() + "|" + f.hasCustomVariableStorage() +
                "|" + f.hasVarArgs() + "|" + f.hasNoReturn() + "|" + f.getReturn().getVariableStorage());
            for (Variable v : f.getAllVariables()) if (!omit.contains(address + ":" + v.getName()))
                values.add(v.getName() + "|" + v.getDataType().getPathName() + "|" + v.getVariableStorage() + "|" +
                    v.getFirstUseOffset() + "|" + v.getSource() + "|" + v.getComment());
            Collections.sort(values); result.put(address, String.join("\n", values));
        }
        return result;
    }

    private void capture(String phase, List<Map<String, String>> records) throws Exception {
        Path root = output.resolve(phase); Files.createDirectory(root);
        STLibraryViewFacts facts = new STLibraryViewFacts();
        for (var r : records) {
            Function f = getFunctionAt(toAddr(r.get("function")));
            DecompileResults result = fresh(f);
            facts.collect(currentProgram, f, result);
            Files.writeString(root.resolve(r.get("function") + ".c"), result.getDecompiledFunction().getC());
        }
        Files.writeString(root.resolve("high_ops.tsv"), "function\tanchor\tsequence\topcode\toutput\tinputs\n" + String.join("\n", facts.ops) + "\n");
        Files.writeString(root.resolve("tokens.tsv"), "function\tline\tindex\tkind\ttext\tanchor\topcode\tnode\tvariable\ttype\tlength\tfield_offset\n" + String.join("\n", facts.tokens) + "\n");
    }
}
