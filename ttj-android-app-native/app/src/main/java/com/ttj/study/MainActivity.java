package com.ttj.study;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

public final class MainActivity extends Activity {
    private WebView webView;
    private String moduleCatalog;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.rgb(23, 50, 79));
        getWindow().setNavigationBarColor(Color.rgb(243, 246, 250));
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);

        try {
            moduleCatalog = readAsset("modules.json");
        } catch (IOException error) {
            throw new IllegalStateException("Could not load bundled TTJ module catalog.", error);
        }

        webView = new WebView(this);
        webView.setBackgroundColor(Color.rgb(243, 246, 250));
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        webView.addJavascriptInterface(new ModuleBridge(), "TTJAndroid");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String url = request.getUrl().toString();
                return !url.startsWith("file:///android_asset/");
            }
        });
        setContentView(webView);
        webView.loadUrl("file:///android_asset/index.html");
    }

    private String readAsset(String name) throws IOException {
        try (InputStream input = getAssets().open(name);
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) {
                output.write(buffer, 0, count);
            }
            return output.toString(StandardCharsets.UTF_8.name());
        }
    }

    @Override
    public void onBackPressed() {
        if (webView == null) {
            super.onBackPressed();
            return;
        }
        webView.evaluateJavascript(
                "window.TTJNavigateBack ? window.TTJNavigateBack() : false",
                handled -> {
                    if (!"true".equals(handled)) {
                        super.onBackPressed();
                    }
                });
    }

    private final class ModuleBridge {
        @JavascriptInterface
        public String getModuleCatalog() {
            return moduleCatalog;
        }

        @JavascriptInterface
        public String getModuleText(String moduleId) {
            if (moduleId == null || !moduleId.matches("[a-z0-9-]+")) {
                throw new IllegalArgumentException("Invalid TTJ module ID.");
            }
            try {
                JSONArray modules = new JSONObject(moduleCatalog).getJSONArray("modules");
                for (int index = 0; index < modules.length(); index++) {
                    JSONObject module = modules.getJSONObject(index);
                    if (moduleId.equals(module.getString("id"))) {
                        String file = module.getString("file");
                        if (!file.matches("\\./modules/[a-z0-9-]+\\.txt")) {
                            throw new IllegalArgumentException("Invalid TTJ module asset path.");
                        }
                        return readAsset(file.substring(2));
                    }
                }
            } catch (JSONException | IOException error) {
                throw new IllegalStateException("Could not load TTJ module " + moduleId + ".", error);
            }
            throw new IllegalArgumentException("Unknown TTJ module.");
        }
    }
}
