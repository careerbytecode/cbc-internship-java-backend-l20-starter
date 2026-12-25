import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

/** Job queue tests (Level 13 Architect): 6 tests. Run: python tools/run_tests.py */
public class JobsTest {
    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static long[] t = {0};
    static Jobs fresh() { t[0] = 0; return new Jobs(null, () -> t[0]); }
    static Map<String, Consumer<Map<String, Object>>> ok = Map.of("export", p -> { });
    static Map<String, Consumer<Map<String, Object>>> fails = Map.of("export", p -> { throw new IllegalStateException("partner did not answer"); });

    static void test_add_then_run() throws Exception {
        Jobs q = fresh(); long id = q.add("export", Map.of(), null);
        check(q.get(id).state.equals("waiting"), "a new job waits");
        check(q.runOnce(ok).state.equals("done") && q.runOnce(ok) == null, "the worker runs it once");
    }

    static void test_oldest_first() throws Exception {
        Jobs q = fresh(); q.add("export", Map.of("n", 1), null); t[0] = 5; q.add("export", Map.of("n", 2), null);
        check(q.runOnce(ok).id == 1, "the oldest due job runs first");
    }

    static void test_retry_waits() throws Exception {
        Jobs q = fresh(); long id = q.add("export", Map.of(), null);
        q.runOnce(fails);
        check(q.get(id).state.equals("waiting") && q.nextDue() == 2000, "first wait 2 s");
        check(q.runOnce(fails) == null, "not before it is due");
        t[0] = 2000; q.runOnce(fails);
        check(q.nextDue() == 6000, "second wait 4 s");
    }

    static void test_dead_after_3() throws Exception {
        Jobs q = fresh(); long id = q.add("export", Map.of(), null);
        for (int i = 0; i < 3; i++) { q.runOnce(fails); t[0] = Math.max(t[0], q.nextDue()); }
        check(q.get(id).state.equals("dead") && q.get(id).tries == 3, "dead after 3 tries");
        check(q.get(id).error.contains("partner did not answer"), "the error is kept");
    }

    static void test_same_key_one_job() throws Exception {
        Jobs q = fresh();
        long a = q.add("export", Map.of(), "asha-1"), b = q.add("export", Map.of(), "asha-1"), c = q.add("export", Map.of(), "ravi-1");
        check(a == b && a != c && q.size() == 2, "the same key = the same job");
    }

    static void test_saved_to_file() throws Exception {
        Path dir = Files.createTempDirectory("jobs");
        Path f = dir.resolve("jobs.jsonl");
        Jobs q = new Jobs(f, () -> 0L); q.add("export", Map.of(), "k"); q.runOnce(ok);
        String s = Files.readString(f);
        check(s.contains("\"state\":\"done\"") && s.lines().count() == 1, "the queue is saved as one JSON line per job");
        Map<String, Integer> want = new HashMap<>(); want.put("done", 1);
        check(q.counts().equals(want), "counts by state");
    }

    interface Test { void run() throws Exception; }

    public static void main(String[] a) {
        Object[][] tests = {{"test_add_then_run", (Test) JobsTest::test_add_then_run}, {"test_oldest_first", (Test) JobsTest::test_oldest_first},
                            {"test_retry_waits", (Test) JobsTest::test_retry_waits}, {"test_dead_after_3", (Test) JobsTest::test_dead_after_3},
                            {"test_same_key_one_job", (Test) JobsTest::test_same_key_one_job}, {"test_saved_to_file", (Test) JobsTest::test_saved_to_file}};
        int passed = 0, total = 0;
        for (Object[] x : tests) {
            total++;
            String why = "";
            boolean good;
            try { ((Test) x[1]).run(); good = true; } catch (Throwable e) { good = false; why = ": " + e.getMessage(); }
            if (good) passed++;
            System.out.println((good ? "PASS " : "FAIL ") + x[0] + why);
        }
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
        System.exit(0);
    }
}
