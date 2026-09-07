// Pure presentation passes. Order remains explicit in STDecompExport.
// These spelling rules do not infer Program types or machine evidence.
import java.util.*;
import java.util.regex.*;

public final class STExportText {
    private STExportText() {}
    public record Result(String code, int replacements) {}
    private static final Pattern SIMPLE_BYTE_OFFSET_DEREFERENCE = Pattern.compile(
        "\\*\\s*\\(\\s*(?<type>byte|char|undefined1)\\s*\\*\\s*\\)\\s*" +
        "\\(\\s*(?<base>[A-Za-z_$][A-Za-z0-9_$]*)\\s*" +
        "(?<operator>[+-])\\s*(?<offset>0[xX][0-9A-Fa-f]+|[0-9]+)\\s*\\)");

    private static final Pattern TYPED_NULL_POINTER = Pattern.compile(
        "\\((?:const\\s+)?(?:struct\\s+|class\\s+)?" +
        "[A-Za-z_$][A-Za-z0-9_$:<>]*(?:\\s+[A-Za-z_$][A-Za-z0-9_$:<>]*)*" +
        "\\s*\\*+\\s*\\)\\s*0x0\\b");

    public static final Pattern NULLPTR_SWITCH_CASE = Pattern.compile(
        "(?m)^(?<indent>[ \\t]*)case[ \\t]+nullptr[ \\t]*:");

    private static final String SIMPLE_ARITHMETIC_VALUE =
        "\\*?[A-Za-z_$][A-Za-z0-9_$]*(?:\\[[^\\]\\r\\n]+\\])?";
    private static final Pattern SIGNED_DIVIDE_BY_FOUR = Pattern.compile(
        "\\(int\\)\\([ \\t]*(?<value>" + SIMPLE_ARITHMETIC_VALUE + ")" +
        "[ \\t]*\\+[ \\t]*\\([ \\t]*(?:\\(int\\)[ \\t]*)?\\k<value>" +
        "[ \\t]*>>[ \\t]*0x1f[ \\t]*&[ \\t]*3U\\)[ \\t]*\\)" +
        "[ \\t]*>>[ \\t]*2"
    );

    private static final Pattern FIXED_16_ROUND = Pattern.compile(
        "(?<value>" + SIMPLE_ARITHMETIC_VALUE + ")" +
        "[ \\t]*\\+[ \\t]*0x8000[ \\t]*>>[ \\t]*0x10"
    );

    /** Exact x86 pointer-step spelling, not an inferred pointee or array type.
     * Direct addition is in declared elements; an explicit (int) address is
     * in bytes. Unknown widths, changed cast types and compound expressions
     * are refused. The caller separately proves the copy/zero loop body.
     */
    public static boolean exactPointerAdvance(String statement, String name,
            String pointerType, int pointeeWidth, int transferWidth) {
        if (statement == null || name == null || pointerType == null ||
                pointeeWidth <= 0 || transferWidth <= 0 ||
                !name.matches("[A-Za-z_$][A-Za-z0-9_$]*")) return false;
        String variable = Pattern.quote(name);
        String literal = "(?<step>0[xX][0-9A-Fa-f]+|[0-9]+)";
        Matcher direct = Pattern.compile("^" + variable + "\\s*=\\s*" + variable +
            "\\s*\\+\\s*" + literal + ";$").matcher(statement.trim());
        Matcher bytes = Pattern.compile("^" + variable + "\\s*=\\s*\\(" +
            "(?<cast>[A-Za-z_$][A-Za-z0-9_$: \\t]*\\s*\\*+[ \\t]*)\\)\\s*" +
            "\\(\\(int\\)\\s*" + variable + "\\s*\\+\\s*" + literal + "\\);$")
            .matcher(statement.trim());
        boolean elements = direct.matches();
        if (!elements && (!bytes.matches() ||
                !bytes.group("cast").replaceAll("\\s+", "").equals(pointerType.replaceAll("\\s+", ""))))
            return false;
        String text = (elements ? direct : bytes).group("step");
        long step;
        try { step = text.regionMatches(true, 0, "0x", 0, 2) ?
            Long.parseLong(text.substring(2), 16) : Long.parseLong(text); }
        catch (NumberFormatException invalid) { return false; }
        // The bounded positive test also makes the multiplication overflow-free.
        return step > 0 && step <= transferWidth &&
            step * (elements ? pointeeWidth : 1L) == transferWidth;
    }

    public static Result normalizeRedundantSignedNarrowPromotions(String code) {
        if (code == null || code.isEmpty() || !code.contains("(int)"))
            return new Result(code, 0);
        Matcher matcher = Pattern.compile("\\(int\\)\\s*(?=\\(short\\))")
            .matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            matcher.appendReplacement(output, "");
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeSimpleByteOffsetDereferences(String code) {
        if (code == null || code.isEmpty()) return new Result(code, 0);
        Matcher matcher = SIMPLE_BYTE_OFFSET_DEREFERENCE.matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            String offset = matcher.group("offset");
            if (matcher.group("operator").equals("-")) offset = "-" + offset;
            String replacement = "((" + matcher.group("type") + " *)" +
                matcher.group("base") + ")[" + offset + "]";
            matcher.appendReplacement(output, Matcher.quoteReplacement(replacement));
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeTypedNullPointers(String code) {
        Matcher matcher = TYPED_NULL_POINTER.matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            matcher.appendReplacement(output, "nullptr");
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeNullSwitchCases(String code) {
        if (code == null || code.isEmpty() || !code.contains("case nullptr"))
            return new Result(code, 0);
        Matcher matcher = NULLPTR_SWITCH_CASE.matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            matcher.appendReplacement(output,
                Matcher.quoteReplacement(matcher.group("indent") + "case 0:"));
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeSignedQuartering(String code) {
        Matcher matcher = SIGNED_DIVIDE_BY_FOUR.matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            matcher.appendReplacement(output, Matcher.quoteReplacement(
                "STSignedDiv4(" + matcher.group("value") + ")"));
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeFixed16Rounding(String code) {
        Matcher matcher = FIXED_16_ROUND.matcher(code);
        StringBuffer output = new StringBuffer();
        int replacements = 0;
        while (matcher.find()) {
            matcher.appendReplacement(output, Matcher.quoteReplacement(
                "STRoundFixed16(" + matcher.group("value") + ")"));
            replacements++;
        }
        matcher.appendTail(output);
        return new Result(output.toString(), replacements);
    }
    public static Result normalizeDetachedSemicolons(String code) {
        String[] lines = code.split("\\R", -1);
        List<String> output = new ArrayList<>();
        int replacements = 0;
        for (String line : lines) {
            if (line.trim().equals(";")) {
                int previous = output.size() - 1;
                while (previous >= 0 && output.get(previous).trim().isEmpty())
                    previous--;
                if (previous >= 0 && output.get(previous).stripTrailing().endsWith(")")) {
                    output.set(previous, output.get(previous).stripTrailing() + ";");
                    replacements++;
                    continue;
                }
            }
            output.add(line);
        }
        return new Result(
            String.join(System.lineSeparator(), output), replacements);
    }
}
