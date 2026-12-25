import java.util.Objects;

/** The textkit tests. Run: javac -d build src/TextKit.java test/TextKitTest.java && java -cp build TextKitTest */
public class TextKitTest {
    static int passed = 0;
    static int total = 0;

    interface Body {
        void run();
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

    static void yes(boolean ok) {
        if (!ok) {
            throw new AssertionError("not true");
        }
    }

    public static void main(String[] args) {
        test("slugify simple", () -> eq(TextKit.slugify("Hello World"), "hello-world"));
        test("slugify strip", () -> eq(TextKit.slugify("  Hi! "), "hi"));
        test("wordCount simple", () -> eq(TextKit.wordCount("one two three"), 3));
        test("wordCount one", () -> eq(TextKit.wordCount("hello"), 1));
        test("truncate short", () -> eq(TextKit.truncate("short", 10), "short"));
        test("truncate cut marked", () -> yes(TextKit.truncate("a long sentence", 6).endsWith("...")));
        test("titleCase", () -> eq(TextKit.titleCase("good first issue"), "Good First Issue"));
        test("titleCase one", () -> eq(TextKit.titleCase("x"), "X"));
            test("wordCount double space", () -> eq(TextKit.wordCount("one  two"), 2));   // #12
    // new tests go above this line
        System.out.println("tests: " + passed + " of " + total + " pass");
    }
}
