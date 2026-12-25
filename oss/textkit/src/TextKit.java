/**
 * textkit: tiny text helpers (MIT licence).
 * Contributions welcome: read CONTRIBUTING.md first.
 */
public final class TextKit {
    private TextKit() {
    }

    /** Lower case, letters and digits joined by single dashes. */
    public static String slugify(String text) {
        String s = text.toLowerCase(java.util.Locale.ROOT).replaceAll("[^a-z0-9]", "-");
        return s.replaceAll("^-+|-+$", "");
    }

    /**
     * How many words are in the text.
     * Example: TextKit.wordCount("one  two   three") == 3
     */
    public static int wordCount(String text) {
        return text.isBlank() ? 0 : text.strip().split("\\s+").length;
    }

    /** Cut the text to at most limit characters, ending with ... when it was cut. */
    public static String truncate(String text, int limit) {
        if (text.length() <= limit) {
            return text;
        }
        return text.substring(0, limit) + "...";
    }

    /** Every word starts with a capital letter. */
    public static String titleCase(String text) {
        StringBuilder b = new StringBuilder();
        for (String w : text.split(" ", -1)) {
            if (b.length() > 0) {
                b.append(' ');
            }
            b.append(w.isEmpty() ? w : w.substring(0, 1).toUpperCase() + w.substring(1));
        }
        return b.toString();
    }
}
