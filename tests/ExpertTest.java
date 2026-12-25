import java.nio.file.Files;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Edge tests (Level 16 Expert): one test per bug kind in tools/expert.py, right at the edge where bugs hide. Run: python tools/run_tests.py */
public class ExpertTest {
    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static List<String> errs(Object... kv) {
        Map<String, Object> in = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) in.put((String) kv[i], kv[i + 1]);
        return Check.validate(in, Core.FIELDS, new LinkedHashMap<>());
    }

    static void test_min_is_allowed() { check(errs("product", "cake", "qty", 1L, "stock", 0L).isEmpty(), "qty 1 and stock 0 are allowed"); }
    static void test_max_is_allowed() { check(errs("product", "cake", "qty", 1000L, "stock", 100000L).isEmpty(), "qty 1000 and stock 100000 are allowed"); }

    static void test_limit_is_exact() {
        Auth.RateLimit rl = new Auth.RateLimit(3, 60_000);
        check(rl.allow("a", 0) && rl.allow("a", 1) && rl.allow("a", 2), "3 calls are allowed");
        check(!rl.allow("a", 3), "the 4th call in the minute waits");
    }

    static void test_limit_window_is_a_minute() {
        Auth.RateLimit rl = new Auth.RateLimit(3, 60_000);
        for (int i = 0; i < 3; i++) rl.allow("a", 0);
        check(!rl.allow("a", 59_999), "still waiting just before a minute");
        check(rl.allow("a", 60_000), "free again after a minute");
    }

    static void test_recent_is_newest_first() throws Exception {
        Store st = new Store(Files.createTempDirectory("expert").resolve("answers.jsonl").toString());
        for (int i = 0; i < 3; i++) st.add(Map.of("product", "cake", "qty", (long) i + 1, "stock", 5L), Map.of("label", "ship"));
        List<Map<String, Object>> r = st.recent(2);
        check(((Number) r.get(0).get("id")).longValue() == 3 && ((Number) r.get(1).get("id")).longValue() == 2, "recent = the newest first");
    }

    static void test_empty_is_missing() { check(errs("product", "", "qty", 1L, "stock", 0L).contains("product: missing"), "an empty text is missing"); }

    interface Test { void run() throws Exception; }

    public static void main(String[] a) {
        Object[][] tests = {{"test_min_is_allowed", (Test) ExpertTest::test_min_is_allowed}, {"test_max_is_allowed", (Test) ExpertTest::test_max_is_allowed},
                            {"test_limit_is_exact", (Test) ExpertTest::test_limit_is_exact}, {"test_limit_window_is_a_minute", (Test) ExpertTest::test_limit_window_is_a_minute},
                            {"test_recent_is_newest_first", (Test) ExpertTest::test_recent_is_newest_first}, {"test_empty_is_missing", (Test) ExpertTest::test_empty_is_missing}};
        int passed = 0;
        for (Object[] x : tests) {
            boolean good;
            String why = "";
            try { ((Test) x[1]).run(); good = true; } catch (Throwable e) { good = false; why = ": " + e.getMessage(); }
            if (good) passed++;
            System.out.println((good ? "PASS " : "FAIL ") + x[0] + why);
        }
        System.out.println("passed=" + passed);
        System.out.println("total=" + tests.length);
        System.exit(0);
    }
}
