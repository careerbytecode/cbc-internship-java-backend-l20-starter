"""Level 18 Consultant: one practice client, one real brief, one paid job (CareerByteCode internships).
Your client (from your set) runs a small business and sends you their bookings as a CSV file. They want a weekly report.
You ask the right questions, write requirements with acceptance criteria, estimate, send a proposal, build it, handle
a change request, demo it, hand it over and send the invoice. You build the report in Java (app/Bookings.java); these
Python helpers run it for you."""
import csv, io, os, random, sys
JAVA = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import shop20_data as V   # noqa: E402

BIZ = ["Green Leaf Cafe", "Sunrise Tuition", "Metro Bike Repair", "Lotus Yoga Studio", "Bright Smile Dental", "City Pet Care", "Spice Route Catering",
       "QuickFix Mobiles", "Little Stars Daycare", "Urban Cuts Salon", "FreshMart Grocers", "Peak Fitness Gym", "Pixel Print Shop", "Harbor Laundry",
       "Royal Tailors", "Swift Couriers", "Blue Bay Homestay", "Kidz Art Class", "Cloud Nine Bakery", "Evergreen Plants"]
CITY = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur"]
ITEMS = ["standard", "premium", "express", "family", "student"]
RATE = 500          # your rate in rupees an hour (practice)
GST = 18            # percent, on top of the fee
NEEDS = [("N1", "A weekly report of bookings from the CSV file", True), ("N2", "Money per week (only paid bookings)", True),
         ("N3", "The most booked service each week", True), ("N4", "Skip broken rows, but show how many were skipped", True),
         ("N5", "Make it 'easy to read'", False), ("N6", "Weeks start 'at the start of the week'", False)]
QA = [("N5", "What does 'easy to read' mean for you: a table, a chart or a sentence?", "A table, one row per week, money with a rupee sign and no paise."),
      ("N6", "Which day does your week start: Sunday or Monday?", "Monday. We plan the week every Monday morning."),
      ("N1", "Which file and which columns do you send?", "bookings.csv with date, service, amount, paid (yes or no)."),
      ("N2", "Do refunds or unpaid bookings count as money?", "No. Only paid = yes counts."),
      ("N4", "What should happen to a row with a missing date or a word as the amount?", "Skip it, but tell me how many and which lines.")]
AC = [("AC1", "N1", "Given bookings.csv, when I run the report, then I get one row per week"),
      ("AC2", "N6", "Given a booking on a Sunday, then it counts in the week that started on the Monday before"),
      ("AC3", "N2", "Given an unpaid booking, then its amount is not in the money"),
      ("AC4", "N3", "Given a week, then the report names its most booked service (ties: A to Z)"),
      ("AC5", "N4", "Given 4 broken rows, then they are skipped and the report says 4 skipped with their line numbers"),
      ("AC6", "N5", "Given money, then it shows as whole rupees with a rupee sign (Rs 1,250)")]
OUT_OF_SCOPE = ["A mobile app", "Sending the report by email (a later change)"]
TASKS = [("Read the CSV, skip broken rows", 3, 4, 6), ("Weeks from Monday", 2, 3, 4), ("Money per week (paid only)", 2, 2, 3),
         ("Most booked service", 1, 2, 3), ("Report table, whole rupees", 2, 3, 4), ("Acceptance tests (6)", 3, 4, 6), ("Demo + handover notes", 2, 3, 4)]


def client(s):
    return {"biz": BIZ[(s - 1) % 20], "city": CITY[(s * 3) % 10], "contact": ["Mrs Rao", "Mr Iyer", "Ms Khan", "Mr Das", "Ms Pillai"][s % 5]}


