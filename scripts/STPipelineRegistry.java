// Declarative analyzer-cache and bounded schedule contracts. STRecoveryPipeline
// remains the executor and owns mutation, settling, barriers, and convergence.
import java.util.*;
import java.nio.file.*;

public final class STPipelineRegistry {
    private STPipelineRegistry() {}

    public enum ActionKind {
        PAIR,
        PROTOTYPE_CYCLE,
        ABI_GATE,
        LOCAL_LIFETIME_FIXPOINT,
        TYPE_LIFECYCLE_FIXPOINT
    }

    public record Pair(String analyzer, String applier, String proposals,
        String report) {
        public Pair {
            requireScript(analyzer, "Analyzer");
            requireScript(applier, "Applier");
            requireBasename(proposals);
            requireBasename(report);
        }
    }

    /**
     * One ordered operation in a pipeline plan.  The registry describes the
     * schedule only; the pipeline retains transaction, barrier and evidence
     * semantics for every operation.
     */
    public record Action(String id, ActionKind kind, Pair pair,
        String phasePattern, boolean contributesMutations) {
        public Action {
            if (id == null || !id.matches("[a-z][a-z0-9-]*"))
                throw new IllegalArgumentException("Invalid action id: " + id);
            Objects.requireNonNull(kind, "kind");
            phasePattern = phasePattern == null ? "" : phasePattern;
            if ((kind == ActionKind.PAIR) != (pair != null))
                throw new IllegalArgumentException(
                    "Exactly PAIR actions require a pair contract: " + id);
            if ((kind == ActionKind.ABI_GATE) != !phasePattern.isBlank())
                throw new IllegalArgumentException(
                    "Exactly ABI_GATE actions require a phase pattern: " + id);
            if (kind == ActionKind.ABI_GATE && contributesMutations)
                throw new IllegalArgumentException("ABI gate cannot mutate: " + id);
        }

        public static Action pair(String id, Pair pair) {
            return new Action(id, ActionKind.PAIR, pair, "", true);
        }

        public static Action operation(String id, ActionKind kind,
                boolean contributesMutations) {
            return new Action(id, kind, null, "", contributesMutations);
        }

        public static Action gate(String id, String phasePattern) {
            return new Action(id, ActionKind.ABI_GATE, null, phasePattern, false);
        }

        public String phase(int pass) {
            return phasePattern.replace("{pass}", Integer.toString(pass));
        }
    }

    public record FixedPoint(String id, int maxPasses, List<Action> repeated,
        List<Action> finalizers) {
        public FixedPoint {
            if (id == null || !id.matches("[a-z][a-z0-9-]*") || maxPasses < 1)
                throw new IllegalArgumentException("Invalid fixed-point plan: " + id);
            repeated = List.copyOf(repeated);
            finalizers = List.copyOf(finalizers);
            if (repeated.isEmpty() || repeated.stream().noneMatch(
                    Action::contributesMutations))
                throw new IllegalArgumentException(
                    "Fixed point needs a mutation-producing repeated action: " + id);
            Set<String> ids = new HashSet<>();
            for (Action action : repeated)
                if (!ids.add(action.id()))
                    throw new IllegalArgumentException(
                        "Duplicate action id in " + id + ": " + action.id());
            for (Action action : finalizers)
                if (!ids.add(action.id()))
                    throw new IllegalArgumentException(
                        "Duplicate action id in " + id + ": " + action.id());
        }
    }

