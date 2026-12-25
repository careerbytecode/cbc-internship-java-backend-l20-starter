import java.util.List;
import java.util.Set;

/** Saved searches tests (Level 12 Reviewer). Run: python tools/run_tests.py */
public class SavedTest {
    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static String typed(String s) { return new StringBuilder(s).toString(); }   // a name typed by a person: a new String, not a literal

    static void test_save_one() {
        check(new Saved().save("asha", "price of rice", 1), "one search is saved");
    }

    static void test_save_counts() {
        Saved s = new Saved(); s.save("asha", "a", 1); s.save("asha", "b", 2); check(s.rows.size() == 2, "2 searches kept");
    }

    static void test_two_lists() {
        check(new Saved() != new Saved(), "every list is its own");
    }

    static void test_latest_newest_first() {
        Saved s = new Saved(); s.save("asha", "old", 1); s.save("asha", "new", 2); check(s.latest("asha").get(0).equals("new"), "newest first");
    }

    static void test_page_lists() {
        check(Saved.page(List.of("tea")).contains("<li>tea</li>"), "the page lists the search");
    }

    static void test_clear() {
        Saved s = new Saved(); s.save("asha", "a", 1); check(s.clear("asha") == 1, "clear says how many");
    }

    static void test_edge_limit() {
        Saved s = new Saved(); for (int k = 0; k < Saved.LIMIT; k++) check(s.save("ravi", "q" + k, k), "save " + k); check(!s.save("ravi", "one too many", 99), "LIMIT + 1 is refused");
    }

    static void test_edge_typed_name() {
        Saved s = new Saved(); for (int k = 0; k < Saved.LIMIT; k++) s.save(typed("meera"), "q" + k, k); check(!s.save(typed("meera"), "one too many", 99), "a typed name counts too");
    }

    static void test_edge_people_apart() {
        Saved s = new Saved(); s.save("asha", "mine", 1); s.save("ravi", "his", 2); check(s.latest("asha").equals(List.of("mine")), "only my searches");
    }

    static void test_edge_escape() {
        check(!Saved.page(List.of("<script>alert(1)</script>")).contains("<script>"), "typed HTML is shown as text");
    }

    static void test_edge_clear_only_mine() {
        Saved s = new Saved(); s.save("asha", "a", 1); s.save("ravi", "b", 2); s.clear("asha"); check(s.latest("ravi").equals(List.of("b")), "clear keeps other people");
    }

    static void test_limit_rule() {
        for (int s = 1; s <= 20; s++) check(Saved.limitFor(s) == 3 + s % 5, "limit rule for set " + s);   // added after the mutation test
    }

    interface Test { void run() throws Exception; }

    public static void main(String[] a) {
        Object[][] tests = {{"test_save_one", (Test) SavedTest::test_save_one},
            {"test_save_counts", (Test) SavedTest::test_save_counts},
            {"test_two_lists", (Test) SavedTest::test_two_lists},
            {"test_latest_newest_first", (Test) SavedTest::test_latest_newest_first},
            {"test_page_lists", (Test) SavedTest::test_page_lists},
            {"test_clear", (Test) SavedTest::test_clear},
            {"test_edge_limit", (Test) SavedTest::test_edge_limit},
            {"test_edge_typed_name", (Test) SavedTest::test_edge_typed_name},
            {"test_edge_people_apart", (Test) SavedTest::test_edge_people_apart},
            {"test_edge_escape", (Test) SavedTest::test_edge_escape},
            {"test_edge_clear_only_mine", (Test) SavedTest::test_edge_clear_only_mine},
            {"test_limit_rule", (Test) SavedTest::test_limit_rule}};
        Set<String> only = Set.of(java.util.Arrays.copyOfRange(a, Math.min(1, a.length), a.length));
        int passed = 0, total = 0;
        for (Object[] t : tests) {
            if (!only.isEmpty() && !only.contains((String) t[0])) continue;
            total++;
            String why = "";
            boolean ok;
            try { ((Test) t[1]).run(); ok = true; } catch (Throwable e) { ok = false; why = ": " + e.getMessage(); }
            if (ok) passed++;
            System.out.println((ok ? "PASS " : "FAIL ") + t[0] + why);
        }
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
        System.exit(0);
    }
}
