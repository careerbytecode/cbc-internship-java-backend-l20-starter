import java.nio.file.Files;
import java.util.List;
import java.util.Objects;

/** 6 tag tests (written by Asha, Level 17 team project). Run: python day-08/merge.py */
public class TagsTest {
    static int passed = 0;
    static int total = 0;

    interface Body {
        void run() throws Exception;
    }

    static void test(String name, Body b) {
        total++;
        String old = TagStore.path;
        try {
            TagStore.path = Files.createTempDirectory("tags").resolve("tags.txt").toString();
            b.run();
            passed++;
            System.out.println("PASS " + name);
        } catch (Throwable e) {
            System.out.println("FAIL " + name + ": " + e.getMessage());
        } finally {
            TagStore.path = old;
        }
    }

    static void eq(Object got, Object want) {
        if (!Objects.equals(got, want)) {
            throw new AssertionError("got " + got + ", want " + want);
        }
    }

    static void raises(Body b) throws Exception {
        try {
            b.run();
        } catch (IllegalArgumentException e) {
            return;
        }
        throw new AssertionError("no IllegalArgumentException");
    }

    public static void main(String[] args) {
        test("add and read", () -> { eq(Tags.addTag(1, "Urgent"), List.of("urgent")); eq(Tags.tagsOf(1), List.of("urgent")); });
        test("same tag in any case", () -> { Tags.addTag(1, "Python"); Tags.addTag(1, "python "); eq(Tags.tagsOf(1), List.of("python")); });
        test("find", () -> { Tags.addTag(1, "red"); Tags.addTag(2, "red"); Tags.addTag(3, "blue"); eq(Tags.find("RED"), List.of("1", "2")); });
        test("remove", () -> { Tags.addTag(1, "a"); Tags.addTag(1, "b"); eq(Tags.removeTag(1, "A"), List.of("b")); eq(Tags.removeTag(9, "x"), List.of()); });
        test("limit", () -> { for (int i = 0; i < 10; i++) { Tags.addTag(1, "t" + i); } raises(() -> Tags.addTag(1, "one-more")); });
        test("empty tag", () -> raises(() -> Tags.addTag(1, "   ")));
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
    }
}
