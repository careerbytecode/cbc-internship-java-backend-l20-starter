"""Level 14 Mentor: tools to help a Level 1 student (your mentee) without doing the work for them.
setup_mentee() copies a real beginner Java program with 6 typical mistakes into mentee/; find() spots them; hints() gives 3
levels (a question, a pointer, the fix); explain() turns an error message into plain words; session(n) applies the fixes the
mentee makes in sessions 1 to n. Plain Python that runs the Java code. CareerByteCode Team."""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAVA = True
NAMES = ["Asha", "Ravi", "Meena", "Arjun", "Divya", "Karthik", "Priya", "Sanjay", "Lakshmi", "Vikram",
         "Nisha", "Rahul", "Kavya", "Imran", "Pooja", "Suresh", "Anita", "Farhan", "Deepa", "Manoj"]
ITEMS = ["pen", "book", "bag", "lamp", "cup", "mat", "fan", "clock", "shoe", "cap"]
SRC = "mentee/Shop.java" if JAVA else "mentee/shop.dart"
TESTF = "mentee/ShopTest.java" if JAVA else "mentee/shop_test.dart"

if JAVA:
    SHOP = '''// Shop.java by %(name)s (Level 1). A cart total with a discount code. Run: java mentee/Shop.java
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Shop {
    static List<String> cart = new ArrayList<>();

    static List<String> addItem(String item) {
        cart.add(item);
        return cart;
    }

    static Map<String, Double> loadPrices(String path) throws IOException {
        BufferedReader r = new BufferedReader(new FileReader(path));
        Map<String, Double> prices = new HashMap<>();
        r.readLine();
        for (String line; (line = r.readLine()) != null; ) {
            String[] p = line.trim().split(",");
            prices.put(p[0], Double.parseDouble(p[1]));
        }
        return prices;
    }

    static double total(List<String> items, Map<String, Double> prices) {
        double t = 0;
        for (int i = 0; i < items.size() - 1; i++) {
            t += prices.get(items.get(i));
        }
        return t;
    }

    static int qty(String text) {
        try {
            return Integer.parseInt(text);
        } catch (Exception e) {
            return 0;
        }
    }

    static double pay(double t, String code) {
        if (code == "SAVE10") {
            t = t * 0.9;
        }
        return t;
    }

    public static void main(String[] a) throws IOException {
        Map<String, Double> p = loadPrices("mentee/prices.csv");
        List<String> c = new ArrayList<>(addItem("%(a)s"));
        c.addAll(addItem("%(b)s"));
        System.out.println(pay(total(c, p), a.length > 0 ? a[0] : "SAVE10"));
    }
}
'''
    # (code, pattern in the beginner code, fixed text, the mistake, hint 1 = a question, hint 2 = a pointer, hint 3 = the fix)
    MISTAKES = [
        ("M1", "        BufferedReader r = new BufferedReader(new FileReader(path));\n        Map<String, Double> prices = new HashMap<>();\n        r.readLine();\n"
               "        for (String line; (line = r.readLine()) != null; ) {\n            String[] p = line.trim().split(\",\");\n            prices.put(p[0], Double.parseDouble(p[1]));\n        }\n",
         "        Map<String, Double> prices = new HashMap<>();\n        try (BufferedReader r = new BufferedReader(new FileReader(path))) {\n            r.readLine();\n"
         "            for (String line; (line = r.readLine()) != null; ) {\n                String[] p = line.trim().split(\",\");\n                prices.put(p[0], Double.parseDouble(p[1]));\n            }\n        }\n",
         "the file is opened and never closed", "What happens to an open file when your method ends?", "Look at new BufferedReader: who closes it?",
         "use try (BufferedReader r = ...) { ... } so Java closes it"),
        ("M2", "        if (code == \"SAVE10\") {\n", "        if (\"SAVE10\".equals(code)) {\n",
         "strings compared with == (same object, not same text)", "When a person types SAVE10, is it the same object as the SAVE10 in your code?", "== on two Strings asks: are they the same object?",
         "compare the text: \"SAVE10\".equals(code)"),
        ("M3", "    static List<String> cart = new ArrayList<>();\n\n    static List<String> addItem(String item) {\n        cart.add(item);\n",
         "    static List<String> addItem(String item) {\n        List<String> cart = new ArrayList<>();\n        cart.add(item);\n",
         "one static list is shared by every call", "Call addItem twice: what is in the second cart?", "a static field is made once and kept for the whole program",
         "make a new list inside addItem"),
        ("M4", "        for (int i = 0; i < items.size() - 1; i++) {\n", "        for (int i = 0; i < items.size(); i++) {\n",
         "the loop skips the last item", "How many times does the loop run for a cart of 3?", "print i in the loop and compare with items.size()",
         "i < items.size() visits every item"),
        ("M5", "        } catch (Exception e) {\n            return 0;\n", "        } catch (NumberFormatException e) {\n            throw new IllegalArgumentException(\"not a number: \" + text);\n",
         "catching every Exception hides bad input as 0", "When someone types two instead of 2, should they get a silent 0 or an error they can see?", "catch (Exception e) catches every error, even your own bugs",
         "catch NumberFormatException only and throw a clear message"),
        ("M6", "        return t;\n    }\n\n    public static void main", "        return Math.round(t * 100) / 100.0;\n    }\n\n    public static void main",
         "money is not rounded (99.00000000001)", "How many decimals should a price have?", "print pay(110, \"SAVE10\")",
         "return Math.round(t * 100) / 100.0"),
    ]
    TESTS = '''import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

/** 6 tests for Shop.java, one per mistake. Run: javac -d mentee/build mentee/*.java and java -cp mentee/build ShopTest */
public class ShopTest {
    static void check(boolean ok, String what) { if (!ok) throw new AssertionError(what); }

    static void test_m1_file_closed() throws Exception { check(Files.readString(Path.of("mentee/Shop.java")).contains("try (BufferedReader"), "the reader is closed"); }
    static void test_m2_typed_code_works() { check(Shop.pay(100, new StringBuilder("SAVE10").toString()) == 90.0, "a typed SAVE10 gives the discount"); }
    static void test_m3_new_cart_each_time() { Shop.addItem("x"); check(Shop.addItem("y").equals(List.of("y")), "a new cart each time"); }
    static void test_m4_every_item_counted() { check(Shop.total(List.of("a", "b", "c"), Map.of("a", 1.0, "b", 2.0, "c", %(c)s)) == %(t)s, "every item counted"); }
    static void test_m5_bad_quantity_is_an_error() {
        try { Shop.qty("two"); } catch (IllegalArgumentException e) { return; }
        throw new AssertionError("qty(\\"two\\") should be an error");
    }
    static void test_m6_money_rounded() { check(Shop.pay(%(p)s, "SAVE10") == %(r)s, "money rounded to 2 decimals"); }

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
'''
    DETECT = {"M1": "!try (BufferedReader", "M2": 'code == "SAVE10"', "M3": "static List<String> cart", "M4": "items.size() - 1", "M5": "catch (Exception e)", "M6": "!Math.round(t * 100)"}   # ! = missing
    ERRORS = [("NullPointerException", 'String s = null; System.out.println(s.length());', "a value is null: something was never set; print it before you use it"),
              ("ArrayIndexOutOfBoundsException", 'int[] x = {1, 2}; System.out.println(x[5]);', "the array is shorter than the place you asked for: print x.length"),
              ("NumberFormatException", 'System.out.println(Integer.parseInt("two"));', "the text is not a number: check what was typed before you parse it"),
              ("ArithmeticException", 'int z = 0; System.out.println(1 / z);', "you divided by zero: check the number before you divide"),
              ("ClassCastException", 'Object o = "1"; Integer n = (Integer) o; System.out.println(n);', "the value is another type than you said: print o.getClass()"),
              ("NoSuchFileException", 'System.out.println(java.nio.file.Files.readString(java.nio.file.Path.of("nope.csv")));', "the file is not where Java looks: print System.getProperty(\"user.dir\") and check the path"),
              ("cannot find symbol", 'System.out.println(totl);', "a name is used before it exists: check the spelling or declare it first"),
              ("';' expected", 'int x = 1\nSystem.out.println(x);', "a line is missing its ; at the end: look at the line the error names")]
    FIRST = "the first line that says error or Exception"
