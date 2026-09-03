// Pure composition of the address-stable per-function exporter cache key.
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

public final class STExportFingerprint {
    private STExportFingerprint() { }

    public record Callee(String identity, String signature, String convention,
        String callFixup) { }

    public record CodeUnitBytes(String address, byte[] bytes, String fallback) {
        public CodeUnitBytes {
            bytes = bytes == null ? null : bytes.clone();
        }
        @Override
        public byte[] bytes() {
            return bytes == null ? null : bytes.clone();
        }
    }

    public record Input(
        String typeFingerprint,
        String functionName,
        String signature,
        String convention,
        String callFixup,
        boolean thunk,
        String thunkTarget,
        boolean noReturn,
        boolean varArgs,
        String functionComment,
        String repeatableComment,
        String parameters,
        String locals,
        List<String> tags,
        List<String> callers,
        List<String> callees,
        List<Callee> calleeSignatures,
        List<String> stringsUsed,
        List<String> globalsUsed,
        List<String> comments,
        String symbolFingerprint,
        String compositeStringGuard,
        List<CodeUnitBytes> instructions) {
        public Input {
            tags = List.copyOf(tags);
            callers = List.copyOf(callers);
            callees = List.copyOf(callees);
            calleeSignatures = List.copyOf(calleeSignatures);
            stringsUsed = List.copyOf(stringsUsed);
            globalsUsed = List.copyOf(globalsUsed);
            comments = List.copyOf(comments);
            instructions = List.copyOf(instructions);
        }
    }

    public record Result(String canonical, String paddedCallFixup) { }

    public static Result compute(Input input) throws Exception {
        MessageDigest canonical = MessageDigest.getInstance("SHA-256");
        MessageDigest padded = MessageDigest.getInstance("SHA-256");
        addBoth(canonical, padded, input.typeFingerprint);
        addBoth(canonical, padded, input.functionName);
        addBoth(canonical, padded, input.signature);
        addBoth(canonical, padded, input.convention);
        if (safe(input.callFixup).isEmpty()) add(padded, "");
        else addBoth(canonical, padded, input.callFixup);
        addBoth(canonical, padded, Boolean.toString(input.thunk));
        if (input.thunk) addBoth(canonical, padded, input.thunkTarget);
        addBoth(canonical, padded, Boolean.toString(input.noReturn));
        addBoth(canonical, padded, Boolean.toString(input.varArgs));
        addBoth(canonical, padded, input.functionComment);
        addBoth(canonical, padded, input.repeatableComment);
        addBoth(canonical, padded, input.parameters);
        addBoth(canonical, padded, input.locals);
        addBoth(canonical, padded, String.join("\n", input.tags));
        addBoth(canonical, padded, String.join("\n", input.callers));
        addBoth(canonical, padded, String.join("\n", input.callees));

        List<String> canonicalCallees = new ArrayList<>();
        List<String> paddedCallees = new ArrayList<>();
        for (Callee callee : input.calleeSignatures) {
            String base = safe(callee.identity) + "\u0000" + safe(callee.signature) +
                "\u0000" + safe(callee.convention);
            String fixup = safe(callee.callFixup);
            canonicalCallees.add(fixup.isEmpty() ? base : base + "\u0000" + fixup);
            paddedCallees.add(base + "\u0000" + fixup);
        }
        canonicalCallees.sort(Comparator.naturalOrder());
        paddedCallees.sort(Comparator.naturalOrder());
        add(canonical, String.join("\n", canonicalCallees));
        add(padded, String.join("\n", paddedCallees));

        addBoth(canonical, padded, String.join("\n", input.stringsUsed));
        addBoth(canonical, padded, String.join("\n", input.globalsUsed));
        addBoth(canonical, padded, String.join("\n", input.comments));
        addBoth(canonical, padded, input.symbolFingerprint);
        if (!safe(input.compositeStringGuard).isEmpty())
            addBoth(canonical, padded, input.compositeStringGuard);
        for (CodeUnitBytes instruction : input.instructions) {
            addBoth(canonical, padded, instruction.address);
            if (instruction.bytes != null) {
                canonical.update(instruction.bytes);
                padded.update(instruction.bytes);
            }
            else addBoth(canonical, padded, instruction.fallback);
        }
        return new Result(hex(canonical), hex(padded));
    }

    private static String safe(String value) { return value == null ? "" : value; }
    private static void addBoth(MessageDigest first, MessageDigest second, String value) {
        add(first, safe(value));
        add(second, safe(value));
    }
    private static void add(MessageDigest digest, String value) {
        digest.update(safe(value).getBytes(StandardCharsets.UTF_8));
        digest.update((byte)0);
    }
    private static String hex(MessageDigest digest) {
        StringBuilder result = new StringBuilder();
        for (byte value : digest.digest())
            result.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return result.toString();
    }
}
