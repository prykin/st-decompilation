// Rollback-only coupled opaque-boundary and machine-proved private-local trial.
// No persistent application, public records, generated fields, or source casts.
// @category SubmarineTitans.Audit
import java.nio.file.*;
import java.util.*;
import ghidra.app.decompiler.*;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.lang.Register;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.pcode.*;
import ghidra.program.model.symbol.SourceType;

public class STLibraryPrivateParameterTrial extends STLibraryParameterTrial {
    @Override protected void run() throws Exception {
        try { super.run(); }
        catch (Exception failure) {
            // The parent always ends its mutation transaction in finally.
            // On a refused attachment it does not reach its success ledger.
            // Independently record and compare that error-path rollback too.
            if (currentProgram != null && getScriptArgs().length == 2) {
                Path stage = Path.of(getScriptArgs()[1]).getParent();
                runScript("STEvidenceLedger.java", new String[]{"fingerprint", stage.resolve("refused-state").toString()});
                String expected = null;
                for (var row : STLibraryScope.rows(Path.of(getScriptArgs()[0]).resolve("binding.tsv")))
                    if ("program_semantic_sha256".equals(row.get("key"))) expected = row.get("value");
                String actual = Files.readString(stage.resolve("refused-state").resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
                if (!actual.equals(expected)) throw new IllegalStateException("Rejected private trial did not restore Program semantics", failure);
            }
            throw failure;
        }
    }
    @Override protected String schema() { return "st-library-private-parameter-trial-v1"; }
    @Override protected List<String> planFiles() {
        return List.of("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv", "private_locals.tsv", "stack_cells.tsv", "stack_switches.tsv");
    }
    protected static String key(Varnode node) {
        PcodeOp def = node.getDef();
        return node.getAddress().getAddressSpace().getName() + ":" + Long.toHexString(node.getOffset()) + ":" + node.getSize() +
            (def == null ? "" : "@" + def.getSeqnum().getTarget().toString().toUpperCase(Locale.ROOT) + ":" + def.getSeqnum().getTime());
    }
    protected DecompileResults fresh(Function function) throws Exception {
        return fresh(function, "decompile");
    }
    protected DecompileResults fresh(Function function, String style) throws Exception {
        STLibraryControlFlowView decompiler = new STLibraryControlFlowView(currentProgram, List.of(function));
        decompiler.setOptions(new DecompileOptions()); decompiler.toggleCCode(style.equals("decompile")); decompiler.toggleSyntaxTree(true);
        decompiler.setSimplificationStyle(style);
        try {
            if (!decompiler.openProgram(currentProgram)) throw new IllegalStateException(decompiler.getLastMessage());
            DecompileResults result = decompiler.decompileFunction(function, 120, monitor);
            if (!result.decompileCompleted() || result.getHighFunction() == null || !decompiler.failures.isEmpty())
                throw new IllegalStateException("Private local decompile failed: " + function.getEntryPoint());
            return result;
        } finally { decompiler.dispose(); }
    }
    protected HighVariable locate(HighFunction high, Map<String, String> row) throws Exception {
        HighVariable found = null;
        Set<Varnode> nodes = new HashSet<>();
        Iterator<PcodeOpAST> operations = high.getPcodeOps();
        while (operations.hasNext()) {
            PcodeOpAST operation = operations.next();
            if (operation.getOutput() != null) nodes.add(operation.getOutput());
            nodes.addAll(Arrays.asList(operation.getInputs()));
        }
        for (Varnode node : nodes) {
            if (!key(node).equals(row.get("node"))) continue;
            if (found != null && found != node.getHigh()) throw new IllegalStateException("Ambiguous private anchor");
            found = node.getHigh();
        }
        if (found == null || found instanceof HighParam || found instanceof HighGlobal || found.getSymbol() == null ||
                !found.getName().equals(row.get("variable")) || !found.getDataType().getPathName().equals(row.get("expected_type")))
            throw new IllegalStateException("Private local has no exact current unprotected High anchor: " + row.get("variable"));
        HighSymbol symbol = found.getSymbol();
        if (symbol.isParameter() || symbol.isGlobal() || symbol.getStorage().size() != 4 || symbol.getSymbol() != null)
            throw new IllegalStateException("Existing Listing/nonlocal/partial private symbol cannot be replaced");
        Set<String> proved = new HashSet<>(List.of(row.get("proof_nodes").split("\\|")));
        for (Varnode node : found.getInstances())
            if (!proved.contains(key(node))) throw new IllegalStateException("Private local contains an unproved merged lifetime: " + key(node));
        return found;
    }
    @Override protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        verifyStackSwitches();
        super.applyProposals(proposals);
        List<Map<String, String>> rows = STLibraryScope.rows(Path.of(getScriptArgs()[0]).resolve("private_locals.tsv"));
        Map<String, List<Map<String, String>>> byFunction = new TreeMap<>();
        for (var row : rows) {
            if (!"trial_only".equals(row.get("status")) || !Set.of("/byte *", "/void * *").contains(row.get("proposed_type")) ||
                    !Set.of("private_byte_cursor", "private_word_cell").contains(row.get("kind")))
                throw new IllegalStateException("Unproved private-local type/kind");
            byFunction.computeIfAbsent(row.get("function"), k -> new ArrayList<>()).add(row);
        }
        List<String> report = new ArrayList<>();
        report.add(STLibraryViewFacts.row("function", "name", "type", "anchor", "status"));
        for (var entry : byFunction.entrySet()) {
            Function function = getFunctionAt(toAddr(entry.getKey()));
            if (function == null) throw new IllegalStateException("Missing private-local owner");
            HighFunction high = fresh(function).getHighFunction();
            List<HighVariable> variables = new ArrayList<>();
            Set<HighSymbol> distinct = new HashSet<>();
            for (var row : entry.getValue()) {
                HighVariable variable = locate(high, row);
                if (!distinct.add(variable.getSymbol())) throw new IllegalStateException("Private rows share one Listing lifetime");
                for (Variable old : function.getAllVariables())
                    if (old.getName().equals(row.get("new_name")) || old.getName().equals(row.get("variable")))
                        throw new IllegalStateException("Private name collides with an existing Listing local");
                variables.add(variable);
            }
            HighFunction normalized = entry.getValue().stream().anyMatch(r -> "private_word_cell".equals(r.get("kind"))) ?
                fresh(function, "normalize").getHighFunction() : null;
            for (int i = 0; i < variables.size(); i++) {
                var row = entry.getValue().get(i);
                DataType type = currentProgram.getDataTypeManager().getDataType(row.get("proposed_type"));
                if (type == null || type.getLength() != 4) throw new IllegalStateException("Private storage type is not installed");
                String storageText = row.get("storage");
                if (!storageText.matches("E(AX|BX|CX|DX|SI|DI):4")) throw new IllegalStateException("No exact private register storage");
                Register register = currentProgram.getRegister(storageText.substring(0, storageText.indexOf(':')));
                Instruction instruction = getInstructionAt(toAddr(row.get("binding_anchor")));
                if (register == null || register.getBitLength() != 32 || instruction == null ||
                        !Set.of("MOV", "LEA", "ADD").contains(instruction.getMnemonicString()) ||
                        !instruction.getDefaultOperandRepresentation(0).equals(register.getName()))
                    throw new IllegalStateException("Private anchor is not one full machine register definition");
                boolean directHigh = "private_byte_cursor".equals(row.get("kind"));
                HighSymbol highSymbol = variables.get(i).getSymbol();
                var useAddress = directHigh ? highSymbol.getPCAddress() : instruction.getAddress();
                VariableStorage storage = new VariableStorage(currentProgram, register);
                if (!directHigh) {
                    Varnode early = null;
                    Iterator<PcodeOpAST> earlyOps = normalized.getPcodeOps(instruction.getAddress());
                    while (earlyOps.hasNext()) {
                        PcodeOpAST op = earlyOps.next();
                        if (op.getOpcode() != PcodeOp.LOAD || op.getOutput() == null || op.getOutput().getSize() != 4) continue;
                        if (early != null) throw new IllegalStateException("Ambiguous normalized word-load anchor");
                        early = op.getOutput();
                    }
                    if (early == null) throw new IllegalStateException("Missing normalized word-load anchor");
                    DynamicHash hash = new DynamicHash(early, normalized);
                    if (hash.getHash() == 0 || !instruction.getAddress().equals(hash.getAddress()) ||
                            DynamicHash.findVarnode(normalized, hash.getAddress(), hash.getHash()) != early)
                        throw new IllegalStateException("Early word-load hash is not unique/exact");
                    storage = new VariableStorage(currentProgram, AddressSpace.HASH_SPACE.getAddress(hash.getHash()), 4);
                }
                if (useAddress == null || !Set.of(row.get("first_use_anchors").split("\\|"))
                        .contains(useAddress.toString().toUpperCase(Locale.ROOT)))
                    throw new IllegalStateException("Private first-use PC leaves its proved lifetime");
                if (directHigh && !highSymbol.getStorage().toString().equals(storageText))
                    throw new IllegalStateException("High cursor storage disagrees with physical REP role");
                int firstUse = Math.toIntExact(useAddress.subtract(function.getEntryPoint()));
                for (Variable old : function.getAllVariables())
                    if (old.getFirstUseOffset() == firstUse && old.getVariableStorage().intersects(storage))
                        throw new IllegalStateException("Private anchor overlaps an existing Listing lifetime");
                if (directHigh) HighFunctionDBUtil.updateDBVariable(highSymbol, row.get("new_name"), type, SourceType.ANALYSIS);
                else {
                    LocalVariableImpl local = new LocalVariableImpl(row.get("new_name"), firstUse, type, storage, currentProgram);
                    function.addLocalVariable(local, SourceType.ANALYSIS);
                }
            }
            currentProgram.flushEvents();
            DecompileResults checkedResult = fresh(function);
            HighFunction checked = checkedResult.getHighFunction();
            Path diagnostic = Path.of(getScriptArgs()[1]).getParent().resolve("private-locals").resolve(entry.getKey());
            Files.createDirectories(diagnostic);
            Files.writeString(diagnostic.resolve("decomp.c"), checkedResult.getDecompiledFunction().getC());
            List<String> symbolRows = new ArrayList<>();
            symbolRows.add(STLibraryViewFacts.row("name", "type", "storage", "nodes"));
            Iterator<HighSymbol> allSymbols = checked.getLocalSymbolMap().getSymbols();
            while (allSymbols.hasNext()) {
                HighSymbol symbol = allSymbols.next();
                List<String> instances = new ArrayList<>();
                if (symbol.getHighVariable() != null)
                    for (Varnode node : symbol.getHighVariable().getInstances()) instances.add(key(node));
                Collections.sort(instances);
                symbolRows.add(STLibraryViewFacts.row(symbol.getName(), symbol.getDataType().getPathName(), symbol.getStorage(), String.join("|", instances)));
            }
            Files.writeString(diagnostic.resolve("symbols.tsv"), String.join("\n", symbolRows) + "\n");
            for (var row : entry.getValue()) {
                HighSymbol attached = null;
                Iterator<HighSymbol> symbols = checked.getLocalSymbolMap().getSymbols();
                while (symbols.hasNext()) {
                    HighSymbol symbol = symbols.next();
                    if (symbol.getName().equals(row.get("new_name"))) {
                        if (attached != null) throw new IllegalStateException("Duplicate attached private symbol");
                        attached = symbol;
                    }
                }
                if (attached == null || attached.isParameter() || attached.isGlobal() || attached.getHighVariable() == null ||
                        !attached.getDataType().getPathName().equals(row.get("proposed_type")))
                    throw new IllegalStateException("Private local did not survive fresh decompilation: " + row.get("new_name"));
                boolean sameAnchor = false;
                for (Varnode node : attached.getHighVariable().getInstances())
                    if (node.getDef() != null && node.getDef().getSeqnum().getTarget().equals(toAddr(
                            "private_byte_cursor".equals(row.get("kind")) ? row.get("anchor") : row.get("binding_anchor")))) sameAnchor = true;
                if (!sameAnchor) throw new IllegalStateException("Private local moved away from its machine anchor");
                report.add(STLibraryViewFacts.row(entry.getKey(), row.get("new_name"), row.get("proposed_type"), row.get("anchor"), "reattached"));
            }
        }
        Files.writeString(Path.of(getScriptArgs()[1]).getParent().resolve("private_attachments.tsv"), String.join("\n", report) + "\n");
        applyStackCells();
    }
    private void verifyStackSwitches() throws Exception {
        Set<String> selected = new HashSet<>();
        for (var row : STLibraryScope.rows(Path.of(getScriptArgs()[0]).resolve("stack_cells.tsv"))) selected.add(row.get("function"));
        for (var row : STLibraryScope.rows(Path.of(getScriptArgs()[0]).resolve("stack_switches.tsv"))) {
            Function function = getFunctionAt(toAddr(row.get("function")));
            if (!selected.contains(row.get("function")) || function == null || !"trial_only".equals(row.get("status")))
                throw new IllegalStateException("Finite table proof leaves the selected stack-cell surface");
            for (String anchor : row.get("machine_anchors").split("\\|"))
                if (!function.getBody().contains(toAddr(anchor)) || getInstructionAt(toAddr(anchor)) == null)
                    throw new IllegalStateException("Finite switch lost an exact containing instruction");
            for (String prefix : List.of("selector", "table")) {
                var start = toAddr(row.get(prefix + "_address"));
                byte[] expected = HexFormat.of().parseHex(row.get(prefix + "_hex"));
                if (expected.length == 0 || expected.length > 4096) throw new IllegalStateException("Unbounded table bytes");
                var block = currentProgram.getMemory().getBlock(start);
                if (block == null || !block.isInitialized() || !block.isRead() || block.isWrite() ||
                        !block.contains(start.addNoWrap(expected.length - 1)))
                    throw new IllegalStateException("Finite selector/target table is not one immutable image span");
                byte[] actual = new byte[expected.length];
                if (currentProgram.getMemory().getBytes(start, actual) != actual.length || !Arrays.equals(actual, expected))
                    throw new IllegalStateException("Corpus table bytes differ from authoritative Program");
            }
        }
    }
    private void applyStackCells() throws Exception {
        Map<String, List<Map<String, String>>> grouped = new TreeMap<>();
        for (var row : STLibraryScope.rows(Path.of(getScriptArgs()[0]).resolve("stack_cells.tsv"))) {
            if (!"trial_only".equals(row.get("status")) || !"/void *".equals(row.get("proposed_type")) ||
                    !"DEFAULT".equals(row.get("expected_source")) || !"0".equals(row.get("expected_first_use")) ||
                    !Set.of("/undefined", "/undefined4").contains(row.get("expected_type")))
                throw new IllegalStateException("Stack view is not one proved default word");
            grouped.computeIfAbsent(row.get("function"), k -> new ArrayList<>()).add(row);
        }
        DataType pointer = currentProgram.getDataTypeManager().getDataType("/void *");
        if (!grouped.isEmpty() && (pointer == null || pointer.getLength() != 4))
            throw new IllegalStateException("Missing neutral machine pointer type");
        List<String> report = new ArrayList<>();
        report.add(STLibraryViewFacts.row("function", "name", "type", "storage", "status"));
        for (var entry : grouped.entrySet()) {
            Function function = getFunctionAt(toAddr(entry.getKey()));
            if (function == null) throw new IllegalStateException("Missing stack-cell owner");
            Set<Integer> offsets = new HashSet<>();
            for (var row : entry.getValue()) {
                int offset = Integer.parseInt(row.get("stack_offset"));
                if (offset >= 0 || !offsets.add(offset)) throw new IllegalStateException("Invalid/duplicate stack cell");
                Variable selected = null;
                for (Variable local : function.getAllVariables()) {
                    if (local.getName().equals(row.get("name"))) {
                        if (selected != null) throw new IllegalStateException("Duplicate Listing stack name");
                        selected = local;
                    }
                    if (local.isStackVariable() && local.getStackOffset() < offset + 4 &&
                            offset < local.getStackOffset() + local.getLength() && !local.getName().equals(row.get("name")))
                        throw new IllegalStateException("Proved stack word overlaps another Listing object");
                }
                if (selected == null || selected instanceof Parameter || !selected.isStackVariable() ||
                        selected.getStackOffset() != offset || selected.getFirstUseOffset() != 0 ||
                        selected.getSource() != SourceType.DEFAULT ||
                        !selected.getVariableStorage().toString().equals(row.get("expected_storage")) ||
                        !selected.getDataType().getPathName().equals(row.get("expected_type")))
                    throw new IllegalStateException("Stale/protected stack-cell baseline");
                for (String anchor : row.get("anchors").split("\\|")) {
                    Instruction instruction = getInstructionAt(toAddr(anchor));
                    if (instruction == null || !function.getBody().contains(instruction.getAddress()) ||
                            !"LEA".equals(instruction.getMnemonicString()))
                        throw new IllegalStateException("Missing machine stack-address anchor");
                }
                selected.setDataType(pointer, SourceType.ANALYSIS);
            }
            currentProgram.flushEvents();
            DecompileResults result = fresh(function);
            HighFunction high = result.getHighFunction();
            Path diagnostic = Path.of(getScriptArgs()[1]).getParent().resolve("private-stack-cells").resolve(entry.getKey());
            Files.createDirectories(diagnostic);
            Files.writeString(diagnostic.resolve("decomp.c"), result.getDecompiledFunction().getC());
            for (var row : entry.getValue()) {
                List<HighSymbol> attached = new ArrayList<>();
                Iterator<HighSymbol> symbols = high.getLocalSymbolMap().getSymbols();
                while (symbols.hasNext()) {
                    HighSymbol symbol = symbols.next();
                    if (symbol.getName().equals(row.get("name"))) attached.add(symbol);
                }
                String storage = "Stack[-0x" + Integer.toHexString(-Integer.parseInt(row.get("stack_offset"))) + "]:4";
                if (attached.size() != 1 || attached.get(0).isParameter() || attached.get(0).isGlobal() ||
                        !attached.get(0).getDataType().getPathName().equals("/void *") ||
                        !attached.get(0).getStorage().toString().equals(storage))
                    throw new IllegalStateException("Stack cell did not retain its exact fresh type/storage");
                report.add(STLibraryViewFacts.row(entry.getKey(), row.get("name"), "/void *", storage, "reattached"));
            }
        }
        Files.writeString(Path.of(getScriptArgs()[1]).getParent().resolve("stack_cell_attachments.tsv"), String.join("\n", report) + "\n");
    }
}