else:
    SHOP = '''// shop.dart by %(name)s (Level 1). A cart total with a discount code. Run: dart run mentee/shop.dart
import 'dart:io';

final cart = <String>[];

List<String> addItem(String item) {
  cart.add(item);
  return cart;
}

Map loadPrices(String path) {
  final prices = {};
  for (final line in File(path).readAsLinesSync().skip(1)) {
    final p = line.trim().split(',');
    prices[p[0]] = p[1];
  }
  return prices;
}

double total(List<String> items, Map prices) {
  double t = 0;
  for (var i = 0; i < items.length - 1; i++) {
    t += prices[items[i]];
  }
  return t;
}

int qty(String text) {
  try {
    return int.parse(text);
  } catch (e) {
    return 0;
  }
}

double pay(double t, String? code) {
  if (code!.toUpperCase() == 'SAVE10') {
    t = t * 0.9;
  }
  return t;
}

void main(List<String> a) {
  final p = loadPrices('mentee/prices.csv');
  print(pay(total([...addItem('%(a)s'), ...addItem('%(b)s')], p), a.isNotEmpty ? a[0] : 'SAVE10'));
}
'''
    MISTAKES = [
        ("M1", "  final prices = {};\n  for (final line in File(path).readAsLinesSync().skip(1)) {\n    final p = line.trim().split(',');\n    prices[p[0]] = p[1];\n",
         "  final prices = <String, double>{};\n  for (final line in File(path).readAsLinesSync().skip(1)) {\n    final p = line.trim().split(',');\n    prices[p[0]] = double.parse(p[1]);\n",
         "prices stay text, so adding them fails", "After you split the line, is the price text or a number?", "print(p[1].runtimeType) inside loadPrices",
         "turn it into a number: double.parse(p[1]), in a typed map"),
        ("M2", "  if (code!.toUpperCase() == 'SAVE10') {\n", "  if (code?.toUpperCase() == 'SAVE10') {\n",
         "the ! crashes when there is no code", "What should happen when a person pays without a discount code?", "code! says: this is never null. Is that true?",
         "use code?.toUpperCase(): no code = no discount"),
        ("M3", "final cart = <String>[];\n\nList<String> addItem(String item) {\n  cart.add(item);\n", "List<String> addItem(String item) {\n  final cart = <String>[];\n  cart.add(item);\n",
         "one top-level list is shared by every call", "Call addItem twice: what is in the second cart?", "a top-level list is made once and kept for the whole program",
         "make a new list inside addItem"),
        ("M4", "  for (var i = 0; i < items.length - 1; i++) {\n", "  for (var i = 0; i < items.length; i++) {\n",
         "the loop skips the last item", "How many times does the loop run for a cart of 3?", "print(i) in the loop and compare with items.length",
         "i < items.length visits every item"),
        ("M5", "  } catch (e) {\n    return 0;\n", "  } on FormatException {\n    throw ArgumentError('not a number: $text');\n",
         "catching every error hides bad input as 0", "When someone types two instead of 2, should they get a silent 0 or an error they can see?", "catch (e) catches every error, even your own bugs",
         "catch FormatException only and throw a clear message"),
        ("M6", "  return t;\n}\n\nvoid main", "  return double.parse(t.toStringAsFixed(2));\n}\n\nvoid main",
         "money is not rounded (99.00000000001)", "How many decimals should a price have?", "print(pay(110, 'SAVE10'))",
         "return double.parse(t.toStringAsFixed(2))"),
    ]
    TESTS = '''// 6 tests for shop.dart, one per mistake. Run: dart run mentee/shop_test.dart
import 'shop.dart';

void check(bool ok, String what) {
  if (!ok) throw StateError(what);
}

void testM1PricesAreNumbers() => check(loadPrices('mentee/prices.csv').values.every((v) => v is double), 'prices are numbers');
void testM2NoCodeNoCrash() => check(pay(100, null) == 100, 'no code = no discount, no crash');
void testM3NewCartEachTime() {
  addItem('x');
  final c = addItem('y');
  check(c.length == 1 && c[0] == 'y', 'a new cart each time');
}
void testM4EveryItemCounted() => check(total(['a', 'b', 'c'], {'a': 1.0, 'b': 2.0, 'c': %(c)s}) == %(t)s, 'every item counted');
void testM5BadQuantityIsAnError() {
  try {
    qty('two');
  } on ArgumentError {
    return;
  }
  throw StateError("qty('two') should be an error");
}
void testM6MoneyRounded() => check(pay(%(p)s, 'SAVE10') == %(r)s, 'money rounded to 2 decimals');

void main() {
  final tests = <String, void Function()>{
    'test_m1_prices_are_numbers': testM1PricesAreNumbers,
    'test_m2_no_code_no_crash': testM2NoCodeNoCrash,
    'test_m3_new_cart_each_time': testM3NewCartEachTime,
    'test_m4_every_item_counted': testM4EveryItemCounted,
    'test_m5_bad_quantity_is_an_error': testM5BadQuantityIsAnError,
    'test_m6_money_rounded': testM6MoneyRounded,
  };
  var passed = 0;
  for (final e in tests.entries) {
    try {
      e.value();
      passed++;
      print('PASS ${e.key}');
    } on Object catch (x) {
      print('FAIL ${e.key}: $x');
    }
  }
  print('passed=$passed');
  print('total=${tests.length}');
}
'''
    DETECT = {"M1": "!double.parse(p[1])", "M2": "code!.", "M3": "final cart = <String>[];\n\nList", "M4": "items.length - 1", "M5": "catch (e)", "M6": "!toStringAsFixed(2)"}   # ! = missing
    ERRORS = [("Null check operator used on a null value", "String? s; print(s!.length);", "a value is null but the ! said it never is: check it with ?. or an if first"),
              ("RangeError", "final x = [1, 2]; print(x[5]);", "the list is shorter than the place you asked for: print(x.length)"),
              ("FormatException", "print(int.parse('two'));", "the text is not a number: check what was typed, or use int.tryParse"),
              ("IntegerDivisionByZeroException", "print(1 ~/ 0);", "you divided by zero: check the number before you divide"),
              ("is not a subtype of", "Object o = '1'; int n = o as int; print(n);", "the value is another type than you said: print(o.runtimeType)"),
              ("PathNotFoundException", "print(File('nope.csv').readAsStringSync());", "the file is not where Dart looks: print(Directory.current.path) and check the path"),
              ("Undefined name", "print(totl);", "a name is used before it exists: check the spelling or declare it first"),
              ("Expected ';'", "var x = 1\nprint(x);", "a line is missing its ; at the end: look at the line the error names")]
    FIRST = "the line that says Error or Unhandled exception, and the line under it"
