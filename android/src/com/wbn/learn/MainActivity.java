package com.wbn.learn;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.WebBackForwardList;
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

    private WebView web;
    private boolean clearHistory;   // after loading the list: forget older pages, so Back closes the app
    private boolean wasPaused;      // the app went to the background at least once

    /** The list of episodes (online or offline). Episode pages are not the list. */
    private static boolean isHome(String u) {
        return u == null || u.equals(SITE) || u.startsWith(SITE + "?") || u.equals(OFFLINE)
                || u.equals(SITE + "index.html") || u.startsWith(SITE + "index.html?");
    }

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
                if (url.startsWith(SITE) && isHome(url) && !url.contains("?t=")) { home(); return true; }  // "All episodes": newest list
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
            // The list is loaded: forget older pages (and a failed online try), so Back closes the app.
            @Override public void onPageFinished(WebView v, String url) {
                if (clearHistory && isHome(url)) { clearHistory = false; v.clearHistory(); }
            }
        });
        setContentView(web);
        if (state == null || web.restoreState(state) == null) home();
    }

    /** Load the newest list of episodes from the website (offline: the list inside the app). */
    private void home() {
        clearHistory = true;
        web.loadUrl(SITE + "?t=" + System.currentTimeMillis());   // ?t= skips the phone's cache
    }

    private void offline(String failedUrl) {
        if (failedUrl != null && failedUrl.startsWith("file:")) return;
        clearHistory = true;
        web.stopLoading();
        web.loadUrl(OFFLINE);
    }

    @Override
    protected void onPause() {
        super.onPause();
        wasPaused = true;
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Every time the app comes back to the list, load the newest list.
        // An episode page is not reloaded, so the audio does not stop.
        if (wasPaused && isHome(web.getUrl())) home();
    }

    @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }

    @Override
    public void onBackPressed() {
        if (!web.canGoBack()) { super.onBackPressed(); return; }
        WebBackForwardList h = web.copyBackForwardList();
        String prev = h.getCurrentIndex() > 0 ? h.getItemAtIndex(h.getCurrentIndex() - 1).getUrl() : null;
        if (prev != null && isHome(prev)) home();   // back to the list: the newest list, not the old copy
        else web.goBack();
    }

    @Override protected void onDestroy() { if (web != null) web.destroy(); super.onDestroy(); }
}
