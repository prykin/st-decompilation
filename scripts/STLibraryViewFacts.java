// Read-only machine/markup anchors for scoped source views. No ABI inference.
import java.util.*;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.data.*;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.*;

public final class STLibraryViewFacts {
    public final List<String> tokens = new ArrayList<>(), ops = new ArrayList<>(), images = new ArrayList<>();
    private final Set<String> imageKeys = new TreeSet<>();

    public void collect(Program program, Function function, DecompileResults result) throws Exception {
        String owner = address(function.getEntryPoint());
        PrettyPrinter printer = new PrettyPrinter(function, result.getCCodeMarkup(), null);
        for (ClangLine line : printer.getLines()) {
            int index = 0;
            for (ClangToken token : line.getAllTokens()) {
                PcodeOp op = token.getPcodeOp();
                Varnode vn = token instanceof ClangVariableToken v ? v.getVarnode() : null;
                HighVariable high = vn == null ? null : vn.getHigh();
                DataType type = high == null ? null : high.getDataType();
                tokens.add(row(owner, line.getLineNumber(), index++, token.getClass().getSimpleName(), token.getText(),
                    op == null ? "" : address(op.getSeqnum().getTarget()), op == null ? "" : op.getMnemonic(),
                    vn == null ? "" : node(vn), high == null ? "" : high.getName(), type == null ? "" : type.getPathName(),
                    type == null ? 0 : type.getLength(), token instanceof ClangFieldToken f ? f.getOffset() : -1));
            }
        }
        Iterator<PcodeOpAST> iterator = result.getHighFunction().getPcodeOps();
        while (iterator.hasNext()) {
            PcodeOpAST op = iterator.next();
            List<String> inputs = new ArrayList<>();
            for (Varnode vn : op.getInputs()) inputs.add(node(vn));
            ops.add(row(owner, address(op.getSeqnum().getTarget()), op.getSeqnum().getTime(), op.getMnemonic(),
                node(op.getOutput()), String.join("|", inputs)));
        }
        // Only referenced, untyped labels in initialized image storage. Export
        // bounded text, not arbitrary byte blobs or guessed definitions.
        for (Instruction ins : program.getListing().getInstructions(function.getBody(), true)) {
            for (Reference ref : program.getReferenceManager().getReferencesFrom(ins.getAddress())) {
                Address at = ref.getToAddress();
                if (!at.isMemoryAddress() || program.getListing().getDefinedDataAt(at) != null) continue;
                Symbol symbol = program.getSymbolTable().getPrimarySymbol(at);
                MemoryBlock block = program.getMemory().getBlock(at);
                if (symbol == null || block == null || !block.isInitialized() || block.isExecute()) continue;
                String key = owner + ":" + address(ins.getAddress()) + ":" + address(at);
                if (!imageKeys.add(key)) continue;
                StringBuilder text = new StringBuilder();
                String status = "review", reason = "no bounded printable NUL-terminated span";
                for (int i = 0; i < 128 && block.contains(at.add(i)); i++) {
                    Address cursor = at.add(i);
                    if (i > 0 && (program.getSymbolTable().getPrimarySymbol(cursor) != null ||
                        program.getListing().getDefinedDataAt(cursor) != null)) {
                        reason = "interior named/defined storage boundary"; break;
                    }
                    int value = program.getMemory().getByte(cursor) & 255;
                    if (value == 0) {
                        if (i > 0) { status = "bounded_ascii"; reason = "exact reference plus initialized printable span and NUL boundary; declaration only"; }
                        break;
                    }
                    if (value < 32 || value > 126) break;
                    text.append((char)value);
                }
                images.add(row(owner, address(ins.getAddress()), address(at), symbol.getName(),
                    block.isWrite(), status, "bounded_ascii".equals(status) ? text.length() + 1 : 0,
                    "bounded_ascii".equals(status) ? text.toString() : "", reason));
            }
        }
    }

    private static String node(Varnode node) {
        if (node == null) return "";
        PcodeOp def = node.getDef();
        return node.getAddress().getAddressSpace().getName() + ":" + Long.toHexString(node.getOffset()) +
            ":" + node.getSize() + (def == null ? "" : "@" + address(def.getSeqnum().getTarget()) + ":" + def.getSeqnum().getTime());
    }
    private static String address(Address address) { return address.toString().toUpperCase(Locale.ROOT); }
    public static String row(Object... values) {
        List<String> cells = new ArrayList<>();
        for (Object value : values) cells.add("\"" + Objects.toString(value, "").replace("\r", " ").replace("\n", " ").replace("\"", "\"\"") + "\"");
        return String.join("\t", cells);
    }
}