SESSIONS = {1: ["M1", "M2"], 2: ["M3", "M4"], 3: ["M5", "M6"]}


def mentee_for(set_no):
    name = NAMES[(set_no - 1) % len(NAMES)]
    a, b = ITEMS[set_no % 10], ITEMS[(set_no * 3 + 1) % 10]
    if a == b:
        b = ITEMS[(set_no + 5) % 10]
    prices = {it: 10 + ((set_no * 7 + k * 13) % 90) for k, it in enumerate(ITEMS)}
    c = 3 + set_no % 7
    p = next(v for v in (100 + set_no * 11 + k / 10 for k in range(1, 10)) if v * 0.9 != round(v * 0.9, 2))   # a price that shows the rounding bug
    return dict(name=name, a=a, b=b, prices=prices, c=float(c), t=float(3 + c), p=p, r=round(p * 0.9, 2))


def setup_mentee(set_no, force=False):
    """Copy the mentee's beginner code into mentee/ (the original, with all 6 mistakes)."""
    m = mentee_for(set_no); d = os.path.join(ROOT, "mentee")
    os.makedirs(d, exist_ok=True)
    if force or not os.path.exists(os.path.join(ROOT, SRC)):
        open(os.path.join(ROOT, SRC), "w", encoding="utf-8").write(SHOP % m)
    open(os.path.join(ROOT, TESTF), "w", encoding="utf-8").write(TESTS % m)
    open(os.path.join(d, "prices.csv"), "w", encoding="utf-8").write("item,price\n" + "".join(f"{k},{v}\n" for k, v in m["prices"].items()))
    return m


