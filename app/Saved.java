import java.util.ArrayList;
import java.util.List;

/** Saved searches (Level 12): merged from reviewed pull requests A, B and C. A person keeps up to LIMIT searches. */
public class Saved {
    static int limitFor(int set) {
        return 3 + set % 5;
    }

    public static final int LIMIT = limitFor(MySet.SET);
    final List<String[]> rows = new ArrayList<>();   // {who, q, at}

    /** Save one search; false when the person already keeps LIMIT. */
    public boolean save(String who, String q, long at) {
        int n = 0;
        for (String[] r : rows) if (r[0].equals(who)) n++;
        if (n >= LIMIT) return false;
        rows.add(new String[]{who, q, String.valueOf(at)});
        return true;
    }

    /** This person's searches, newest first. */
    public List<String> latest(String who) {
        List<String[]> mine = new ArrayList<>();
        for (String[] r : rows) if (r[0].equals(who)) mine.add(r);
        mine.sort((a, b) -> Long.compare(Long.parseLong(b[2]), Long.parseLong(a[2])));
        List<String> out = new ArrayList<>();
        for (String[] r : mine) out.add(r[1]);
        return out;
    }

    static String esc(String s) {
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }

    public static String page(List<String> items) {
        StringBuilder html = new StringBuilder("<ul>");
        for (String q : items) html.append("<li>").append(esc(q)).append("</li>");
        return html.append("</ul>").toString();
    }

    /** Forget every saved search of this person; returns how many. */
    public int clear(String who) {
        int before = rows.size();
        rows.removeIf(r -> r[0].equals(who));
        return before - rows.size();
    }
}
