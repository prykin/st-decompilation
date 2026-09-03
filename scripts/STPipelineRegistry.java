// Declarative read-only cache contracts. Execution order and mutation barriers
// remain explicit in STRecoveryPipeline; this registry does not auto-sort cycles.
import java.util.*;
import java.nio.file.*;

public final class STPipelineRegistry {
    private STPipelineRegistry() {}
    public record Step(String script, List<String> inputs, List<String> outputs) {
        public Step {
            inputs = List.copyOf(inputs); outputs = List.copyOf(outputs);
            if (!script.matches("ST[A-Za-z0-9_]+Analyzer\\.java") || outputs.isEmpty())
                throw new IllegalArgumentException("Invalid analyzer contract: " + script);
            for (String path : inputs) requireBasename(path);
            for (String path : outputs) requireBasename(path);
            if (new HashSet<>(outputs).size() != outputs.size())
                throw new IllegalArgumentException("Duplicate analyzer output: " + script);
        }
        public String mutationDomain() { return "read_only"; }
        public String barrier() { return "settled_program_no_open_transaction"; }
        public String dependencyKind(String input) {
            return outputs.contains(input) ? "previous_epoch_feedback" : "artifact_input";
        }
    }
    private static void requireBasename(String path) {
        if (path.isBlank() || path.contains("/") || path.contains("\\") || path.equals(".."))
            throw new IllegalArgumentException("Expected artifact basename: " + path);
    }
    public static final List<Step> STEPS = List.of(
        new Step("STDArrayElementAnalyzer.java", List.of(),
            List.of("darray_element_proposals.tsv", "darray_element_field_proposals.tsv", "darray_element_local_proposals.tsv", "darray_element_decompile_failures.tsv", "darray_element_summary.txt")),
        new Step("STDArrayPointerElementAnalyzer.java", List.of(),
            List.of("darray_pointer_element_proposals.tsv", "darray_pointer_output_proposals.tsv", "darray_pointer_element_failures.tsv", "darray_pointer_element_summary.txt")),
        new Step("STPointerShapeAnalyzer.java", List.of(),
            List.of("pointer_shape_type_proposals.tsv", "pointer_shape_field_proposals.tsv", "pointer_shape_target_proposals.tsv", "pointer_shape_decompile_failures.tsv", "pointer_shape_call_type_edges.tsv", "pointer_shape_summary.txt")),
        new Step("STSwitchEnumAnalyzer.java", List.of("switch_enum_domains.tsv"),
            List.of("switch_enum_proposals.tsv", "switch_enum_decompile_retries.tsv", "switch_enum_decompile_failures.tsv", "switch_enum_domains.tsv", "switch_enum_composition_audit.tsv", "switch_enum_summary.txt")),
        new Step("STJumpTableBoundaryAnalyzer.java", List.of(),
            List.of("jump_table_boundary_proposals.tsv", "jump_table_boundary_summary.txt")),
        new Step("STDiscriminatedPayloadAnalyzer.java", List.of(),
            List.of("discriminated_payload_proposals.tsv", "discriminated_stack_proposals.tsv", "discriminated_payload_summary.txt")),
        new Step("STPointerRoleRepairAnalyzer.java", List.of(),
            List.of("pointer_role_repair_proposals.tsv", "pointer_role_repair_failures.tsv", "pointer_role_repair_summary.txt")),
        new Step("STPrototypeAnalyzer.java", List.of(),
            List.of("prototype_proposals.tsv", "prototype_callsite_audit.tsv", "prototype_undefined_boundary_audit.tsv", "prototype_byte_buffer_audit.tsv", "prototype_summary.txt")),
        new Step("STLocalLifetimeAnalyzer.java", List.of(),
            List.of("local_lifetime_proposals.tsv", "local_lifetime_failures.tsv", "local_lifetime_summary.txt")),
        new Step("STControlFlowLabelAnalyzer.java", List.of(),
            List.of("control_flow_label_proposals.tsv", "control_flow_label_unresolved.tsv", "control_flow_label_summary.txt")),
        new Step("STFunctionPointerParameterAnalyzer.java", List.of(),
            List.of("function_pointer_parameter_proposals.tsv", "function_pointer_parameter_summary.txt")),
        new Step("STFunctionPointerFieldAnalyzer.java", List.of(),
            List.of("function_pointer_field_proposals.tsv", "function_pointer_field_machine_stores.tsv", "function_pointer_field_failures.tsv", "function_pointer_field_summary.txt")),
        new Step("STAllocationRecordAnalyzer.java", List.of(),
            List.of("allocation_record_proposals.tsv", "allocation_record_machine_audit.tsv", "allocation_record_summary.txt")),
        new Step("STRecursivePointeeAnalyzer.java", List.of(),
            List.of("recursive_pointee_proposals.tsv", "recursive_pointee_audit.tsv", "recursive_pointee_failures.tsv", "recursive_pointee_summary.txt")),
        new Step("STTypeFamilyAnalyzer.java", List.of("vtable_proposals.tsv", "callable_family_audit.tsv", "prototype_callsite_audit.tsv", "pointer_shape_call_type_edges.tsv"),
            List.of("type_family_groups.tsv", "anon_named_type_matches.tsv", "anonymous_type_audit.tsv", "contextual_record_promotions.tsv", "record_identity_view_audit.tsv", "type_family_proposals.tsv", "polymorphic_receiver_callsites.tsv", "type_family_summary.txt")),
        new Step("STClassLayoutAnalyzer.java", List.of("constructor_class_sizes.tsv", "constructor_hierarchy.tsv", "vtable_proposals.tsv", "class_array_proposals.tsv", "class_record_array_type_proposals.tsv", "class_record_array_field_proposals.tsv", "inline_aggregate_proposals.tsv"),
            List.of("class_layout_proposals.tsv", "class_field_proposals.tsv", "class_nested_type_proposals.tsv", "class_nested_field_proposals.tsv", "class_layout_summary.txt")),
        new Step("STAbiConsistencyAnalyzer.java", List.of(),
            List.of("abi_consistency_proposals.tsv", "abi_consistency_scalar_audit.tsv", "abi_consistency_summary.txt")),
        new Step("STClassArrayAnalyzer.java", List.of(),
            List.of("class_array_proposals.tsv", "class_record_array_type_proposals.tsv", "class_record_array_field_proposals.tsv", "class_array_summary.txt")),
        new Step("STInlineAggregateAnalyzer.java", List.of(),
            List.of("inline_aggregate_proposals.tsv", "inline_aggregate_summary.txt")),
        new Step("STStackObjectAnalyzer.java", List.of(),
            List.of("stack_object_proposals.tsv", "stack_object_summary.txt")),
        new Step("STStackOutputArrayAnalyzer.java", List.of(),
            List.of("stack_output_array_proposals.tsv", "stack_output_array_summary.txt")),
        new Step("STObjectFactoryAnalyzer.java", List.of(),
            List.of("object_factory_registry.tsv", "object_factory_proposals.tsv", "object_type_consumer_proposals.tsv", "object_factory_summary.txt")),
        new Step("STVTableAnalyzer.java", List.of(),
            List.of("vtable_proposals.tsv", "vtable_slots.tsv", "vtable_relations.tsv", "vtable_summary.txt")),
        new Step("STMethodOwnerAnalyzer.java", List.of(),
            List.of("method_owner_proposals.tsv", "method_owner_summary.txt")),
        new Step("STGlobalRecordAnalyzer.java", List.of(),
            List.of("global_record_proposals.tsv", "global_record_field_proposals.tsv", "global_record_evidence.tsv", "global_record_summary.txt")),
        new Step("STGlobalAggregateAnalyzer.java", List.of(),
            List.of("global_aggregate_proposals.tsv", "global_aggregate_summary.txt")),
        new Step("STGlobalDataAnalyzer.java", List.of(),
            List.of("global_data_proposals.tsv", "global_call_boundary_audit.tsv", "global_pointer_audit.tsv", "global_pointer_summary.txt", "global_data_summary.txt")),
        new Step("STIndirectCallAnalyzer.java", List.of("vtable_proposals.tsv"),
            List.of("indirect_call_proposals.tsv", "indirect_call_sites.tsv", "indirect_call_summary.txt")),
        new Step("STIndirectCallsiteAnalyzer.java", List.of("indirect_call_proposals.tsv", "indirect_call_sites.tsv", "polymorphic_receiver_callsites.tsv"),
            List.of("indirect_callsite_proposals.tsv", "callable_family_audit.tsv", "indirect_callsite_summary.txt")),
        new Step("STCallableReceiverAnalyzer.java", List.of("callable_family_audit.tsv"),
            List.of("callable_receiver_proposals.tsv", "callable_receiver_type_proposals.tsv", "callable_receiver_slot_proposals.tsv", "callable_receiver_summary.txt")),
        new Step("STCallResultViewAnalyzer.java", List.of(),
            List.of("call_result_view_proposals.tsv", "call_result_view_summary.txt")));

    public static Map<String, List<String>> inputs() { return contracts(true); }
    public static Map<String, List<String>> outputs() { return contracts(false); }
    private static Map<String, List<String>> contracts(boolean inputs) {
        var result = new LinkedHashMap<String, List<String>>();
        var outputOwners = new HashMap<String, String>();
        for (Step step : STEPS) {
            if (result.put(step.script(), inputs ? step.inputs() : step.outputs()) != null)
                throw new IllegalStateException("Duplicate script: " + step.script());
            for (String output : step.outputs())
                if (outputOwners.put(output, step.script()) != null)
                    throw new IllegalStateException("Ambiguous output producer: " + output);
        }
        return Collections.unmodifiableMap(result);
    }
    public static void validateSources(Path scripts) {
        inputs(); outputs();
        for (Step step : STEPS)
            if (!Files.isRegularFile(scripts.resolve(step.script())))
                throw new IllegalStateException("Missing registered analyzer: " + step.script());
    }
}
