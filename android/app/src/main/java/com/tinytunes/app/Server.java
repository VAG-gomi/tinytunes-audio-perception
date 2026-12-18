package com.tinytunes.app;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Embedded localhost server: the Android twin of app/src/server.ts.
 * Same pipeline, same JSON contract, same final choice. The Rust
 * core binary (packaged as a native library so Android extracts it
 * executable) does every ministry; this shell only orchestrates.
 * Binds 127.0.0.1 only. The file never leaves the phone.
 */
final class Server {
    static final int PORT = 8734;

    private final Context ctx;
    private final File coreBin;
    private final File jobsDir;
    private final Map<String, Job> jobs = new ConcurrentHashMap<>();
    private volatile boolean running;

    static final class Stage {
        final String name;
        volatile String state = "running";
        volatile String detail;
        Stage(String name) { this.name = name; }
    }

    static final class Job {
        final String id;
        final String fileName;
        volatile String state = "running";
        volatile String error;
        volatile JSONObject result;
        final List<Stage> stages = new ArrayList<>();
        Job(String id, String fileName) { this.id = id; this.fileName = fileName; }
    }

    Server(Context ctx) {
        this.ctx = ctx;
        this.coreBin = new File(ctx.getApplicationInfo().nativeLibraryDir,
                "libtinytunes_core.so");
        this.jobsDir = new File(ctx.getFilesDir(), "jobs");
        //noinspection ResultOfMethodCallIgnored
        jobsDir.mkdirs();
    }

    void start() {
        if (running) return;
        running = true;
        Thread t = new Thread(this::serve, "tinytunes-server");
        t.setDaemon(true);
        t.start();
    }

    private void serve() {
        try (ServerSocket ss = new ServerSocket(PORT, 50,
                java.net.InetAddress.getByName("127.0.0.1"))) {
            while (running) {
                Socket s = ss.accept();
                Thread t = new Thread(() -> handle(s), "tinytunes-http");
                t.setDaemon(true);
                t.start();
            }
        } catch (IOException e) {
            // Port busy (previous instance): the UI still loads from
            // whoever owns the port. Nothing else honest to do here.
        }
    }

    // ---------- Rust core ----------
    private JSONObject runCore(String... args) throws Exception {
        List<String> cmd = new ArrayList<>();
        cmd.add(coreBin.getAbsolutePath());
        for (String a : args) cmd.add(a);
        Process p = new ProcessBuilder(cmd).redirectErrorStream(false).start();
        String out = readAll(p.getInputStream());
        String err = readAll(p.getErrorStream());
        int code = p.waitFor();
        if (code != 0) {
            String msg = !err.trim().isEmpty() ? err.trim()
                    : !out.trim().isEmpty() ? out.trim() : "exit " + code;
            throw new Exception(msg);
        }
        try {
            return new JSONObject(out);
        } catch (Exception e) {
            throw new Exception("bad JSON from core: "
                    + out.substring(0, Math.min(200, out.length())));
        }
    }

    private static String readAll(InputStream in) throws IOException {
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
        return bos.toString("UTF-8");
    }

    private interface StageFn { JSONObject run() throws Exception; }

    private JSONObject stage(Job job, String name, StageFn fn) throws Exception {
        Stage s = new Stage(name);
        synchronized (job.stages) { job.stages.add(s); }
        try {
            JSONObject v = fn.run();
            s.state = "done";
            return v;
        } catch (Exception e) {
            s.state = "failed";
            s.detail = e.getMessage();
            throw e;
        }
    }

