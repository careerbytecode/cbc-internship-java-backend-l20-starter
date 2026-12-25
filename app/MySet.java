import java.nio.file.Files;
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