    public static final FixedPoint ABI_REFRESH = new FixedPoint("abi-refresh", 12,
        List.of(
            Action.pair("abi-consistency", new Pair(
                "STAbiConsistencyAnalyzer.java", "STAbiConsistencyApplier.java",
                "abi_consistency_proposals.tsv", "abi_consistency_apply_report.tsv")),
            Action.pair("return-semantics", new Pair(
                "STReturnSemanticsAnalyzer.java", "STReturnSemanticsApplier.java",
                "return_semantics_proposals.tsv", "return_semantics_apply_report.tsv")),
            Action.operation("prototype-cycle", ActionKind.PROTOTYPE_CYCLE, true),
            Action.gate("abi-pass-gate", "abi-refresh-pass-{pass}")),
        List.of(
            Action.operation("local-lifetime", ActionKind.LOCAL_LIFETIME_FIXPOINT, true),
            Action.operation("type-lifecycle", ActionKind.TYPE_LIFECYCLE_FIXPOINT, true),
            Action.gate("abi-final-gate", "abi-refresh-final")));
    public record Step(String script, List<String> inputs, List<String> outputs,
        Set<String> feedbackInputs) {
        public Step(String script, List<String> inputs, List<String> outputs) {
            this(script, inputs, outputs,
                new HashSet<>(inputs.stream().filter(outputs::contains).toList()));
        }
        public Step {
            inputs = List.copyOf(inputs); outputs = List.copyOf(outputs);
            feedbackInputs = Set.copyOf(feedbackInputs);
            if (!script.matches("ST[A-Za-z0-9_]+Analyzer\\.java") || outputs.isEmpty())
                throw new IllegalArgumentException("Invalid analyzer contract: " + script);
            for (String path : inputs) requireBasename(path);
            for (String path : outputs) requireBasename(path);
            if (new HashSet<>(outputs).size() != outputs.size())
                throw new IllegalArgumentException("Duplicate analyzer output: " + script);
            if (!new HashSet<>(inputs).containsAll(feedbackInputs))
                throw new IllegalArgumentException(
                    "Feedback must also be an input: " + script);
        }
        public String mutationDomain() { return "read_only"; }
        public String barrier() { return "settled_program_no_open_transaction"; }
        public String dependencyKind(String input) {
            return feedbackInputs.contains(input) ?
                "previous_epoch_feedback" : "artifact_input";
        }
    }
    private static void requireBasename(String path) {
        if (path.isBlank() || path.contains("/") || path.contains("\\") || path.equals(".."))
            throw new IllegalArgumentException("Expected artifact basename: " + path);
    }
    private static void requireScript(String script, String role) {
        if (script == null || !script.matches("ST[A-Za-z0-9_]+" + role + "\\.java"))
            throw new IllegalArgumentException("Invalid " + role.toLowerCase(Locale.ROOT) +
                " script: " + script);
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
            List.of("type_family_groups.tsv", "anon_named_type_matches.tsv", "anonymous_type_audit.tsv", "contextual_record_promotions.tsv", "record_identity_view_audit.tsv", "type_family_proposals.tsv", "polymorphic_receiver_callsites.tsv", "type_family_summary.txt"),
            Set.of("callable_family_audit.tsv")),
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

    // Inputs produced by non-cacheable pipeline steps.  They are explicit
    // roots, not silently tolerated missing producers.
    private static final Set<String> EXTERNAL_INPUTS = Set.of(
        "constructor_class_sizes.tsv", "constructor_hierarchy.tsv");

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
    public static void validateDependencyGraph() {
        validateDependencyGraph(STEPS, EXTERNAL_INPUTS);
    }
    static void validateDependencyGraph(List<Step> steps) {
        validateDependencyGraph(steps, Set.of());
    }
    private static void validateDependencyGraph(List<Step> steps,
            Set<String> externalInputs) {
        Map<String, String> producers = new HashMap<>();
        for (Step step : steps)
            for (String output : step.outputs()) {
                String previous = producers.put(output, step.script());
                if (previous != null)
                    throw new IllegalStateException("Ambiguous output producer: " + output);
            }
        Map<String, Set<String>> dependencies = new TreeMap<>();
        for (Step step : steps) {
            Set<String> current = dependencies.computeIfAbsent(step.script(),
                ignored -> new TreeSet<>());
            for (String input : step.inputs()) {
                String producer = producers.get(input);
                if (producer == null && !externalInputs.contains(input))
                    throw new IllegalStateException("Missing producer for " + input +
                        " consumed by " + step.script());
                if (producer == null || step.feedbackInputs().contains(input)) continue;
                if (!producer.equals(step.script())) current.add(producer);
            }
        }
        Set<String> visiting = new HashSet<>(), complete = new HashSet<>();
        for (String script : dependencies.keySet())
            visit(script, dependencies, visiting, complete);
    }
    private static void visit(String script, Map<String, Set<String>> dependencies,
            Set<String> visiting, Set<String> complete) {
        if (complete.contains(script)) return;
        if (!visiting.add(script))
            throw new IllegalStateException("Analyzer dependency cycle at " + script);
        for (String dependency : dependencies.getOrDefault(script, Set.of()))
            visit(dependency, dependencies, visiting, complete);
        visiting.remove(script);
        complete.add(script);
    }
    public static void validateSources(Path scripts) {
        inputs(); outputs(); validateDependencyGraph();
        for (Step step : STEPS)
            if (!Files.isRegularFile(scripts.resolve(step.script())))
                throw new IllegalStateException("Missing registered analyzer: " + step.script());
        for (Action action : concat(ABI_REFRESH.repeated(), ABI_REFRESH.finalizers())) {
            if (action.pair() == null) continue;
            if (!Files.isRegularFile(scripts.resolve(action.pair().analyzer())) ||
                    !Files.isRegularFile(scripts.resolve(action.pair().applier())))
                throw new IllegalStateException("Missing planned pair source: " + action.id());
        }
    }
    private static List<Action> concat(List<Action> first, List<Action> second) {
        List<Action> result = new ArrayList<>(first);
        result.addAll(second);
        return result;
    }
}
