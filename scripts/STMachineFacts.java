// Neutral Listing facts only: no evidence votes, type ownership or ABI policy.
import java.util.ArrayList;
import java.util.List;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;

public final class STMachineFacts {
    private STMachineFacts() {}
    public static List<Parameter> explicitParameters(Function function) {
        List<Parameter> result = new ArrayList<>();
        for (Parameter parameter : function.getParameters())
            if (!parameter.isAutoParameter()) result.add(parameter);
        return result;
    }
    public static Parameter explicitParameter(Function function, int ordinal) {
        for (Parameter parameter : function.getParameters())
            if (!parameter.isAutoParameter() && parameter.getOrdinal() == ordinal) return parameter;
        return null;
    }
    public static Function directCalledFunction(Program program, Instruction instruction) {
        for (Address flow : instruction.getFlows()) {
            Function function = program.getFunctionManager().getFunctionAt(flow);
            if (function != null) return function;
        }
        return null;
    }
}