    // ---------- Pipeline (mirror of server.ts) ----------
    private void pipeline(Job job, File input) {
        File dir = new File(jobsDir, job.id);
        try {
            JSONObject dec16 = stage(job, "decoder ministry (mono 16 kHz)",
                    () -> runCore("decode", input.getPath(),
                            new File(dir, "mono16.f32").getPath(), "16000", "1"));
            stage(job, "decoder ministry (stereo 44.1 kHz)",
                    () -> runCore("decode", input.getPath(),
                            new File(dir, "stereo44.f32").getPath(), "44100", "2"));
            stage(job, "decoder ministry (mono 44.1 kHz)",
                    () -> runCore("decode", input.getPath(),
                            new File(dir, "mono44.f32").getPath(), "44100", "1"));
            JSONObject analysis = stage(job,
                    "core ministries (bands, picture, melody, rhythm, texture, peakiness, structure)",
                    () -> runCore(new File(dir, "mono16.f32").getPath()));
            JSONObject naming = stage(job, "naming ministry",
                    () -> runCore("naming", new File(dir, "mono44.f32").getPath()));
            JSONObject fingerprint = stage(job, "fingerprint ministry",
                    () -> runCore("fingerprint", new File(dir, "mono44.f32").getPath()));
            JSONObject stereo = stage(job, "stereo ministry",
                    () -> runCore("stereo", new File(dir, "stereo44.f32").getPath()));

            JSONArray windows = analysis.getJSONArray("windows");
            double duration = windows.length() * 0.25;
            double sum = 0; int sounding = 0; double peak = -1e9;
            JSONArray timeline = new JSONArray();
            JSONArray pictureRows = new JSONArray();
            for (int i = 0; i < windows.length(); i++) {
                JSONObject w = windows.getJSONObject(i);
                double rms = w.getDouble("rms_db");
                if (rms > -60) { sum += rms; sounding++; }
                peak = Math.max(peak, rms);
                timeline.put(new JSONObject()
                        .put("start_sec", i * 0.25).put("end_sec", (i + 1) * 0.25)
                        .put("rms_db", rms).put("bands", w.opt("bands")));
                pictureRows.put(w.opt("picture"));
            }
            JSONObject melodyIn = analysis.getJSONObject("melody");
            JSONArray sources = melodyIn.optJSONArray("source");
            int yin = 0, ac = 0, interp = 0;
            if (sources != null) {
                for (int i = 0; i < sources.length(); i++) {
                    String s = sources.optString(i);
                    if ("yin".equals(s)) yin++;
                    else if ("ac".equals(s)) ac++;
                    else if ("interp".equals(s)) interp++;
                }
            }
            JSONObject structure = analysis.getJSONObject("structure");
            JSONArray unknowns = new JSONArray();
            JSONArray u1 = structure.optJSONArray("unknowns");
            if (u1 != null) for (int i = 0; i < u1.length(); i++) unknowns.put(u1.get(i));
            JSONArray u2 = dec16.optJSONArray("discard_unknowns");
            if (u2 != null) for (int i = 0; i < u2.length(); i++) unknowns.put(u2.get(i));

            JSONObject result = new JSONObject();
            result.put("schema_version", "tinytunes.audio-perception/v2");
            result.put("proof_state_schema", "tinytunes.proof-state/v2");
            result.put("engine", "rust+android app");
            result.put("source", new JSONObject()
                    .put("file_name", job.fileName)
                    .put("duration_sec", duration)
                    .put("decoder", dec16.opt("decoder"))
                    .put("discards", dec16.optJSONArray("discards") != null
                            ? dec16.optJSONArray("discards") : new JSONArray())
                    .put("decoder_report", dec16.optJSONObject("report") != null
                            ? dec16.optJSONObject("report") : new JSONObject()));
            JSONObject summary = new JSONObject();
            summary.put("average_rms_db", sounding > 0
                    ? Math.round(100.0 * sum / sounding) / 100.0 : JSONObject.NULL);
            summary.put("peak_rms_db", windows.length() > 0 ? peak : JSONObject.NULL);
            summary.put("dynamic_range_db", structure.opt("dynamic_range_db"));
            JSONObject rhythm = analysis.getJSONObject("rhythm");
            summary.put("estimated_tempo_bpm", rhythm.opt("tempo_bpm"));
            summary.put("tempo_window_sec", rhythm.opt("tempo_window"));
            // Null support => tempo confidence UNKNOWN; never invent 1.0.
            summary.put("tempo_support_fraction",
                    rhythm.has("tempo_support_fraction")
                            ? rhythm.opt("tempo_support_fraction")
                            : JSONObject.NULL);
            summary.put("onset_count", rhythm.getJSONArray("beats_sec").length());
            result.put("summary", summary);
            result.put("timeline", timeline);
            result.put("picture", new JSONObject()
                    .put("frequencies_hz", analysis.opt("frequencies_hz"))
                    .put("window_sec", 0.25)
                    .put("windows_db", pictureRows));
            result.put("melody", new JSONObject()
                    .put("frame_sec", melodyIn.opt("frame_sec"))
                    .put("pitch_hz", melodyIn.opt("pitch_hz"))
                    .put("source", sources)
                    .put("yin_frames", yin).put("ac_only_frames", ac)
                    .put("interp_frames", interp));
            result.put("rhythm", rhythm);
            result.put("texture", analysis.opt("texture"));
            result.put("peakiness", analysis.opt("peakiness"));
            result.put("sections", structure.opt("sections"));
            result.put("arc", structure.opt("arc"));
            result.put("self_check", structure.opt("self_check"));
            result.put("unknowns", unknowns);
            result.put("unknowns_timeline", structure.opt("unknowns_timeline"));
            result.put("naming", naming);
            result.put("fingerprint", fingerprint);
            result.put("stereo", stereo);
            result.put("discards", dec16.optJSONArray("discards") != null
                    ? dec16.optJSONArray("discards") : new JSONArray());

            File resultPath = new File(dir, "result.json");
            writeFile(resultPath, result.toString());
            JSONObject confidence = stage(job, "confidence ministry",
                    () -> runCore("confidence", resultPath.getPath()));
            // Join naming confidence; JSON null stays UNKNOWN.
            if (naming.has("confidence")) {
                confidence.put("naming", naming.opt("confidence"));
            }
            result.put("confidence", confidence);
            writeFile(resultPath, result.toString());
            JSONObject eye = stage(job, "eye ministry",
                    () -> runCore("eye", resultPath.getPath(),
                            new File(dir, "out").getPath()));
            JSONObject ttp = stage(job, "partials ministry (.ttp information)",
                    () -> runCore("ttp-encode",
                            new File(dir, "stereo44.f32").getPath(),
                            new File(dir, "out").getPath()));
            JSONObject npc = stage(job,
                    "NPC verifier (constructed audio from information alone)",
                    () -> runCore("npc",
                            new File(dir, "out-partials.ttp").getPath(),
                            new File(dir, "out").getPath()));
            result.put("eye", eye);
            result.put("partials_data", ttp);
            result.put("npc_proof", npc);
            writeFile(resultPath, result.toString());
            job.result = result;
            job.state = "done";
        } catch (Exception e) {
            job.state = "failed";
            job.error = e.getMessage();
        }
    }

