// Read-only shadow evidence audit for a receipt-bound library selection.
// Does not decompile, propagate legacy types, or modify the accepted Program.
// @category SubmarineTitans.Audit
// @author OpenAI
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.data.*;
import ghidra.program.model.pcode.PcodeOp;
import ghidra.program.model.symbol.*;

public class STLibraryEvidenceAnalyzer extends GhidraScript {
    private Path out;
    private final Map<String, String> hashes = new TreeMap<>();
    private final List<String> slots = new ArrayList<>(), types = new ArrayList<>(), components = new ArrayList<>();
    private final Set<String> typeLinks = new TreeSet<>();
    private final List<String> typeDetails = new ArrayList<>();
    private final Map<String, DataType> typeQueue = new TreeMap<>();

    @Override protected void run() throws Exception {
        end(true);
        if (currentProgram == null || getScriptArgs().length != 2)
            throw new IllegalArgumentException("Usage: STLibraryEvidenceAnalyzer.java <scope-directory> <machine-output>");
        Path plan = Path.of(getScriptArgs()[0]);
        out = Path.of(getScriptArgs()[1]); Files.createDirectories(out);
        long modification = currentProgram.getModificationNumber();
        runScript("STEvidenceLedger.java", new String[]{"fingerprint", out.toString()});
        String semantic = Files.readString(out.resolve(currentProgram.getName()).resolve("program_semantic.sha256")).trim();
        STLibraryScope scope = new STLibraryScope(plan, semantic);
        for (var member : scope.selected.entrySet()) {
            Function f = getFunctionAt(toAddr(member.getKey()));
            if (f == null || !scope.includes(a(f.getEntryPoint()), libraryTags(f)))
                throw new IllegalStateException("Scope library membership changed: " + member.getKey());
        }
        List<String> functions = new ArrayList<>(), instructions = new ArrayList<>(), pcode = new ArrayList<>();
        List<String> refs = new ArrayList<>(), strings = new ArrayList<>(), globalRows = new ArrayList<>();
        for (var item : scope.inspected.entrySet()) {
            monitor.checkCancelled();
            Function f = getFunctionAt(toAddr(item.getKey()));
            if (f == null) throw new IllegalStateException("Missing inspected function: " + item.getKey());
            String address = a(f.getEntryPoint());
            String tags = String.join("|", f.getTags().stream().map(FunctionTag::getName).sorted().toList());
            String comment = Objects.toString(f.getComment(), "");
            Set<String> markers = new TreeSet<>();
            Matcher marker = Pattern.compile("\\[(ST[A-Za-z0-9]+)(?:\\]| )").matcher(comment);
            while (marker.find()) markers.add(marker.group(1));
            functions.add(row(address, item.getValue(), f.getName(true), f.getSymbol().getSource(),
                f.getSignatureSource(), f.getCallingConventionName(), f.hasCustomVariableStorage(),
                f.hasVarArgs(), f.isThunk(), f.isThunk() ? a(f.getThunkedFunction(false).getEntryPoint()) : "",
                f.getPrototypeString(false, false), tags, String.join("|", markers)));
            variable(f, f.getReturn(), "return", -1);
            for (Parameter p : f.getParameters()) variable(f, p, p.isAutoParameter() ? "auto_parameter" : "parameter", p.getOrdinal());
            int ordinal = 0;
            for (Variable v : f.getLocalVariables()) variable(f, v, "local", ordinal++);
            if (f.isExternal()) continue;
            for (Instruction ins : currentProgram.getListing().getInstructions(f.getBody(), true)) {
                monitor.checkCancelled();
                String at = a(ins.getAddress());
                List<String> flows = Arrays.stream(ins.getFlows()).map(this::a).sorted().toList();
                instructions.add(row(address, at, ins.getLength(), ins.getMnemonicString(), ins,
                    ins.getFlowType(), a(ins.getFallThrough()), String.join("|", flows)));
                PcodeOp[] ops = ins.getPcode();
                for (int i = 0; i < ops.length; i++) pcode.add(row(address, at, i, ops[i]));
                for (Reference ref : currentProgram.getReferenceManager().getReferencesFrom(ins.getAddress())) {
                    if (!ref.getToAddress().isMemoryAddress() && !ref.getToAddress().isExternalAddress()) continue;
                    refs.add(row(address, at, a(ref.getToAddress()), ref.getReferenceType(), ref.getOperandIndex(), ref.getSource()));
                    Data d = currentProgram.getListing().getDefinedDataAt(ref.getToAddress());
                    if (d != null && d.hasStringValue() && d.getValue() instanceof String text &&
                        (text.matches("(?i).*\\.(?:c|cpp|cxx|h|hpp)$") || text.matches("[A-Za-z_~][A-Za-z0-9_:~]*(?:\\(\\))?")))
                        strings.add(row(address, at, a(d.getAddress()), text));
                }
            }
        }
        for (var item : scope.globals) {
            Address at = toAddr(item.get("address"));
            Data d = currentProgram.getListing().getDefinedDataAt(at);
            Symbol s = currentProgram.getSymbolTable().getPrimarySymbol(at);
            globalRows.add(row(a(at), s == null ? "" : s.getName(true), s == null ? "" : s.getSource(),
                d == null ? "" : type(d.getDataType()), d == null ? 0 : d.getLength()));
        }
        // All reachable type definitions, not just the top-level pointer spelling.
        Set<String> seen = new HashSet<>();
        while (!typeQueue.isEmpty()) {
            var entry = typeQueue.entrySet().iterator().next();
            DataType t = entry.getValue(); typeQueue.remove(entry.getKey());
            if (!seen.add(t.getPathName())) continue;
            SourceArchive archive = t.getSourceArchive();
            types.add(row(t.getPathName(), t.getClass().getSimpleName(), t.getLength(),
                archive == null ? "" : archive.getName(), archive == null ? "" : archive.getArchiveType()));
            if (t instanceof Pointer p) child(t, p.getDataType(), "pointee");
            else if (t instanceof Array ar) {
                child(t, ar.getDataType(), "element");
                detail(t, "element_count", ar.getNumElements());
                detail(t, "element_length", ar.getElementLength());
            }
            else if (t instanceof TypeDef td) child(t, td.getBaseDataType(), "typedef");
            else if (t instanceof Composite c)
                for (DataTypeComponent part : c.getDefinedComponents())
                    components.add(row(t.getPathName(), part.getOffset(), part.getLength(),
                        Objects.toString(part.getFieldName(), ""), type(part.getDataType())));
            else if (t instanceof FunctionDefinition fn) {
                detail(t, "calling_convention", Objects.toString(fn.getCallingConventionName(), ""));
                detail(t, "varargs", fn.hasVarArgs());
                detail(t, "noreturn", fn.hasNoReturn());
                child(t, fn.getReturnType(), "return");
                int index = 0;
                for (ParameterDefinition p : fn.getArguments()) {
                    child(t, p.getDataType(), "argument:" + index);
                    detail(t, "argument_name:" + index++, Objects.toString(p.getName(), ""));
                }
            }
            else if (t instanceof ghidra.program.model.data.Enum e)
                for (String name : new TreeSet<>(Arrays.asList(e.getNames()))) detail(t, "enum:" + name, e.getValue(name));
        }
        write("functions.tsv", "address\trole\tname\tsymbol_source\tsignature_source\tconvention\tcustom_storage\tvarargs\tthunk\tthunk_target\tprototype\ttags\tmarkers", functions);
        write("slots.tsv", "function\tkind\tordinal\tname\tstorage\ttype\tlength\tsource\tfirst_use", slots);
        write("types.tsv", "path\tkind\tlength\tarchive\tarchive_kind", types);
        write("components.tsv", "path\toffset\tlength\tname\ttype", components);
        write("type_links.tsv", "parent\tchild\trole", new ArrayList<>(typeLinks));
        write("type_details.tsv", "path\tproperty\tvalue", typeDetails);
        write("globals.tsv", "address\tname\tsymbol_source\ttype\tlength", globalRows);
        write("instructions.tsv", "function\taddress\tlength\tmnemonic\tinstruction\tflow\tfallthrough\ttargets", instructions);
        write("pcode.tsv", "function\taddress\tsequence\tpcode", pcode);
        write("references.tsv", "function\tfrom\tto\tkind\toperand\tsource", refs);
        write("strings.tsv", "function\tanchor\taddress\tvalue", new ArrayList<>(new TreeSet<>(strings)));
        if (modification != currentProgram.getModificationNumber())
            throw new IllegalStateException("Program changed during library shadow audit");
        List<String> binding = new ArrayList<>();
        binding.add(row("schema", "st-library-machine-v1"));
        binding.add(row("program_semantic_sha256", semantic));
        binding.add(row("scope_binding_sha256", STLibraryScope.sha(plan.resolve("binding.tsv"))));
        binding.add(row("analyzer_sha256", STLibraryScope.sha(getSourceFile().getFile(false).toPath())));
        binding.add(row("scope_helper_sha256", STLibraryScope.sha(getSourceFile().getFile(false).toPath().resolveSibling("STLibraryScope.java"))));
        for (var entry : hashes.entrySet()) binding.add(row(entry.getKey(), entry.getValue()));
        write("manifest.tsv", "key\tvalue", binding);
        println("Library shadow evidence complete; selected=" + scope.selected.size() +
            ", inspected=" + scope.inspected.size() + "; no Program changes or decompilation");
    }

