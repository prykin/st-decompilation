// Rollback-only parameter-domain trial, derived from complete machine-use proofs.
// Shares declaration, physical-type, trap, ABI and rollback controls with return trials.
// No persistent application or source-provider acceptance is provided by this script.
// @category SubmarineTitans.Audit
import java.util.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.data.*;
import ghidra.program.model.symbol.SourceType;

public final class STLibraryParameterTrial extends STLibraryReturnTrial {
    @Override protected String schema() { return "st-library-parameter-trial-v1"; }
    @Override protected List<String> planFiles() {
        return List.of("proposals.tsv", "review.tsv", "functions.tsv", "proofs.json", "transports.tsv");
    }
    @Override protected String proposalKey(Map<String, String> row) {
        return row.get("function") + ":" + row.get("ordinal");
    }
    @Override protected void validateProposal(Function f, Map<String, String> row) throws Exception {
        Parameter p = f.getParameter(Integer.parseInt(row.get("ordinal")));
        if (p == null || p.isAutoParameter() || f.hasCustomVariableStorage() || f.hasVarArgs() || f.isThunk() ||
            protectedSource(p.getSource()) || !p.getName().equals(row.get("expected_parameter_name")) ||
            !p.getDataType().getPathName().equals(row.get("expected_parameter_type")) ||
            !p.getSource().toString().equals(row.get("expected_parameter_source")) ||
            !p.getVariableStorage().toString().equals(row.get("expected_parameter_storage")) ||
            !p.isStackVariable() || p.getLength() != 4 || p.getStackOffset() != Integer.parseInt(row.get("stack_offset")) ||
            !Set.of("/void *", "/void * *").contains(row.get("proposed_parameter_type")))
            throw new IllegalStateException("Stale/protected/unproved parameter: " + proposalKey(row));
    }
    @Override protected void applyProposals(List<Map<String, String>> proposals) throws Exception {
        for (var row : proposals) {
            DataType pointer = currentProgram.getDataTypeManager().getDataType(row.get("proposed_parameter_type"));
            DataType inner = pointer;
            int depth = 0;
            while (inner instanceof Pointer && inner.getLength() == 4 && depth < 3) {
                depth++; inner = ((Pointer)inner).getDataType();
            }
            if (!(inner instanceof VoidDataType) || depth != ("/void * *".equals(row.get("proposed_parameter_type")) ? 2 : 1) ||
                    currentProgram.getDefaultPointerSize() != 4)
                throw new IllegalStateException("No installed exact neutral pointer-storage type");
            Parameter p = getFunctionAt(toAddr(row.get("function"))).getParameter(Integer.parseInt(row.get("ordinal")));
            p.setDataType(pointer, SourceType.ANALYSIS);
        }
    }
}
