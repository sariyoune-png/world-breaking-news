package com.wbn.learn;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * Online first: the app opens the website, so new episodes appear without a new APK.
 * Without internet it opens the episodes inside the APK (assets/index.html).
 */
public class MainActivity extends Activity {
    // The GitHub Pages website. Change it here if the repository moves.
    private static final String SITE = "https://sariyoune-png.github.io/world-breaking-news/";
    private static final String OFFLINE = "file:///android_asset/index.html";
    private static final long REFRESH_MS = 30 * 60 * 1000L;   // reload the home page after 30 min in the background

    private WebView web;
    private long loadedAt;
    private boolean clearHistory;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 21) {
            w.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS);
            w.setStatusBarColor(Color.parseColor("#9E0B23"));
        }
        web = new WebView(this);
        web.setBackgroundColor(Color.WHITE);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(true);
        s.setTextZoom(100);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            private boolean open(String url) {
                if (url.startsWith(SITE) || url.startsWith("file:")) return false;   // our pages stay in the app
                if (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("mailto:")) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception e) { }
                    return true;                                                      // sources open in the browser
                }
                return false;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) { return open(url); }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return open(r.getUrl().toString()); }

            // No internet (or the site is down): show the episodes inside the app instead.
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) offline(r.getUrl().toString());
            }
            @SuppressWarnings("deprecation")
            @Override public void onReceivedError(WebView v, int code, String desc, String url) {   // Android 5 and 6
                offline(url);
            }
            // Forget the failed online page, so the Back button closes the app instead of trying it again.
            @Override public void onPageFinished(WebView v, String url) {
                if (clearHistory && OFFLINE.equals(url)) { clearHistory = false; v.clearHistory(); }
            }
        });
        setContentView(web);
        if (state != null && web.restoreState(state) != null) loadedAt = System.currentTimeMillis();
        else home();
    }

    private void home() {
        loadedAt = System.currentTimeMillis();
        web.loadUrl(SITE + "?t=" + loadedAt);   // ?t= skips the phone's cache, so the newest episode list shows
    }

    private void offline(String failedUrl) {
        if (failedUrl != null && failedUrl.startsWith("file:")) return;
        clearHistory = true;
        web.stopLoading();
        web.loadUrl(OFFLINE);
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Back after a long time on the home page (online or offline): look for new episodes again.
        String u = web.getUrl();
        boolean onHome = u == null || u.startsWith(SITE + "?") || u.equals(SITE) || u.equals(OFFLINE);
        if (onHome && System.currentTimeMillis() - loadedAt > REFRESH_MS) home();
    }

    @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }

    @Override protected void onDestroy() { if (web != null) web.destroy(); super.onDestroy(); }
}
