// One owned native decompiler session. Callers decide evidence and fallbacks.
import java.io.IOException;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.util.task.TaskMonitor;

public final class STDecompilerAdapter implements AutoCloseable {
    private final DecompInterface decompiler = new DecompInterface();
    public STDecompilerAdapter(Program program) throws IOException {
        decompiler.toggleCCode(true);
        decompiler.toggleSyntaxTree(true);
        if (!decompiler.openProgram(program))
            throw new IOException("Decompiler could not open " + program.getName());
    }
    public DecompileResults decompile(Function function, int timeout, TaskMonitor monitor) {
        return decompiler.decompileFunction(function, timeout, monitor);
    }
    @Override public void close() { decompiler.dispose(); }
}
