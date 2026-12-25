import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Objects;

/** The client's 6 acceptance criteria as tests (Level 18 Consultant). Run: python day-08/acceptance.py */
public class BookingsTest {
    static int passed = 0;
    static int total = 0;

    interface Body {
        void run() throws Exception;
    }

    static void test(String name, Body b) {
        total++;
        try {
            b.run();
            passed++;
            System.out.println("PASS " + name);
        } catch (Throwable e) {
            System.out.println("FAIL " + name + ": " + e.getMessage());
        }
    }

    static void eq(Object got, Object want) {
        if (!Objects.equals(got, want)) {
            throw new AssertionError("got " + got + ", want " + want);
        }
    }

    static String csv(String... lines) throws Exception {
        Path p = Files.createTempDirectory("ac").resolve("b.csv");
        Files.writeString(p, "date,service,amount,paid\n" + String.join("\n", lines) + "\n", StandardCharsets.UTF_8);
        return p.toString();
    }

    static List<Bookings.Week> weeks(String... lines) throws Exception {
        return Bookings.weekly(Bookings.load(csv(lines)).good());
    }

    public static void main(String[] args) {
        test("AC1 one row per week", () -> eq(weeks("2025-01-06,standard,400,yes", "2025-01-08,premium,600,yes", "2025-01-14,standard,400,yes").stream().map(Bookings.Week::week).toList(),
                List.of("2025-01-06", "2025-01-13")));
        test("AC2 Sunday is the end of the week", () -> eq(weeks("2025-01-12,standard,400,yes").get(0).week(), "2025-01-06"));
        test("AC3 unpaid is not money", () -> eq(weeks("2025-01-06,standard,400,yes", "2025-01-07,standard,900,no").get(0).money(), 400));
        test("AC4 most booked, ties A to Z", () -> eq(weeks("2025-01-06,premium,400,yes", "2025-01-07,express,400,yes").get(0).top(), "express"));
        test("AC5 broken rows skipped and counted", () -> {
            Bookings.Loaded l = Bookings.load(csv("2025-01-06,standard,400,yes", ",standard,400,yes", "2025-01-07,premium,four,yes", "2025-13-01,express,1,yes", "2025-01-08,family,,no"));
            eq(l.good().size(), 1);
            eq(l.bad(), List.of(3, 4, 5, 6));
            if (!Bookings.table(Bookings.weekly(l.good()), l.bad()).contains("4 skipped (lines 3, 4, 5, 6)")) {
                throw new AssertionError("the table does not name the 4 skipped lines");
            }
        });
        test("AC6 whole rupees", () -> eq(Bookings.rupees(1250), "Rs 1,250"));
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
    }
}
