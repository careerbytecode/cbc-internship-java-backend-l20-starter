# Java sources of the Level 12 practice pull requests (read by tools/prs.py).
MYSET = '''import java.nio.file.Files;
import java.nio.file.Path;

/** Your set number (my_set.txt), so every intern's practice limit differs. */
public class MySet {
    public static final int SET = read();

    static int read() {
        try {
            return Integer.parseInt(Files.readString(Path.of("my_set.txt")).trim());
        } catch (java.io.IOException | NumberFormatException e) {
            return 1;
        }
    }
}
'''
HEAD_A = '''import java.util.ArrayList;
import java.util.List;

/** Saved searches: a person keeps up to LIMIT searches. */
public class Saved {
    static int limitFor(int set) {
        return 3 + set % 5;
    }

    public static final int LIMIT = limitFor(MySet.SET);
    final List<String[]> rows = new ArrayList<>();   // {who, q, at}
'''
SAVE_BAD = '''
    /** Save one search; false when the person already keeps LIMIT. */
    public boolean save(String who, String q, long at) {
        int n = 0;
        for (String[] r : rows) if (r[0] == who) n++;
        if (n > LIMIT) return false;
        rows.add(new String[]{who, q, String.valueOf(at)});
        return true;
    }
'''
SAVE_OK = SAVE_BAD.replace("r[0] == who", "r[0].equals(who)").replace("n > LIMIT", "n >= LIMIT")
LIST_BAD = '''
    /** This person's searches, newest first. */
    public List<String> latest(String who) {
        List<String[]> all = new ArrayList<>(rows);
        all.sort((a, b) -> Long.compare(Long.parseLong(b[2]), Long.parseLong(a[2])));
        List<String> out = new ArrayList<>();
        for (String[] r : all) out.add(r[1]);
        return out;
    }

    public static String page(List<String> items) {
        StringBuilder html = new StringBuilder("<ul>");
        for (String q : items) html.append("<li>").append(q).append("</li>");
        return html.append("</ul>").toString();
    }
'''
LIST_OK = '''
    /** This person's searches, newest first. */
    public List<String> latest(String who) {
        List<String[]> mine = new ArrayList<>();
        for (String[] r : rows) if (r[0].equals(who)) mine.add(r);
        mine.sort((a, b) -> Long.compare(Long.parseLong(b[2]), Long.parseLong(a[2])));
        List<String> out = new ArrayList<>();
        for (String[] r : mine) out.add(r[1]);
        return out;
    }

    static String esc(String s) {
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\\"", "&quot;");
    }

    public static String page(List<String> items) {
        StringBuilder html = new StringBuilder("<ul>");
        for (String q : items) html.append("<li>").append(esc(q)).append("</li>");
        return html.append("</ul>").toString();
    }
'''
CLEAR_NIT = '''
    /** Forget every saved search of this person; returns how many. */
    public int clear(String who) {
        int x = rows.size();
        rows.removeIf(r -> r[0].equals(who));
        return x - rows.size();
    }
'''
CLEAR_OK = CLEAR_NIT.replace("int x = ", "int before = ").replace("return x - ", "return before - ")
END = "}\n"
EXPORT_D = '''import java.io.FileWriter;
import java.util.List;

/** Export a person's saved searches to a CSV file. */
public class ExportSaved {
    public static int exportCsv(Saved saved, String who, String path) {
        List<String> rows;
        try {
            rows = saved.latest(who);
        } catch (Exception e) {
            rows = List.of();
        }
        System.out.println("exporting " + rows.size());
        try {
            FileWriter out = new FileWriter(path);
            for (String q : rows) out.write(q + "," + who + "\\n");
        } catch (Exception e) {
        }
        return rows.size();
    }
}
'''
TESTS = {
    "test_save_one": 'check(new Saved().save("asha", "price of rice", 1), "one search is saved");',
    "test_save_counts": 'Saved s = new Saved(); s.save("asha", "a", 1); s.save("asha", "b", 2); check(s.rows.size() == 2, "2 searches kept");',
    "test_two_lists": 'check(new Saved() != new Saved(), "every list is its own");',
    "test_latest_newest_first": 'Saved s = new Saved(); s.save("asha", "old", 1); s.save("asha", "new", 2); check(s.latest("asha").get(0).equals("new"), "newest first");',
    "test_page_lists": 'check(Saved.page(List.of("tea")).contains("<li>tea</li>"), "the page lists the search");',
    "test_clear": 'Saved s = new Saved(); s.save("asha", "a", 1); check(s.clear("asha") == 1, "clear says how many");',
    "test_edge_limit": 'Saved s = new Saved(); for (int k = 0; k < Saved.LIMIT; k++) check(s.save("ravi", "q" + k, k), "save " + k); check(!s.save("ravi", "one too many", 99), "LIMIT + 1 is refused");',
    "test_edge_typed_name": 'Saved s = new Saved(); for (int k = 0; k < Saved.LIMIT; k++) s.save(typed("meera"), "q" + k, k); check(!s.save(typed("meera"), "one too many", 99), "a typed name counts too");',
    "test_edge_people_apart": 'Saved s = new Saved(); s.save("asha", "mine", 1); s.save("ravi", "his", 2); check(s.latest("asha").equals(List.of("mine")), "only my searches");',
    "test_edge_escape": 'check(!Saved.page(List.of("<script>alert(1)</script>")).contains("<script>"), "typed HTML is shown as text");',
    "test_edge_clear_only_mine": 'Saved s = new Saved(); s.save("asha", "a", 1); s.save("ravi", "b", 2); s.clear("asha"); check(s.latest("ravi").equals(List.of("b")), "clear keeps other people");',
    "test_limit_rule": 'for (int s = 1; s <= 20; s++) check(Saved.limitFor(s) == 3 + s % 5, "limit rule for set " + s);   // added after the mutation test',
}


def test_file(names):
    meth = "".join(f"\n    static void {n}() {{\n        {TESTS[n]}\n    }}\n" for n in names)
    table = ", ".join(f'{{"{n}", (Test) SavedTest::{n}}}' for n in names)
    return f'''import java.util.List;
import java.util.Set;

/** Saved searches tests (Level 12 Reviewer). Run: python tools/run_tests.py */
public class SavedTest {{
    static void check(boolean ok, String what) {{ if (!ok) throw new AssertionError(what); }}

    static String typed(String s) {{ return new StringBuilder(s).toString(); }}   // a name typed by a person: a new String, not a literal
{meth}
    interface Test {{ void run() throws Exception; }}

    public static void main(String[] a) {{
        Object[][] tests = {{ {table} }};
        Set<String> only = Set.of(java.util.Arrays.copyOfRange(a, Math.min(1, a.length), a.length));
        int passed = 0, total = 0;
        for (Object[] t : tests) {{
            if (!only.isEmpty() && !only.contains((String) t[0])) continue;
            total++;
            String why = "";
            boolean ok;
            try {{ ((Test) t[1]).run(); ok = true; }} catch (Throwable e) {{ ok = false; why = ": " + e.getMessage(); }}
            if (ok) passed++;
            System.out.println((ok ? "PASS " : "FAIL ") + t[0] + why);
        }}
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
        System.exit(0);
    }}
}}
'''
