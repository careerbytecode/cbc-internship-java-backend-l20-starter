import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/** Tags store (pull request 1 by Vikram): save tags for any item in data/tags.txt (one line per item: item=tag1,tag2). */
public class TagStore {
    public static String path = "data/tags.txt";
    public static final int LIMIT = 10;

    public static Map<String, List<String>> load() {
        Map<String, List<String>> d = new TreeMap<>();
        Path p = Paths.get(path);
        if (!Files.exists(p)) {
            return d;
        }
        try {
            for (String line : Files.readAllLines(p)) {
                int eq = line.indexOf('=');
                if (eq < 0) {
                    continue;
                }
                List<String> tags = new ArrayList<>();
                for (String t : line.substring(eq + 1).split(",")) {
                    if (!t.isEmpty()) {
                        tags.add(t);
                    }
                }
                d.put(line.substring(0, eq), tags);
            }
        } catch (IOException e) {
            throw new IllegalStateException("cannot read " + path, e);
        }
        return d;
    }

    public static void save(Map<String, List<String>> d) {
        try {
            Path p = Paths.get(path);
            if (p.getParent() != null) {
                Files.createDirectories(p.getParent());
            }
            List<String> lines = new ArrayList<>();
            for (Map.Entry<String, List<String>> e : new TreeMap<>(d).entrySet()) {
                lines.add(e.getKey() + "=" + String.join(",", e.getValue()));
            }
            Path tmp = Paths.get(path + ".tmp");
            Files.write(tmp, lines);
            Files.move(tmp, p, StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            throw new IllegalStateException("cannot write " + path, e);
        }
    }

    public static String norm(String tag) {
        String t = String.valueOf(tag).strip().toLowerCase(Locale.ROOT).replace(" ", "-").replace(",", "-");
        return t.length() > 30 ? t.substring(0, 30) : t;
    }
}
