// One read-only Program epoch. Retains no HighFunction/native decompiler state.
import java.util.*;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;

public final class STMachineIndex {
    private final Program program;
    private final long modification;
    private final Map<Address, List<Instruction>> instructions = new HashMap<>();
    private final Map<Address, String> texts = new HashMap<>(), mnemonics = new HashMap<>();
    private List<Function> functions;
    private long hits;

    public STMachineIndex(Program program) {
        this.program = program;
        modification = program.getModificationNumber();
    }
    public void requireUnchanged() {
        if (program.getModificationNumber() != modification)
            throw new IllegalStateException("Program changed during read-only machine-fact analysis");
    }
    public List<Function> functions() {
        requireUnchanged();
        if (functions == null) {
            var found = new ArrayList<Function>();
            program.getFunctionManager().getFunctions(true).forEachRemaining(found::add);
            functions = List.copyOf(found);
        }
        return functions;
    }
    public List<Instruction> instructions(Function function) {
        requireUnchanged();
        List<Instruction> found = instructions.get(function.getEntryPoint());
        if (found != null) { hits++; return found; }
        var rows = new ArrayList<Instruction>();
        program.getListing().getInstructions(function.getBody(), true).forEachRemaining(rows::add);
        found = List.copyOf(rows);
        instructions.put(function.getEntryPoint(), found);
        return found;
    }
    public String text(Instruction instruction) {
        requireUnchanged();
        return texts.computeIfAbsent(instruction.getAddress(), ignored -> instruction.toString().toUpperCase(Locale.ROOT));
    }
    public String mnemonic(Instruction instruction) {
        requireUnchanged();
        return mnemonics.computeIfAbsent(instruction.getAddress(), ignored -> instruction.getMnemonicString().toUpperCase(Locale.ROOT));
    }
    public long cacheHits() { return hits; }
    public int scannedFunctions() { return instructions.size(); }
}
