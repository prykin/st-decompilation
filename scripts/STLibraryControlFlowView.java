// Session-local, exact x86 INT3 semantics. Never changes Program instructions or types.
import java.io.IOException;
import java.util.*;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;

public final class STLibraryControlFlowView extends DecompInterface {
    public record Site(String function, Address at, Address continuation, String originalPcode) {}
    public final Map<Address, Site> sites = new TreeMap<>();
    public final Set<Address> requested = new TreeSet<>();
    public final List<String> failures = new ArrayList<>();
    public static final String USEROP = "STLibraryBreakpoint";
    private int userop;

    public STLibraryControlFlowView(Program program, Collection<Function> functions) throws Exception {
        Language language = program.getLanguage();
        if (!language.getProcessor().toString().equals("x86") || language.isBigEndian() ||
            program.getDefaultPointerSize() != 4)
            throw new IllegalArgumentException("Breakpoint view requires little-endian x86/32");
        userop = language.getNumberOfUserDefinedOpNames();
        for (Function function : functions) {
            for (Instruction ins : program.getListing().getInstructions(function.getBody(), true)) {
                if (!ins.getMnemonicString().equals("INT3")) continue;
                Address at = ins.getAddress(), next = at.add(1);
                PcodeOp[] ops = ins.getPcode();
                if (ins.getLength() != 1 || (ins.getByte(0) & 255) != 0xcc ||
                    ins.getFlowOverride() != FlowOverride.NONE || ins.isFallThroughOverridden() ||
                    !function.getBody().contains(next) || program.getListing().getInstructionAt(next) == null ||
                    !contract(language, ops))
                    throw new IllegalStateException("Unproved/overridden INT3 contract at " + at);
                Site site = new Site(function.getEntryPoint().toString().toUpperCase(Locale.ROOT), at, next,
                    String.join("; ", Arrays.stream(ops).map(Object::toString).toList()));
                if (sites.put(at, site) != null) throw new IllegalStateException("Shared INT3 body at " + at);
            }
        }
    }

    public static boolean contract(Language language, PcodeOp[] ops) {
        if (ops.length != 3 || ops[0].getOpcode() != PcodeOp.CALLOTHER ||
            ops[1].getOpcode() != PcodeOp.CALLIND || ops[2].getOpcode() != PcodeOp.RETURN ||
            ops[0].getNumInputs() != 2 || ops[0].getOutput() == null ||
            !ops[0].getOutput().isUnique() || ops[0].getOutput().getSize() != 4 ||
            ops[1].getOutput() != null || ops[2].getOutput() != null ||
            ops[1].getNumInputs() != 1 || ops[2].getNumInputs() != 1 ||
            !ops[0].getInput(0).isConstant() || !ops[0].getInput(1).isConstant()) return false;
        int index = (int) ops[0].getInput(0).getOffset();
        return index >= 0 && index < language.getNumberOfUserDefinedOpNames() &&
            "swi".equals(language.getUserDefinedOpName(index)) &&
            ops[0].getInput(1).getOffset() == 3 && ops[0].getInput(1).getSize() == 1 &&
            ops[1].getInput(0).equals(ops[0].getOutput()) &&
            ops[2].getInput(0).isConstant() && ops[2].getInput(0).getOffset() == 0 &&
            ops[2].getInput(0).getSize() == 1;
    }

    @Override protected void initializeProcess() throws IOException, DecompileException {
        // openProgram has already created the shared type manager. Replace
        // only its callback before native registration; no reflection, new
        // datatype manager, language patch, transaction or saved override.
        decompCallback = new ViewCallback(program, getLanguage(), compilerSpec, getDataTypeManager());
        super.initializeProcess();
    }

    private final class ViewCallback extends DecompileCallback {
        private final Program source;
        ViewCallback(Program p, Language language, CompilerSpec compiler, PcodeDataTypeManager types) {
            super(p, language, compiler, types);
            source = p;
        }
        @Override public String getUserOpName(int index) {
            return index == userop ? USEROP : super.getUserOpName(index);
        }
        @Override public void getPcode(Address at, PatchEncoder encoder) {
            if (!sites.containsKey(at)) {
                super.getPcode(at, encoder);
                return;
            }
            try {
                // Opaque, side-effectful, output-free userop retains the
                // breakpoint condition without inventing a call result or
                // clobbering EAX/ESP. On debugger continuation x86 resumes at
                // the next instruction. The source helper executes INT3.
                PcodeOp op = new PcodeOp(at, 0, PcodeOp.CALLOTHER,
                    new Varnode[]{new Varnode(source.getAddressFactory().getConstantSpace().getAddress(userop), 4)});
                encodeInstruction(encoder, at, new PcodeOp[]{op}, 1, 0, source.getAddressFactory());
                requested.add(at);
            }
            catch (Exception ex) {
                failures.add(at + ": " + ex.getMessage());
                encoder.clear();
            }
        }
    }
}
