import com.sun.net.httpserver.HttpExchange;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Security layer (app/Secure.java, Level 11 Guardian): security headers on every answer, a wrong-key lockout (10 wrong API
 *  keys from one address in a minute = that address waits) and no inputs for strangers (public routes leave out what people
 *  typed unless the caller sends the right key). Web.java and V2.java call it; tools/harden.py makes those edits. */
public class Secure {
    public static final int WRONG_MAX = 10;
    static final long WINDOW_MS = Long.parseLong(System.getenv().getOrDefault("LOCKOUT_MS", "60000"));
    static final boolean TRUST_PROXY = "1".equals(System.getenv("TRUST_PROXY"));   // behind a host's proxy: the caller is in X-Forwarded-For
    private static final Map<String, ArrayDeque<Long>> WRONG = new HashMap<>();

    /** 5 headers on every answer, and API answers are never cached. */
    public static void headers(HttpExchange ex) {
        var h = ex.getResponseHeaders();
        h.set("X-Frame-Options", "DENY");
        h.set("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'");
        h.set("Referrer-Policy", "no-referrer");
        h.set("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
        h.set("Strict-Transport-Security", "max-age=31536000");
        if (ex.getRequestURI().getPath().startsWith("/api/")) h.set("Cache-Control", "no-store");
    }

    /** Who is calling: the first X-Forwarded-For address behind a trusted proxy, else the connection's address. */
    static String who(HttpExchange ex) {
        String f = TRUST_PROXY ? ex.getRequestHeaders().getFirst("X-Forwarded-For") : null;
        String a = f != null && !f.isBlank() ? f.split(",")[0].trim() : ex.getRemoteAddress().getAddress().getHostAddress();
        return ex.getLocalAddress().getPort() + "|" + a;   // one count per server and address
    }

    /** null = go on; a 429 reply = this address sent too many wrong keys in the last minute. */
    public static synchronized Web.Reply gate(HttpExchange ex, String keyHash) {
        String key = ex.getRequestHeaders().getFirst("X-API-Key");
        if (key == null || !ex.getRequestURI().getPath().startsWith("/api/")) return null;
        long now = System.currentTimeMillis();
        ArrayDeque<Long> q = WRONG.computeIfAbsent(who(ex), k -> new ArrayDeque<>());
        while (!q.isEmpty() && now - q.peekFirst() > WINDOW_MS) q.pollFirst();
        if (q.size() >= WRONG_MAX) return Web.json(429, Map.of("error", "too many wrong keys from your address: wait a minute"));
        if (!Auth.ok(key, keyHash)) q.addLast(now);
        return null;
    }

    /** Copies of the answers without what people typed (the public page shows id and label only). */
    public static List<Map<String, Object>> noInputs(List<Map<String, Object>> rows) {
        List<Map<String, Object>> out = new ArrayList<>();
        for (Map<String, Object> r : rows) { Map<String, Object> c = new LinkedHashMap<>(r); c.remove("input"); out.add(c); }
        return out;
    }

    /** A public route answers a stranger (no right key) without the inputs in its results. */
    @SuppressWarnings("unchecked")
    public static Web.Reply forStrangers(Feature f, HttpExchange ex, String keyHash, Web.Reply r) {
        if (f.needKey() || Auth.ok(ex.getRequestHeaders().getFirst("X-API-Key"), keyHash) || !r.type().startsWith("application/json") || !r.body().contains("\"input\"")) return r;
        Map<String, Object> m = new LinkedHashMap<>((Map<String, Object>) Json.parse(r.body()));
        m.remove("input");   // GET /api/answer: one answer
        if (m.get("results") instanceof List<?> l) m.put("results", noInputs((List<Map<String, Object>>) l));
        return new Web.Reply(r.status(), r.type(), Json.str(m));
    }
}
