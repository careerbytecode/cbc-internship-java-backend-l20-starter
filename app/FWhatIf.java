import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/** F7 Try other values (Level 15 Innovator, your own idea): POST /api/whatif with the API key and {"input": {...}, "field": "name"}
 *  answers what your app would say if that ONE field had other values real people used (from your set's samples).
 *  Without "field" it ranks every field by how often it changes the answer. "limit" = 3 to 10 values (default 5). */
public class FWhatIf implements Feature {
    public String method() { return "POST"; }
    public String path() { return "/api/whatif"; }
    public boolean needKey() { return true; }
    public String does() { return "Try other values: what the answer would be if one field changed"; }

    /** n other values of one field, spread out, never the one you have: a choice field tries its other choices, a number field
     *  the values real people used (your set's samples). */
    static List<Object> valuesFor(String field, int set, int n, Object base) {
        List<Object> seen = new ArrayList<>();
        Object choices = Core.FIELDS.get(field).get("choices");
        if (choices instanceof List) {
            for (Object v : (List<?>) choices) if (!v.equals(base)) seen.add(v);
        } else {
            for (int k = 0; k < 60; k++) {
                Object v = Core.sample(set, k).get(field);
                if (v != null && !v.equals(base) && !seen.contains(v)) seen.add(v);
            }
            seen.sort(Comparator.comparingDouble(v -> ((Number) v).doubleValue()));
        }
        if (seen.size() <= n) return seen;
        List<Object> spread = new ArrayList<>();
        for (int i = 0; i < n; i++) spread.add(seen.get((int) Math.round(i * (seen.size() - 1) / (double) (n - 1))));
        return spread;
    }

    /** The tries for one field: [{value, answer, changed}], the answers that change first. changed = another label. */
    static List<Map<String, Object>> whatif(Map<String, Object> x, String field, int set, int n) {
        Object base = Core.predict(x).get("label");
        List<Map<String, Object>> out = new ArrayList<>(), same = new ArrayList<>();
        for (Object v : valuesFor(field, set, n, x.get(field))) {
            Map<String, Object> y = new LinkedHashMap<>(x);
            y.put(field, v);
            Map<String, Object> o = Core.predict(y);
            boolean changed = !Objects.equals(o.get("label"), base);
            (changed ? out : same).add(V2.obj("value", v, "answer", o, "changed", changed));
        }
        out.addAll(same);
        return out;
    }

    /** Every field with how often it changes the answer, the field that matters most first. */
    static List<Map<String, Object>> explain(Map<String, Object> x, int set, int n) {
        List<Map<String, Object>> rank = new ArrayList<>();
        for (String f : Core.FIELDS.keySet()) {
            List<Map<String, Object>> t = whatif(x, f, set, n);
            rank.add(V2.obj("field", f, "changes", t.stream().filter(m -> (Boolean) m.get("changed")).count(), "tries", t.size()));
        }
        List<String> order = new ArrayList<>(Core.FIELDS.keySet());
        rank.sort(Comparator.comparingLong((Map<String, Object> r) -> -(Long) r.get("changes")).thenComparingInt(r -> order.indexOf((String) r.get("field"))));
        return rank;
    }

    public Web.Reply handle(Store store, Map<String, String> query, byte[] body) throws Exception {
        Object raw;
        try {
            raw = Json.parse(new String(body, StandardCharsets.UTF_8));
        } catch (RuntimeException e) {
            return Web.json(400, Map.of("error", "the body is not JSON"));
        }
        if (!(raw instanceof Map)) return Web.json(400, Map.of("error", "send a JSON object with input and field"));
        Map<?, ?> req = (Map<?, ?>) raw;
        Map<String, Object> clean = new LinkedHashMap<>();
        List<String> errs = Check.validate(req.get("input"), Core.FIELDS, clean);
        if (!errs.isEmpty()) return Web.json(400, V2.obj("error", "bad input", "errors", errs));
        Object limit = req.containsKey("limit") ? req.get("limit") : Long.valueOf(5);
        if (!(limit instanceof Long) || (Long) limit < 3 || (Long) limit > 10) return Web.json(400, Map.of("error", "limit must be a whole number from 3 to 10"));
        int n = (int) (long) (Long) limit;
        Object field = req.get("field");
        if (field == null) return Web.json(200, V2.obj("rank", explain(clean, MySet.SET, n)));
        if (!(field instanceof String) || !Core.FIELDS.containsKey(field)) return Web.json(400, Map.of("error", "field must be one of " + String.join(", ", Core.FIELDS.keySet())));
        return Web.json(200, V2.obj("field", field, "answer", Core.predict(clean), "tries", whatif(clean, (String) field, MySet.SET, n)));
    }
}
