import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

/** The change request (Level 18 Consultant): save the weekly report as a CSV file the client opens in Excel.
 *  Run: java BookingsExport SET FILE OUT.csv */
public class BookingsExport {
    public static void export(List<Bookings.Week> rep, String path) throws IOException {
        List<String> lines = new ArrayList<>();
        lines.add("week_from_monday,bookings,money_paid_rupees,most_booked");
        for (Bookings.Week w : rep) {
            lines.add(w.week() + "," + w.bookings() + "," + w.money() + "," + w.top());
        }
        Files.write(Paths.get(path), lines, StandardCharsets.UTF_8);
    }

    public static List<Bookings.Week> readBack(String path) throws IOException {
        List<Bookings.Week> out = new ArrayList<>();
        List<String> lines = Files.readAllLines(Paths.get(path), StandardCharsets.UTF_8);
        for (String l : lines.subList(1, lines.size())) {
            String[] f = l.split(",", -1);
            out.add(new Bookings.Week(f[0], Integer.parseInt(f[1]), Integer.parseInt(f[2]), f[3]));
        }
        return out;
    }

    public static void main(String[] a) throws IOException {
        List<Bookings.Week> rep = Bookings.weekly(Bookings.load(a[1]).good());
        export(rep, a[2]);
        List<Bookings.Week> back = readBack(a[2]);
        System.out.println("weeks=" + back.size());
        System.out.println("columns=" + Files.readAllLines(Paths.get(a[2])).get(0).split(",").length);
        System.out.println("same=" + (back.equals(rep) ? "yes" : "no"));
    }
}
