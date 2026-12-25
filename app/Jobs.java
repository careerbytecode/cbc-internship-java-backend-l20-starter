import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.Consumer;
import java.util.function.LongSupplier;

/** Slow work goes to a queue (app/Jobs.java, Level 13 Architect). A job waits in data/jobs.jsonl; a worker runs it later, so the
 *  person never waits. A failed job is tried again after 2, 4 and 8 seconds; after 3 failed tries it is "dead" and a person
 *  looks at it. The same idempotency key twice = one job (a double click never makes two exports). */
public class Jobs {
    public static final int MAX_TRIES = 3;

    public static class Job {
        public final long id; public final String kind; public final Map<String, Object> payload; public final String key;
        public String state = "waiting"; public int tries; public long runAt; public String error = "";
        Job(long id, String kind, Map<String, Object> payload, String key, long runAt) { this.id = id; this.kind = kind; this.payload = payload; this.key = key; this.runAt = runAt; }
        Map<String, Object> row() { return V2.obj("id", id, "kind", kind, "payload", payload, "key", key == null ? "" : key, "state", state, "tries", tries, "run_at", runAt, "error", error); }
    }

    private final List<Job> jobs = new ArrayList<>();
    private final Path file;           // null = only in memory (the tests)
    private final LongSupplier clock;  // milliseconds; the tests use a pretend clock

    public Jobs(Path file, LongSupplier clock) { this.file = file; this.clock = clock; }

    /** Queue one job; returns its id. The same key again returns the first job's id. */
    public synchronized long add(String kind, Map<String, Object> payload, String key) throws IOException {
        if (key != null) for (Job j : jobs) if (key.equals(j.key)) return j.id;
        Job j = new Job(jobs.size() + 1, kind, payload, key, clock.getAsLong());
        jobs.add(j); save();
        return j.id;
    }

    /** Run the oldest job that is due. Returns it (with its new state), or null when nothing is due. */
    public synchronized Job runOnce(Map<String, Consumer<Map<String, Object>>> handlers) throws IOException {
        Job due = null;
        for (Job j : jobs) if (j.state.equals("waiting") && j.runAt <= clock.getAsLong() && (due == null || j.runAt < due.runAt)) due = j;
        if (due == null) return null;
        try {
            handlers.get(due.kind).accept(due.payload);
            due.tries++; due.state = "done";
        } catch (RuntimeException e) {   // the job failed: try again later, or give up after MAX_TRIES
            due.tries++;
            due.state = due.tries >= MAX_TRIES ? "dead" : "waiting";
            due.runAt = clock.getAsLong() + (1L << due.tries) * 1000;
            String msg = e.getClass().getSimpleName() + ": " + e.getMessage();
            due.error = msg.length() > 200 ? msg.substring(0, 200) : msg;
        }
        save();
        return due;
    }

    /** The earliest time a waiting job is due, or -1 when none waits. */
    public synchronized long nextDue() {
        long t = -1;
        for (Job j : jobs) if (j.state.equals("waiting") && (t < 0 || j.runAt < t)) t = j.runAt;
        return t;
    }

    public synchronized Map<String, Integer> counts() {
        Map<String, Integer> c = new TreeMap<>();
        for (Job j : jobs) c.merge(j.state, 1, Integer::sum);
        return c;
    }

    public synchronized Job get(long id) { return id >= 1 && id <= jobs.size() ? jobs.get((int) id - 1) : null; }

    public synchronized int size() { return jobs.size(); }

    private void save() throws IOException {
        if (file == null) return;
        StringBuilder b = new StringBuilder();
        for (Job j : jobs) b.append(Json.str(j.row())).append('\n');
        Files.createDirectories(file.toAbsolutePath().getParent());
        Files.writeString(file, b.toString(), StandardCharsets.UTF_8);
    }