    private Set<String> libraryTags(Function f) {
        Set<String> tags = new TreeSet<>();
        for (FunctionTag tag : f.getTags()) if (tag.getName().startsWith("LIBRARY_")) tags.add(tag.getName());
        return tags;
    }
    private void variable(Function f, Variable v, String kind, int ordinal) {
        slots.add(row(a(f.getEntryPoint()), kind, ordinal, v.getName(), v.getVariableStorage(),
            type(v.getDataType()), v.getLength(), v.getSource(), v.getFirstUseOffset()));
    }
    private String type(DataType t) {
        if (t == null) return "";
        typeQueue.put(t.getPathName(), t);
        return t.getPathName();
    }
    private void child(DataType parent, DataType child, String role) {
        if (child != null) typeLinks.add(row(parent.getPathName(), type(child), role));
    }
    private void detail(DataType t, String property, Object value) { typeDetails.add(row(t.getPathName(), property, value)); }
    private String a(Address at) { return at == null ? "" : at.toString().toUpperCase(Locale.ROOT); }
    private static String quote(String text) { return "\"" + text.replaceAll("[\\t\\r\\n]+", " ").replace("\"", "\"\"") + "\""; }
    private static String row(Object... values) { return String.join("\t", Arrays.stream(values).map(v -> quote(String.valueOf(v))).toList()); }
    private void write(String file, String header, List<String> rows) throws Exception {
        Collections.sort(rows);
        Path target = out.resolve(file);
        Files.writeString(target, String.join("\t", Arrays.stream(header.split("\t")).map(STLibraryEvidenceAnalyzer::quote).toList()) +
            "\n" + String.join("\n", rows) + (rows.isEmpty() ? "" : "\n"), StandardCharsets.UTF_8);
        hashes.put(file, STLibraryScope.sha(target));
    }
}
