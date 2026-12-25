import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

/** 6 tests for Shop.java, one per mistake. Run: javac -d mentee/build mentee/*.java and java -cp mentee/build ShopTest */
public class ShopTest {
    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static void test_m1_file_closed() throws Exception { check(Files.readString(Path.of("mentee/Shop.java")).contains("try (BufferedReader"), "the reader is closed"); }
    static void test_m2_typed_code_works() { check(Shop.pay(100, new StringBuilder("SAVE10").toString()) == 90.0, "a typed SAVE10 gives the discount"); }
    static void test_m3_new_cart_each_time() { Shop.addItem("x"); check(Shop.addItem("y").equals(List.of("y")), "a new cart each time"); }
    static void test_m4_every_item_counted() { check(Shop.total(List.of("a", "b", "c"), Map.of("a", 1.0, "b", 2.0, "c", 4.0)) == 7.0, "every item counted"); }
    static void test_m5_bad_quantity_is_an_error() {
        try { Shop.qty("two"); } catch (IllegalArgumentException e) { return; }
        throw new AssertionError("qty(\"two\") should be an error");
    }
    static void test_m6_money_rounded() { check(Shop.pay(111.5, "SAVE10") == 100.35, "money rounded to 2 decimals"); }

    interface Test { void run() throws Exception; }

    public static void main(String[] a) {
        Object[][] tests = {{"test_m1_file_closed", (Test) ShopTest::test_m1_file_closed}, {"test_m2_typed_code_works", (Test) ShopTest::test_m2_typed_code_works},
                            {"test_m3_new_cart_each_time", (Test) ShopTest::test_m3_new_cart_each_time}, {"test_m4_every_item_counted", (Test) ShopTest::test_m4_every_item_counted},
                            {"test_m5_bad_quantity_is_an_error", (Test) ShopTest::test_m5_bad_quantity_is_an_error}, {"test_m6_money_rounded", (Test) ShopTest::test_m6_money_rounded}};
        int passed = 0;
        for (Object[] x : tests) {
            boolean good;
            String why = "";
            try { ((Test) x[1]).run(); good = true; } catch (Throwable e) { good = false; why = ": " + e; }
            if (good) passed++;
            System.out.println((good ? "PASS " : "FAIL ") + x[0] + why);
        }
        System.out.println("passed=" + passed);
        System.out.println("total=" + tests.length);
    }
}
