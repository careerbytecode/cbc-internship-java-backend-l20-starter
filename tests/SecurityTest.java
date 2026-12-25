import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.Map;
import java.util.stream.Stream;

/** Level 11 Guardian: 6 tests for the security work (headers, duplicate keys, lockout, strangers, HTML, CSV). Run: python tools/run_tests.py */
public class SecurityTest {
    static final HttpClient C = HttpClient.newHttpClient();
    static final String KEY = String.join("-", "security", "test", "only");   // a practice key, only for this run
    static int set = 1;
    static String base;

    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static HttpResponse<String> send(String method, String path, String body, String key) throws Exception {
        HttpRequest.Builder b = HttpRequest.newBuilder(URI.create(base + path));
        if (key != null) b.header("X-API-Key", key);
        b.method(method, body == null ? HttpRequest.BodyPublishers.noBody() : HttpRequest.BodyPublishers.ofString(body));
        return C.send(b.build(), HttpResponse.BodyHandlers.ofString());
    }

    /** One app with 5 answers (the lockout test runs last: it locks this address out). */
    static void start() throws Exception {
        Path dir = Path.of("data", "sectest");
        if (Files.exists(dir)) try (Stream<Path> w = Files.walk(dir)) { for (Path f : w.sorted(Comparator.reverseOrder()).toList()) Files.delete(f); }
        base = "http://127.0.0.1:" + Web.start(0, Auth.hash(KEY), 100000, dir.toString()).getAddress().getPort();
        for (int k = 0, saved = 0; saved < 5 && k < 900; k++) if (send("POST", "/api/predict", Json.str(Core.sample(set, k)), KEY).statusCode() == 200) saved++;
    }

    static void headersOnEveryAnswer() throws Exception {
        for (String p : new String[]{"/", "/api/stats", "/nothing-here"}) {
            var h = send("GET", p, null, null).headers();
            for (String n : new String[]{"X-Frame-Options", "Content-Security-Policy", "Referrer-Policy", "Permissions-Policy", "Strict-Transport-Security"})
                check(h.firstValue(n).isPresent(), n + " missing on " + p);
        }
        check(send("GET", "/api/stats", null, null).headers().firstValue("Cache-Control").orElse("").equals("no-store"), "API answers must not be cached");
    }

    static void duplicateKeysRefused() throws Exception {
        String one = Json.str(Core.sample(set, 0));
        String twice = one.substring(0, one.length() - 1) + "," + one.substring(1);   // every key twice
        check(send("POST", "/api/predict", twice, KEY).statusCode() == 400, "a body with a key twice gets 400");
    }

    @SuppressWarnings("unchecked")
    static void strangersSeeNoInputs() throws Exception {
        check(!send("GET", "/api/search?limit=5", null, null).body().contains("\"input\""), "search shows inputs to a stranger");
        check(!send("GET", "/api/answer?id=1", null, null).body().contains("\"input\""), "one answer shows its input to a stranger");
        check(send("GET", "/api/answer?id=1", null, KEY).body().contains("\"input\""), "your key still shows the input");
    }

    static void typedHtmlIsEscaped() throws Exception {
        String bad = "<script>alert(1)</script>";
        String page = send("GET", "/check?" + Core.FIELDS.keySet().iterator().next() + "=" + URLEncoder.encode(bad, StandardCharsets.UTF_8), null, null).body();
        check(!page.contains(bad) && !send("GET", "/", null, null).body().contains("<script>alert"), "typed HTML comes back as text");
    }

    static void csvCellsCannotRun() {
        for (String f : new String[]{"=1+1", "+1", "-1", "@SUM(A1)"}) check(FExport.cell(f).startsWith("'") || FExport.cell(f).startsWith("\"'"), "the cell " + f + " could run in a spreadsheet");
    }

    static void wrongKeysLockOut() throws Exception {
        int[] got = new int[11];
        for (int i = 0; i < 11; i++) got[i] = send("GET", "/api/recent", null, "wrong-" + i).statusCode();
        check(got[9] == 401 && got[10] == 429 && send("GET", "/api/recent", null, KEY).statusCode() == 429, "10 wrong keys = 401, then this address waits (429)");
    }

    interface Test { void run() throws Exception; }

    public static void main(String[] a) throws Exception {
        set = Integer.parseInt(a[0]);
        start();
        Object[][] tests = {{"security headers on every answer", (Test) SecurityTest::headersOnEveryAnswer}, {"duplicate keys refused", (Test) SecurityTest::duplicateKeysRefused},
                            {"strangers see no inputs", (Test) SecurityTest::strangersSeeNoInputs}, {"typed HTML is escaped", (Test) SecurityTest::typedHtmlIsEscaped},
                            {"CSV cells cannot run", (Test) SecurityTest::csvCellsCannotRun}, {"wrong keys lock out", (Test) SecurityTest::wrongKeysLockOut}};
        int passed = 0;
        for (Object[] t : tests) {
            boolean ok;
            String why = "";
            try { ((Test) t[1]).run(); ok = true; } catch (Throwable e) { ok = false; why = ": " + e.getMessage(); }
            if (ok) passed++;
            System.out.println((ok ? "PASS " : "FAIL ") + t[0] + why);
        }
        System.out.println("passed=" + passed);
        System.out.println("total=" + tests.length);
        System.exit(0);
    }
}