def find(src):
    """[(code, line number, the mistake)] for every beginner mistake still in the code."""
    out = []
    for code, bad, _good, what, *_ in MISTAKES:
        mark = DETECT[code]
        if (mark[1:] not in src) if mark.startswith("!") else (mark in src):
            at = src.find(bad)
            at = at + len(bad) - len(bad.lstrip()) if at >= 0 else src.find(bad.strip().splitlines()[0].strip())
            out.append((code, src[:at].count("\n") + 1 if at >= 0 else 0, what))
    return out


def hints(code):
    for c, _b, _g, what, h1, h2, h3 in MISTAKES:
        if c == code:
            return [h1, h2, h3]
    raise KeyError(code)


def session(set_no, n):
    """The code after the mentee's own fixes in sessions 1..n (0 = the original). Returns the codes fixed."""
    m = setup_mentee(set_no); src = SHOP % m; fixed = []
    for k in range(1, n + 1):
        for code in SESSIONS[k]:
            _c, bad, good, *_ = next(x for x in MISTAKES if x[0] == code)
            assert bad in src, code
            src = src.replace(bad, good, 1); fixed.append(code)
    open(os.path.join(ROOT, SRC), "w", encoding="utf-8").write(src)
    return fixed


def _env():
    env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None); env.pop("_JAVA_OPTIONS", None)
    return env


