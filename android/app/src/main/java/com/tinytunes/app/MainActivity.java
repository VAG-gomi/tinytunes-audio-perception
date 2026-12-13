package com.tinytunes.app;

import android.app.Activity;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * TinyTunes Android shell: WebView over the embedded localhost
 * server (Server.java), which drives the Rust core. One flow:
 * pick audio/video, Run, choose full file or constructed audio.
 * Fully offline; the file never leaves the phone.
 */
public class MainActivity extends Activity {
    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private static final int REQ_FILE = 42;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        new Server(this).start();

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return false; // everything stays on 127.0.0.1
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v,
                    ValueCallback<Uri[]> callback, FileChooserParams params) {
                fileCallback = callback;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("*/*");
                i.putExtra(Intent.EXTRA_MIME_TYPES,
                        new String[]{"audio/*", "video/*"});
                startActivityForResult(i, REQ_FILE);
                return true;
            }
        });
        web.setDownloadListener((url, ua, disposition, mime, length) ->
                saveDownload(url, disposition));
        setContentView(web);
        // Give the embedded server a moment to bind.
        web.postDelayed(() -> web.loadUrl("http://127.0.0.1:" + Server.PORT + "/"), 400);
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == REQ_FILE && fileCallback != null) {
            Uri[] uris = null;
            if (result == RESULT_OK && data != null && data.getData() != null) {
                uris = new Uri[]{data.getData()};
            }
            fileCallback.onReceiveValue(uris);
            fileCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }

    /** Save a localhost download into Downloads/TinyTunes. */
    private void saveDownload(String url, String disposition) {
        String name = "tinytunes-output";
        if (disposition != null && disposition.contains("filename=\"")) {
            int a = disposition.indexOf("filename=\"") + 10;
            int b = disposition.indexOf('"', a);
            if (b > a) name = disposition.substring(a, b);
        }
        final String fileName = name;
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                try (InputStream in = c.getInputStream()) {
                    if (Build.VERSION.SDK_INT >= 29) {
                        ContentValues v = new ContentValues();
                        v.put(MediaStore.Downloads.DISPLAY_NAME, fileName);
                        v.put(MediaStore.Downloads.RELATIVE_PATH,
                                Environment.DIRECTORY_DOWNLOADS + "/TinyTunes");
                        Uri uri = getContentResolver().insert(
                                MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                        if (uri == null) throw new Exception("MediaStore insert failed");
                        try (OutputStream o = getContentResolver().openOutputStream(uri)) {
                            copy(in, o);
                        }
                    } else {
                        File dir = new File(getExternalFilesDir(
                                Environment.DIRECTORY_DOWNLOADS), "TinyTunes");
                        //noinspection ResultOfMethodCallIgnored
                        dir.mkdirs();
                        try (OutputStream o = new FileOutputStream(
                                new File(dir, fileName))) {
                            copy(in, o);
                        }
                    }
                }
                runOnUiThread(() -> Toast.makeText(this,
                        "Saved to Downloads/TinyTunes/" + fileName,
                        Toast.LENGTH_LONG).show());
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(this,
                        "Download failed: " + e.getMessage(),
                        Toast.LENGTH_LONG).show());
            }
        }, "tinytunes-download").start();
    }

    private static void copy(InputStream in, OutputStream out) throws Exception {
        byte[] buf = new byte[65536];
        int n;
        while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
    }
}
