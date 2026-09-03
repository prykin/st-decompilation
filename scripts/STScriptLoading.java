// Shared source-bundle loading contract. Loading is not script execution.
import java.io.PrintWriter;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import generic.jar.ResourceFile;
import ghidra.app.script.GhidraScript;
import ghidra.app.script.GhidraScriptProvider;
import ghidra.app.script.GhidraScriptUtil;
import ghidra.app.script.JavaScriptProvider;

public final class STScriptLoading {
    private STScriptLoading() {}

    public record Loaded(String kind, Class<?> type) {}

    /** Resolve compiler-emitted helper classes before a provider bundle refresh. */
    public static void preloadRuntimeTypes() throws ClassNotFoundException {
        ClassLoader loader = STScriptLoading.class.getClassLoader();
        for (Class<?> type : STScriptLoading.class.getDeclaredClasses())
            Class.forName(type.getName(), true, loader);
    }

    public static Loaded load(Path source, PrintWriter diagnostics) throws Exception {
        String name = source.getFileName().toString();
        ResourceFile located = GhidraScriptUtil.findScriptByName(name);
        if (located == null)
            throw new IllegalStateException("Source is not visible to Ghidra: " + name);
        Path actual = Path.of(located.getAbsolutePath()).toAbsolutePath().normalize();
        if (!Files.isSameFile(source, actual))
            throw new IllegalStateException("Ghidra resolves " + name + " to " + actual +
                " instead of repository source " + source);
        GhidraScriptProvider provider = GhidraScriptUtil.getProvider(located);
        if (!(provider instanceof JavaScriptProvider javaProvider))
            throw new IllegalStateException("No Java source provider for " + name);
        Class<?> type = javaProvider.loadClass(located, diagnostics);
        if (!GhidraScript.class.isAssignableFrom(type))
            return new Loaded("helper_loaded", type);
        if (Modifier.isAbstract(type.getModifiers()))
            throw new IllegalStateException("Runnable script is abstract: " + name);
        GhidraScript instance = provider.getScriptInstance(located, diagnostics);
        if (instance == null || instance.getClass() != type)
            throw new IllegalStateException("Wrong/null script instance for " + name);
        return new Loaded("loaded", type);
    }
}