def bookings_csv(s):
    """4 weeks of bookings (Mondays 6, 13, 20, 27 Jan 2025 + the Sunday 2 Feb), 116 good rows and 4 broken rows."""
    rnd = random.Random(1800 + s)
    rows = []
    for k in range(116):
        day = 6 + (k * 27) // 116       # 6 Jan to 1 Feb 2025
        svc = ITEMS[rnd.randrange(5)] if k % 7 else ITEMS[s % 5]
        amt = rnd.choice([250, 400, 600, 750, 900, 1250])
        paid = "no" if k % 9 == 4 else "yes"
        rows.append([f"2025-01-{day:02d}" if day <= 31 else f"2025-02-{day - 31:02d}", svc, str(amt), paid])
    rows.insert(17, ["", "standard", "400", "yes"])                 # missing date
    rows.insert(41, ["2025-01-14", "premium", "four hundred", "yes"])   # a word as the amount
    rows.insert(66, ["2025-13-02", "express", "600", "yes"])         # no 13th month
    rows.insert(90, ["2025-01-25", "family", "", "no"])              # missing amount
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["date", "service", "amount", "paid"]); w.writerows(rows)
    return out.getvalue()


def brief_text(s):
    c = client(s)
    return (f"# Brief from {c['biz']}, {c['city']} ({c['contact']})\n\nHi! We take bookings all week and keep them in a spreadsheet. "
            "Every week I spend an hour adding them up. Can you make something that does it for me?\n\n"
            + "\n".join(f"- {n}: {t}" for n, t, _ in NEEDS) + "\n\nWe need it before the end of the month. Budget: please tell us.\n")


def ensure(s):
    """Makes client/ again in a fresh copy (Colab): the brief, the bookings file and the client's answers."""
    os.makedirs("client", exist_ok=True)
    if not os.path.exists("client/brief.md"):
        open("client/brief.md", "w", encoding="utf-8").write(brief_text(s))
    if not os.path.exists("client/bookings.csv"):
        open("client/bookings.csv", "w", encoding="utf-8").write(bookings_csv(s))


def rupees(n):
    return "Rs " + f"{int(round(n)):,}"


def estimate():
    """Three-point estimate per task: (best + 4 x likely + worst) / 6, rounded up to whole hours."""
    out = []
    for t, b, m, w in TASKS:
        e = -(-(b + 4 * m + w) // 6)
        out.append((t, b, m, w, e))
    hours = sum(e for *_, e in out)
    fee = hours * RATE
    return out, hours, fee, fee * GST // 100, fee + fee * GST // 100


CHANGE = {"ask": "Can the report also be saved as a CSV file I can open in Excel?", "tasks": [("Export the report as report.csv", 2, 3, 4), ("Test + docs for the export", 2, 3, 3)]}


def change_cost():
    hours = sum(-(-(b + 4 * m + w) // 6) for _, b, m, w in CHANGE["tasks"])
    fee = hours * RATE
    return hours, fee, fee * GST // 100, fee + fee * GST // 100


def _set():
    try:
        return int(open("my_set.txt").read().strip())
    except (OSError, ValueError):
        return 1


def load(path="client/bookings.csv"):
    """Day 6: your Java code reads the client's file. Prints the first 3 good rows. Returns (good rows, line numbers of broken rows)."""
    kv = V.kv(V.app([], "Bookings", [_set(), "load", path]))
    bad = [int(x) for x in kv.get("bad", "").split(",") if x]
    return int(kv["good"]), bad


def report(path="client/bookings.csv", out="client/REPORT.md"):
    """Day 7: your Java code writes the weekly report. Returns {weeks, bookings, money}."""
    kv = V.kv(V.app([], "Bookings", [_set(), "report", path, out]))
    return {k: int(kv[k]) for k in ("weeks", "bookings", "money")}


def export(path="client/bookings.csv", out="client/report.csv"):
    """Day 10: your Java code saves the report as CSV and reads it back. Returns {weeks, columns, same}."""
    kv = V.kv(V.app([], "BookingsExport", [_set(), path, out]))
    return {"weeks": int(kv["weeks"]), "columns": int(kv["columns"]), "same": kv["same"] == "yes"}


def acceptance():
    """Days 8 and 15: the 6 acceptance tests (tests/BookingsTest.java). Returns (passed, ran, output lines)."""
    got = V.app(["tests/BookingsTest.java"], "BookingsTest", [_set()])
    passed = sum(1 for l in got if l.startswith("PASS"))
    return passed, passed + sum(1 for l in got if l.startswith("FAIL")), got