    /** The export job: every saved answer to a CSV file (the slow part of F1 Export, done by the worker). Returns the rows. */
    @SuppressWarnings("unchecked")
    public static int exportCsv(Store store, String path) {
        try {
            List<Map<String, Object>> rows = store.recent(Integer.MAX_VALUE);
            StringBuilder b = new StringBuilder("id,label,input\n");
            for (int i = rows.size() - 1; i >= 0; i--) {
                Map<String, Object> r = rows.get(i);
                b.append(r.get("id")).append(',').append(FExport.cell(((Map<String, Object>) r.get("output")).get("label"))).append(',').append(FExport.cell(Json.str(r.get("input")))).append('\n');
            }
            Path p = Path.of(path);
            Files.createDirectories(p.toAbsolutePath().getParent());
            Files.writeString(p, b.toString(), StandardCharsets.UTF_8);
            return rows.size();
        } catch (IOException e) {
            throw new RuntimeException("export failed: " + e.getMessage());
        }
    }

    /** Demos for the day scripts: SET queue DIR | SET retries | SET idem. */
    public static void main(String[] a) throws Exception {
        if (a[1].equals("queue")) {
            int set = Integer.parseInt(a[0]); String dir = a[2];
            Files.deleteIfExists(Path.of(dir, "answers.jsonl")); Files.deleteIfExists(Path.of(dir, "jobs.jsonl"));
            Store st = new Store(dir + "/answers.jsonl");
            for (int k = 0, saved = 0; saved < 25 && k < 900; k++) {
                Map<String, Object> clean = new LinkedHashMap<>();
                if (Check.validate(Core.sample(set, k), Core.FIELDS, clean).isEmpty()) { st.add(clean, Core.predict(clean)); saved++; }
            }
            Jobs q = new Jobs(Path.of(dir, "jobs.jsonl"), System::currentTimeMillis);
            List<Long> ids = new ArrayList<>();
            for (int n = 1; n <= 3; n++) ids.add(q.add("export", Map.of("path", dir + "/exports/export-" + n + ".csv"), null));
            System.out.println("queued: jobs " + ids + " (the page would answer 202 with the job id at once)");
            int[] rows = {0};
            for (Job j; (j = q.runOnce(Map.of("export", p -> rows[0] = exportCsv(st, (String) p.get("path"))))) != null; ) System.out.println("  worker ran job " + j.id + " -> " + j.state);
            System.out.println("done=" + q.counts().getOrDefault("done", 0)); System.out.println("rows=" + rows[0]); System.out.println("jobs_file=" + dir + "/jobs.jsonl");
        } else if (a[1].equals("retries")) {
            long[] t = {0}; int[] flaky = {0};
            Jobs q = new Jobs(null, () -> t[0]);
            long fa = q.add("flaky", Map.of(), null), fb = q.add("broken", Map.of(), null);
            java.util.TreeSet<Long> waits = new java.util.TreeSet<>();
            Map<String, Consumer<Map<String, Object>>> h = Map.of("flaky", p -> { if (++flaky[0] < 3) throw new IllegalStateException("partner did not answer"); },
                                                                     "broken", p -> { throw new IllegalArgumentException("bad file name"); });
            for (int i = 0; i < 20; i++) {
                Job j = q.runOnce(h);
                if (j == null) {
                    long due = q.nextDue();
                    if (due < 0) break;
                    waits.add((due - t[0]) / 1000); t[0] = due; continue;
                }
                System.out.println("  at " + t[0] / 1000 + " s: job " + j.id + " -> " + j.state);
            }
            Job x = q.get(fa), y = q.get(fb);
            System.out.println("flaky=" + x.state); System.out.println("flaky_tries=" + x.tries); System.out.println("broken=" + y.state);
            System.out.println("broken_tries=" + y.tries); System.out.println("waits=" + String.join(", ", waits.stream().map(String::valueOf).toList())); System.out.println("error=" + y.error);
        } else {
            Jobs q = new Jobs(null, System::currentTimeMillis);
            String[] clicks = {"asha-2026-12-17", "asha-2026-12-17", "ravi-2026-12-17", "asha-2026-12-17", "ravi-2026-12-17"};
            for (String c : clicks) System.out.println("  click " + c + " -> job " + q.add("export", Map.of("who", c.split("-")[0]), c));
            System.out.println("clicks=" + clicks.length); System.out.println("keys=2"); System.out.println("jobs=" + q.size());
        }
    }
}
