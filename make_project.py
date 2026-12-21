#!/usr/bin/env python3
"""
Builds an Android project (3 apps) from the HTML files in this repo.
  admin.html  -> EH Owner   (com.elitehackers.owner)
  seller.html -> EH Seller  (com.elitehackers.seller)
  index.html  -> AIM AI     (com.elitehackers.aimai)
Each app is a small WebView that shows its HTML page from inside the APK.
Run from the repo root:  python3 make_project.py
"""
import os, shutil

OUT = "project"
APPS = {
    "owner":    dict(html="admin.html",  icon="icon-owner-192.png",    name="EH Owner"),
    "seller":   dict(html="seller.html", icon="icon-seller-192.png",   name="EH Seller"),
    "customer": dict(html="index.html",  icon="icon-customer-192.png", name="AIM AI"),
}

def write(path, text):
    path = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

shutil.rmtree(OUT, ignore_errors=True)

write("settings.gradle.kts", '''pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "EliteHackersApps"
include(":app")
''')

write("build.gradle.kts", '''plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
''')

write("gradle.properties", '''org.gradle.jvmargs=-Xmx3g -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
''')

write("app/build.gradle.kts", '''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.elitehackers.panel"
    compileSdk = 34

    defaultConfig {
        minSdk = 24
        targetSdk = 34
        versionCode = 2
        versionName = "2.0"
    }

    flavorDimensions += "app"
    productFlavors {
        create("owner")    { dimension = "app"; applicationId = "com.elitehackers.owner" }
        create("seller")   { dimension = "app"; applicationId = "com.elitehackers.seller" }
        create("customer") { dimension = "app"; applicationId = "com.elitehackers.aimai" }
    }

    buildTypes {
        release { isMinifyEnabled = false }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    lint {
        checkReleaseBuilds = false
        abortOnError = false
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.11.0")
}
''')

write("app/src/main/AndroidManifest.xml", '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />

    <queries>
        <intent>
            <action android:name="android.intent.action.VIEW" />
            <data android:scheme="https" />
        </intent>
    </queries>

    <application
        android:allowBackup="false"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:theme="@style/AppTheme"
        android:usesCleartextTraffic="false">

        <activity
            android:name=".MainActivity"
            android:configChanges="orientation|screenSize|keyboardHidden|smallestScreenSize|screenLayout"
            android:exported="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
''')

write("app/src/main/res/values/themes.xml", '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowBackground">#070711</item>
        <item name="android:statusBarColor">#070711</item>
        <item name="android:navigationBarColor">#070711</item>
    </style>
</resources>
''')

write("app/src/main/java/com/elitehackers/panel/MainActivity.kt", '''package com.elitehackers.panel

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.webkit.WebViewAssetLoader

class MainActivity : Activity() {

    private lateinit var web: WebView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        web = WebView(this)
        web.setBackgroundColor(Color.parseColor("#070711"))
        setContentView(web)

        // Serves the HTML packed inside the APK from a safe https address,
        // so Firebase login and saved data work normally.
        val loader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView, request: WebResourceRequest
            ): WebResourceResponse? = loader.shouldInterceptRequest(request.url)

            override fun shouldOverrideUrlLoading(
                view: WebView, request: WebResourceRequest
            ): Boolean {
                val url = request.url
                if (url.host == "appassets.androidplatform.net") return false
                // Anything else (for example the Telegram link) opens outside the app.
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, url))
                } catch (e: Exception) {
                    // no app can open it
                }
                return true
            }
        }

        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true      // localStorage + IndexedDB (saved logins)
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false

        if (savedInstanceState != null) {
            web.restoreState(savedInstanceState)
        } else {
            web.loadUrl("https://appassets.androidplatform.net/assets/app.html")
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        web.saveState(outState)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (web.canGoBack()) web.goBack() else super.onBackPressed()
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }
}
''')

for flavor, a in APPS.items():
    base = f"app/src/{flavor}"
    if not os.path.exists(a["html"]):
        raise SystemExit("Missing file in repo root: " + a["html"])
    if not os.path.exists(a["icon"]):
        raise SystemExit("Missing file in repo root: " + a["icon"])
    os.makedirs(os.path.join(OUT, base, "assets"), exist_ok=True)
    shutil.copy(a["html"], os.path.join(OUT, base, "assets", "app.html"))
    os.makedirs(os.path.join(OUT, base, "res", "mipmap-nodpi"), exist_ok=True)
    shutil.copy(a["icon"], os.path.join(OUT, base, "res", "mipmap-nodpi", "ic_launcher.png"))
    write(f"{base}/res/values/strings.xml",
          f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="app_name">{a["name"]}</string>\n</resources>\n')

print("Project created in ./" + OUT)
