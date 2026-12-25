import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** API (pull request 2 by Arjun): addTag, tagsOf, removeTag and find. */
public class Tags {
    public static List<String> addTag(Object item, String tag) {
        String t = TagStore.norm(tag);
        if (t.isEmpty()) {
            throw new IllegalArgumentException("empty tag");
        }
        Map<String, List<String>> d = TagStore.load();
        List<String> tags = d.computeIfAbsent(String.valueOf(item), k -> new ArrayList<>());
        if (!tags.contains(t)) {
            if (tags.size() >= TagStore.LIMIT) {
                throw new IllegalArgumentException("at most 10 tags");
            }
            tags.add(t);
        }
        TagStore.save(d);
        return sorted(tags);
    }

    public static List<String> tagsOf(Object item) {
        return sorted(TagStore.load().getOrDefault(String.valueOf(item), List.of()));
    }

    public static List<String> removeTag(Object item, String tag) {
        Map<String, List<String>> d = TagStore.load();
        List<String> tags = d.get(String.valueOf(item));
        if (tags != null) {
            tags.remove(TagStore.norm(tag));
        }
        TagStore.save(d);
        return sorted(d.getOrDefault(String.valueOf(item), List.of()));
    }

    public static List<String> find(String tag) {
        String t = TagStore.norm(tag);
        List<String> out = new ArrayList<>();
        for (Map.Entry<String, List<String>> e : TagStore.load().entrySet()) {
            if (e.getValue().contains(t)) {
                out.add(e.getKey());
            }
        }
        Collections.sort(out);
        return out;
    }

    static List<String> sorted(Collection<String> c) {
        List<String> l = new ArrayList<>(c);
        Collections.sort(l);
        return l;
    }
}
