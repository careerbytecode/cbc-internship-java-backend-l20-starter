import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/** Weekly bookings report for your client (Level 18 Consultant). The needs are in client/brief.md and the acceptance
 *  criteria AC1 to AC6 in project/REQUIREMENTS.md. Run: java Bookings SET load|report FILE [OUT]. */
public class Bookings {
    public record Row(LocalDate date, String service, int amount, boolean paid) { }

    public record Week(String week, int bookings, int money, String top) { }

    public record Loaded(List<Row> good, List<Integer> bad) { }

    /** Reads the client's CSV. AC5: broken rows are skipped (their line numbers kept), not fatal. */
    public static Loaded load(String path) throws IOException {
        List<String> lines = Files.readAllLines(Paths.get(path), StandardCharsets.UTF_8);
        List<Row> good = new ArrayList<>();
        List<Integer> bad = new ArrayList<>();
        if (lines.isEmpty()) {
            return new Loaded(good, bad);
        }
        List<String> head = List.of(lines.get(0).split(",", -1));
        int cd = head.indexOf("date"), cs = head.indexOf("service"), ca = head.indexOf("amount"), cp = head.indexOf("paid");
        for (int i = 1; i < lines.size(); i++) {
            if (lines.get(i).isEmpty()) {
                continue;
            }
            String[] f = lines.get(i).split(",", -1);
            try {
                LocalDate d = LocalDate.parse(f[cd].strip());
                int amt = Integer.parseInt(f[ca].strip());
                if (amt < 0) {
                    throw new NumberFormatException("negative amount");
                }
                good.add(new Row(d, f[cs].strip().toLowerCase(Locale.ROOT), amt, f[cp].strip().equalsIgnoreCase("yes")));
            } catch (RuntimeException e) {
                bad.add(i + 1);
            }
        }
        return new Loaded(good, bad);
    }

    /** AC2: the client's week starts on Monday. */
    public static LocalDate weekStart(LocalDate d) {
        return d.minusDays(d.getDayOfWeek().getValue() - 1);
    }

    /** AC1 one row per week, AC3 money = paid bookings only, AC4 the most booked service (ties: A to Z). */
    public static List<Week> weekly(List<Row> rows) {
        Map<LocalDate, int[]> totals = new TreeMap<>();
        Map<LocalDate, Map<String, Integer>> count = new TreeMap<>();
        for (Row r : rows) {
            LocalDate k = weekStart(r.date());
            int[] t = totals.computeIfAbsent(k, x -> new int[2]);
            t[0]++;
            if (r.paid()) {
                t[1] += r.amount();
            }
            count.computeIfAbsent(k, x -> new TreeMap<>()).merge(r.service(), 1, Integer::sum);
        }
        List<Week> out = new ArrayList<>();
        for (Map.Entry<LocalDate, int[]> e : totals.entrySet()) {
            String top = null;
            int best = -1;
            for (Map.Entry<String, Integer> c : count.get(e.getKey()).entrySet()) {
                if (c.getValue() > best) {
                    best = c.getValue();
                    top = c.getKey();
                }
            }
            out.add(new Week(e.getKey().toString(), e.getValue()[0], e.getValue()[1], top));
        }
        return out;
    }

    /** AC6: whole rupees with a rupee sign, never paise. */
    public static String rupees(long n) {
        return "Rs " + String.format(Locale.US, "%,d", n);
    }

    public static String table(List<Week> rep, List<Integer> bad) {
        StringBuilder b = new StringBuilder("| Week from (Monday) | Bookings | Money (paid) | Most booked |\n|---|---|---|---|\n");
        for (Week w : rep) {
            b.append("| ").append(w.week()).append(" | ").append(w.bookings()).append(" | ").append(rupees(w.money())).append(" | ").append(w.top()).append(" |\n");
        }
        b.append("\n").append(bad.size()).append(" skipped");
        if (!bad.isEmpty()) {
            List<String> s = new ArrayList<>();
            for (int n : bad) {
                s.add(String.valueOf(n));
            }
            b.append(" (lines ").append(String.join(", ", s)).append(")");
        }
        return b.toString();
    }

    public static void main(String[] a) throws IOException {
        Loaded l = load(a[2]);
        if (a[1].equals("load")) {
            for (int i = 0; i < Math.min(3, l.good().size()); i++) {
                System.out.println("  " + l.good().get(i));
            }
            System.out.println("good=" + l.good().size());
            System.out.println("bad=" + l.bad().toString().replaceAll("[\\[\\] ]", ""));
            return;
        }
        List<Week> rep = weekly(l.good());
        String t = table(rep, l.bad());
        Files.writeString(Paths.get(a[3]), "# Weekly bookings report\n\n" + t + "\n", StandardCharsets.UTF_8);
        for (String line : t.split("\n")) {
            System.out.println("  " + line);
        }
        int bookings = 0;
        long money = 0;
        for (Week w : rep) {
            bookings += w.bookings();
            money += w.money();
        }
        System.out.println("weeks=" + rep.size());
        System.out.println("bookings=" + bookings);
        System.out.println("money=" + money);
    }
}