    private static void writeFile(File f, String s) throws IOException {
        try (FileOutputStream o = new FileOutputStream(f)) {
            o.write(s.getBytes(StandardCharsets.UTF_8));
        }
    }

    // ---------- HTTP ----------
    private static final Map<String, String[]> DOWNLOADS = new HashMap<>();
    static {
        DOWNLOADS.put("analysis", new String[]{"result.json", "application/json"});
        DOWNLOADS.put("ttp", new String[]{"out-partials.ttp", "application/octet-stream"});
        DOWNLOADS.put("eye", new String[]{"out-eye.html", "text/html"});
        DOWNLOADS.put("constructed", new String[]{"out-npc-rebuilt.wav", "audio/wav"});
        DOWNLOADS.put("proof", new String[]{"out-npc-proof.md", "text/markdown"});
        DOWNLOADS.put("proof_json", new String[]{"out-npc-proof.json", "application/json"});
    }

    private void handle(Socket s) {
        try (Socket sock = s) {
            InputStream in = sock.getInputStream();
            OutputStream out = sock.getOutputStream();
            BufferedReader head = new BufferedReader(
                    new InputStreamReader(in, StandardCharsets.UTF_8));
            String line = head.readLine();
            if (line == null) return;
            String[] parts = line.split(" ");
            if (parts.length < 2) return;
            String method = parts[0];
            String rawPath = parts[1];
            long contentLength = 0;
            String h;
            while ((h = head.readLine()) != null && !h.isEmpty()) {
                int c = h.indexOf(':');
                if (c > 0 && h.substring(0, c).trim()
                        .equalsIgnoreCase("content-length")) {
                    contentLength = Long.parseLong(h.substring(c + 1).trim());
                }
            }
            String path = rawPath;
            Map<String, String> query = new HashMap<>();
            int q = rawPath.indexOf('?');
            if (q >= 0) {
                path = rawPath.substring(0, q);
                for (String kv : rawPath.substring(q + 1).split("&")) {
                    int eq = kv.indexOf('=');
                    if (eq > 0) query.put(URLDecoder.decode(kv.substring(0, eq), "UTF-8"),
                            URLDecoder.decode(kv.substring(eq + 1), "UTF-8"));
                }
            }

            if ("GET".equals(method) && "/".equals(path)) {
                try (InputStream a = ctx.getAssets().open("index.html")) {
                    send(out, 200, readAll(a), "text/html");
                }
                return;
            }
            if ("POST".equals(method) && "/api/jobs".equals(path)) {
                String name = query.getOrDefault("name", "audio")
                        .replaceAll("[^\\w.\\- ]", "_");
                String id = UUID.randomUUID().toString().substring(0, 8);
                File dir = new File(jobsDir, id);
                //noinspection ResultOfMethodCallIgnored
                dir.mkdirs();
                String ext = name.contains(".")
                        ? name.substring(name.lastIndexOf('.')) : ".bin";
                File input = new File(dir, "input" + ext);
                try (FileOutputStream fos = new FileOutputStream(input)) {
                    byte[] buf = new byte[65536];
                    long left = contentLength;
                    int n;
                    while (left > 0 && (n = in.read(buf, 0,
                            (int) Math.min(buf.length, left))) > 0) {
                        fos.write(buf, 0, n);
                        left -= n;
                    }
                }
                Job job = new Job(id, name);
                jobs.put(id, job);
                Thread t = new Thread(() -> pipeline(job, input), "tinytunes-job");
                t.setDaemon(true);
                t.start();
                send(out, 202, new JSONObject().put("id", id)
                        .put("state", job.state).toString(), "application/json");
                return;
            }
            String[] seg = path.split("/");
            if ("GET".equals(method) && seg.length >= 4
                    && "api".equals(seg[1]) && "jobs".equals(seg[2])) {
                Job job = jobs.get(seg[3]);
                if (job == null) {
                    send(out, 404, "{\"error\":\"unknown job\"}", "application/json");
                    return;
                }
                if (seg.length >= 5 && "download".equals(seg[4])) {
                    String[] entry = DOWNLOADS.get(query.getOrDefault("kind", ""));
                    if (entry == null) {
                        send(out, 400, "{\"error\":\"unknown kind\"}", "application/json");
                        return;
                    }
                    File f = new File(new File(jobsDir, job.id), entry[0]);
                    if (!f.isFile()) {
                        send(out, 404, "{\"error\":\"not ready\"}", "application/json");
                        return;
                    }
                    String header = "HTTP/1.1 200 OK\r\nContent-Type: " + entry[1]
                            + "\r\nContent-Length: " + f.length()
                            + "\r\nContent-Disposition: attachment; filename=\""
                            + entry[0] + "\"\r\nConnection: close\r\n\r\n";
                    out.write(header.getBytes(StandardCharsets.UTF_8));
                    try (FileInputStream fis = new FileInputStream(f)) {
                        byte[] buf = new byte[65536];
                        int n;
                        while ((n = fis.read(buf)) > 0) out.write(buf, 0, n);
                    }
                    out.flush();
                    return;
                }
                JSONObject body = new JSONObject();
                body.put("id", job.id);
                body.put("fileName", job.fileName);
                body.put("state", job.state);
                if (job.error != null) body.put("error", job.error);
                JSONArray stages = new JSONArray();
                synchronized (job.stages) {
                    for (Stage st : job.stages) {
                        JSONObject o = new JSONObject()
                                .put("name", st.name).put("state", st.state);
                        if (st.detail != null) o.put("detail", st.detail);
                        stages.put(o);
                    }
                }
                body.put("stages", stages);
                if (job.result != null) {
                    JSONObject r = job.result;
                    body.put("summary", r.opt("summary"));
                    body.put("naming", r.opt("naming"));
                    body.put("fingerprint", r.opt("fingerprint"));
                    JSONObject stereo = r.optJSONObject("stereo");
                    if (stereo != null && stereo.optJSONArray("windows") != null) {
                        body.put("stereo_windows",
                                stereo.optJSONArray("windows").length());
                    }
                    body.put("schema_version", r.opt("schema_version"));
                    body.put("proof_state_schema", r.opt("proof_state_schema"));
                    body.put("confidence", r.opt("confidence"));
                    body.put("unknowns", r.opt("unknowns"));
                    body.put("discards", r.opt("discards"));
                    body.put("sections", r.opt("sections"));
                }
                if ("done".equals(job.state)) {
                    body.put("choice",
                            "full file or constructed audio made by TinyTunes?");
                }
                send(out, 200, body.toString(), "application/json");
                return;
            }
            send(out, 404, "{\"error\":\"not found\"}", "application/json");
        } catch (Exception ignored) {
            // Client went away or malformed request; nothing to report.
        }
    }

    private static void send(OutputStream out, int code, String body, String type)
            throws IOException {
        byte[] b = body.getBytes(StandardCharsets.UTF_8);
        String header = "HTTP/1.1 " + code + " OK\r\nContent-Type: " + type
                + "\r\nContent-Length: " + b.length
                + "\r\nConnection: close\r\n\r\n";
        out.write(header.getBytes(StandardCharsets.UTF_8));
        out.write(b);
        out.flush();
    }
}