def run(args, cwd=None, timeout=180):
    """Run a command; returns its stdout + stderr text."""
    r = subprocess.run(args, cwd=cwd or ROOT, capture_output=True, text=True, timeout=timeout, env=_env())
    return r.stdout + r.stderr


def run_mentee(code=None):
    """Run the mentee's program (with a discount code typed by a person, or none). Returns its last output line."""
    extra = [code] if code else []
    if JAVA:
        o = run(["java", SRC] + extra)
    else:
        o = run([shutil.which("dart") or "dart", "--disable-analytics", "run", SRC] + extra)
    lines = [l for l in o.strip().splitlines() if l.strip()]
    return lines


def run_tests():
    """(passed, total) of the mentee's 6 tests."""
    if JAVA:
        out = os.path.join(ROOT, "mentee", "build"); shutil.rmtree(out, ignore_errors=True)
        c = run(["javac", "--release", "17", "-encoding", "UTF-8", "-d", out, SRC, TESTF])
        if "error" in c:
            return 0, 6
        o = run(["java", "-cp", out, "ShopTest"])
    else:
        o = run([shutil.which("dart") or "dart", "--disable-analytics", "run", TESTF])
    kv = dict(l.split("=", 1) for l in o.splitlines() if "=" in l and l.split("=", 1)[0] in ("passed", "total"))
    return int(kv.get("passed", 0)), int(kv.get("total", 6))


def run_snippet(snippet):
    """Run a few lines of Java in a fresh folder, the way a beginner would. Returns the error text it prints."""
    work = tempfile.mkdtemp()
    try:
        if JAVA:
            open(os.path.join(work, "E.java"), "w", encoding="utf-8").write("public class E {\n    public static void main(String[] a) throws Exception {\n" + snippet + "\n    }\n}\n")
            return run(["java", "E.java"], cwd=work)
        open(os.path.join(work, "e.dart"), "w", encoding="utf-8").write("import 'dart:io';\n\nvoid main() {\n" + snippet + "\n}\n")
        return run([shutil.which("dart") or "dart", "--disable-analytics", "run", "e.dart"], cwd=work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def explain(text):
    """Plain words for an error message: the error's name and what it means."""
    for name, _snip, words in ERRORS:
        if name in text:
            return name, words
    return None, f"read {FIRST} first: it names the error and the line"


def first_problem(lines):
    """('stops with', the error) when the program crashed, else ('prints', its last line)."""
    for i, l in enumerate(lines):
        if "Unhandled exception" in l and i + 1 < len(lines):
            return "stops with", lines[i + 1].strip()[:90]
        if l.startswith("Exception in thread"):
            return "stops with", l.split(" ", 4)[-1][:90]
    return "prints", (lines[-1] if lines else "nothing")
