// Shop.java by Asha (Level 1). A cart total with a discount code. Run: java mentee/Shop.java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Shop {
    static List<String> addItem(String item) {
        List<String> cart = new ArrayList<>();
        cart.add(item);
        return cart;
    }

    static Map<String, Double> loadPrices(String path) throws IOException {
        Map<String, Double> prices = new HashMap<>();
        try (BufferedReader r = new BufferedReader(new FileReader(path))) {
            r.readLine();
            for (String line; (line = r.readLine()) != null; ) {
                String[] p = line.trim().split(",");
                prices.put(p[0], Double.parseDouble(p[1]));
            }
        }
        return prices;
    }

    static double total(List<String> items, Map<String, Double> prices) {
        double t = 0;
        for (int i = 0; i < items.size(); i++) {
            t += prices.get(items.get(i));
        }
        return t;
    }

    static int qty(String text) {
        try {
            return Integer.parseInt(text);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("not a number: " + text);
        }
    }

    static double pay(double t, String code) {
        if ("SAVE10".equals(code)) {
            t = t * 0.9;
        }
        return Math.round(t * 100) / 100.0;
    }

    public static void main(String[] a) throws IOException {
        Map<String, Double> p = loadPrices("mentee/prices.csv");
        List<String> c = new ArrayList<>(addItem("book"));
        c.addAll(addItem("cup"));
        System.out.println(pay(total(c, p), a.length > 0 ? a[0] : "SAVE10"));
    }
}
