#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_treedaw.py - разворачивает проект TreeDAW 0.3.2 целиком (все папки и файлы без сокращений).
Использование:  python3 build_treedaw.py [папка_назначения]   (по умолчанию ./TreeDAW)"""
import os, sys
from pathlib import Path

FILES = {
    'settings.gradle.kts': '''pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "TreeDAW"
include(":app")
''',

    'build.gradle.kts': '''plugins {
    id("com.android.application") version "8.5.0" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
''',

    'gradle.properties': '''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
''',

    'gradle/wrapper/gradle-wrapper.properties': '''distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.7-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
''',

    '.github/workflows/build-apk.yml': '''name: Build TreeDAW APK


on:
  push:
    branches: [ main, master ]
  pull_request:
  workflow_dispatch:

jobs:
  apk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5

      - name: Set up JDK 17
        uses: actions/setup-java@v5
        with:
          distribution: temurin
          java-version: '17'

      - name: Set up Android SDK
        uses: android-actions/setup-android@v3

      - name: Install NDK and CMake
        run: |
          yes | sdkmanager --licenses > /dev/null || true
          sdkmanager "platforms;android-34" "build-tools;34.0.0" "ndk;26.1.10909125" "cmake;3.22.1"

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'

      - name: Create Gradle wrapper
        run: gradle wrapper --gradle-version 8.7 --no-daemon

      - name: Build debug APK
        run: ./gradlew assembleDebug --no-daemon --stacktrace

      - name: Upload build reports on failure
        if: failure()
        uses: actions/upload-artifact@v5
        with:
          name: build-reports
          path: |
            app/build/reports
            app/.cxx/**/*.log
          if-no-files-found: ignore

      - name: Upload APK
        uses: actions/upload-artifact@v5
        with:
          name: TreeDAW-debug-apk
          path: app/build/outputs/apk/debug/app-debug.apk
          if-no-files-found: error
''',

    'CHANGELOG.md': '''# Changelog

## 0.3.2-beta
* Тональность и гармония Ableton Live + М. Хьюитт: панель `Scale` (по умолчанию **F Minor**), полный список из 32 ладов, подсветка ступеней, `Snap to Scale`, генератор аккордов (`+Triad`, `+7th`, `+9th`, каденции), трансформации клипа (`÷2`, `×2`, `Rev`, `Inv`, `Legato`, `Dup`) и подсказки интервалов в режиме `?`.
* Сэмплер и Slicing внутри аудиоклипа: нарезка клипа на слайсы (`Slice 4 / 8 / 16 / Transients`) с отрисовкой линий разреза на волне, быстрый экспорт нарезки в MIDI-дорожку (`Slice → MIDI`) и огибающие клипа (`Fade In/Out`, `Duck`, `Tremolo`, `Gate`).
* Демо-сет 175 BPM в F Minor: стартовый Neurofunk / DnB проект по референсу (металлическое интро, брейкбит-разгон, дроп с Reese-басом, пэдами и арпеджио).
* Адаптивный портретный интерфейс Touch-First: при вертикальной ориентации экрана включается сетка клипов 6×6 с банками дорожек (`1–6`, `7–12`, `13–18`, `19–24`) и нижней панелью управления (`Cutoff`, `Pan`, `Reverb`, `Delay`, громкость, `M/S/R`).

## 0.3.0-beta
* Интерфейс: серая тема в стиле Ableton Live 11 по умолчанию (меню ☰ → Theme переключает на Sci-Fi HUD); яркие заголовки дорожек, Return A/B и Master; поиск в браузере; панель анализаторов остаётся тёмной.
* Свободный поворот экрана (`fullSensor`).
* Звук: вывод Oboe Shared + буфер 4 burst + LatencyTuner; микрофон открывается только при Arm / Monitor = In; анализаторы считаются только пока открыта панель TEL; опрос движка ~30 Гц.
* Файлы: Files… (системный проводник, несколько файлов) и Folder…; Strudel-клипы стартуют в режиме Synced.
* Диагностика: сообщения об ошибках теперь видны; лог падения Kotlin копируется в буфер обмена при следующем запуске; в CI при падении загружается артефакт build-reports.
* Режим подсказок «?» и значения ручек при вращении.
* История версий: автосохранение сессии при сворачивании (10 последних), восстановление из меню ☰.
''',
    'README.md': '''# TreeDAW

Мобильная/десктопная DAW: сессионный запуск клипов + модульная система и Next Actions + Strudel-подобный live-coding + линейный Arrangement + гармония и Slicing.
Единое C++20-ядро (без Android-заголовков) собирается как **Android APK** (JNI + Oboe + Jetpack Compose) и как **Desktop Linux** (miniaudio + Dear ImGui).

## Состав

| Часть | Файлы |
|---|---|
| Ядро (общее) | `app/src/main/cpp/{DSP.h, Effects.h, Instruments.h, Engine.h, Engine.cpp, EngineAudio.cpp, EngineRender.cpp, Arrangement.cpp, Analyzer.h, Stems.h, Strudel.h, Demo.cpp, Params.h, treedaw_api.h, treedaw_api.cpp}` |
| Android | `native-lib.cpp` (JNI + Oboe), `app/src/main/java/com/minidaw/app/*.kt`, Gradle, `.github/workflows/build-apk.yml` |
| Desktop | `desktop/CMakeLists.txt`, `desktop/main.cpp`, `desktop/test_capi.cpp`, `desktop/test_robust.cpp` |

## Сборка APK
Залейте репозиторий на GitHub: Actions → *Build TreeDAW APK* → артефакт `TreeDAW-debug-apk` (`app-debug.apk`).
Локально: `gradle wrapper && ./gradlew assembleDebug`. ABI: arm64-v8a (Xperia 5 II, Galaxy A24).

## Новое в 0.3.2-beta
* **Тональность и гармония (Ableton + М. Хьюитт):** панель `Scale` (по умолчанию **F Minor**) с полным списком из 32 ладов, подсветкой ступеней, притягиванием нот (`Snap to Scale`), генератором аккордов (`+Triad`, `+7th`, `+9th`, каденции), трансформациями клипа (`÷2`, `×2`, `Rev`, `Inv`, `Legato`, `Dup`) и подсказками интервалов в режиме `?`.
* **Slicing и огибающие аудиоклипа:** нарезка аудиоклипа на слайсы (`Slice 4 / 8 / 16 / Transients`) с экспортом в MIDI-дорожку (`Slice → MIDI`) и огибающие клипа (`Fade In/Out`, `Duck`, `Tremolo`, `Gate`).
* **Демо-сет 175 BPM в F Minor:** стартовый Neurofunk / DnB проект по референсу.
* **Адаптивный портретный интерфейс Touch-First:** сетка клипов 6×6 с банками дорожек (`1–6`, `7–12`, `13–18`, `19–24`) и нижней панелью управления (`Cutoff`, `Pan`, `Reverb`, `Delay`, громкость, `M/S/R`).
''',

    'app/build.gradle.kts': '''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.minidaw.app"
    compileSdk = 34
    ndkVersion = "26.1.10909125"

    defaultConfig {
        applicationId = "com.treedaw.app"
        minSdk = 29
        targetSdk = 34
        versionCode = 4
        versionName = "0.3.2-beta"
        ndk { abiFilters += listOf("arm64-v8a") }
        externalNativeBuild {
            cmake {
                arguments += listOf("-DANDROID_STL=c++_shared", "-DANDROID_ARM_NEON=TRUE")
                cppFlags += "-std=c++20"
            }
        }
    }

    buildTypes {
        debug { isMinifyEnabled = false }
        release { isMinifyEnabled = false }
    }

    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    buildFeatures {
        compose = true
        prefab = true
    }
    composeOptions { kotlinCompilerExtensionVersion = "1.5.14" }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    packaging { resources.excludes += "/META-INF/{AL2.0,LGPL2.1}" }
}

dependencies {
    implementation("com.google.oboe:oboe:1.9.3")
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.activity:activity-compose:1.9.0")
    implementation(platform("androidx.compose:compose-bom:2024.06.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")
}
''',
    'app/src/main/AndroidManifest.xml': '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://android.com">

    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />
    <uses-permission android:name="android.permission.READ_MEDIA_AUDIO" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28" />

    <uses-feature android:name="android.hardware.microphone" android:required="false" />
    <uses-feature android:name="android.hardware.audio.low_latency" android:required="false" />

    <application
        android:allowBackup="true"
        android:label="TreeDAW"
        android:supportsRtl="false"
        android:theme="@style/Theme.TreeDAW">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:screenOrientation="fullSensor"
            android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|keyboard|keyboardHidden|navigation|uiMode"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
''',

    'app/src/main/cpp/CMakeLists.txt': '''cmake_minimum_required(VERSION 3.22.1)
project(minidaw LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(oboe REQUIRED CONFIG)

add_library(minidaw SHARED
        native-lib.cpp
        Engine.cpp
        EngineAudio.cpp
        EngineRender.cpp
        Demo.cpp Arrangement.cpp treedaw_api.cpp)

target_compile_options(minidaw PRIVATE -O3 -ffast-math -fno-finite-math-only -Wall)
target_link_libraries(minidaw oboe::oboe log android)
''',
    'app/src/main/cpp/Analyzer.h': '''// Analyzer.h - измерения мастера в аудио-потоке: LUFS (BS.1770 K-weighting, momentary / short-term / integrated),
// True Peak (4x интерполяция), кольцевой буфер для осциллографа / векторскопа / FFT. Без аллокаций, только atomics.
#pragma once
#include <atomic>
#include <cmath>
#include <cstring>

namespace mdaw {

struct Analyzer {
    static constexpr int N = 16384;            // кольцо для scope/FFT
    static constexpr int BLOCK = 4800;         // 100 мс при 48 кГц
    static constexpr int MAXW = 36000;         // окон 400 мс (шаг 100 мс) ~ 1 час
    float ring[2][N]; std::atomic<int> w{0};
    // K-weighting (коэффициенты BS.1770-4 для 48 кГц)
    struct Bq { double b0, b1, b2, a1, a2, z1 = 0, z2 = 0;
        double p(double x) { double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; } };
    Bq sh[2], hp[2];
    double blockSum = 0; int blockCnt = 0;
    double blocks[30]; int nb = 0;              // последние 3 секунды по 100 мс
    float win[MAXW]; std::atomic<int> nWin{0};  // 400-мс окна (power), для integrated
    std::atomic<float> momentary{-120.f}, shortTerm{-120.f}, truePeakDb{-120.f};
    float prev[2][3] = {{0, 0, 0}, {0, 0, 0}};

    Analyzer() { for (int c = 0; c < 2; c++) {
            sh[c] = {1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, 0.73248077421585};
            hp[c] = {1.0, -2.0, 1.0, -1.99004745483398, 0.99007225036621}; }
        std::memset(ring, 0, sizeof(ring)); std::memset(blocks, 0, sizeof(blocks)); std::memset(win, 0, sizeof(win)); }

    void reset() { nWin.store(0); nb = 0; blockSum = 0; blockCnt = 0; truePeakDb.store(-120.f); momentary.store(-120.f); shortTerm.store(-120.f); }

    static float lufs(double ms) { return ms > 1e-12 ? (float)(-0.691 + 10.0 * std::log10(ms)) : -120.f; }

    void push(const float* l, const float* r, int n) {
        int wp = w.load(std::memory_order_relaxed); float tp = 0.f;
        for (int i = 0; i < n; i++) {
            ring[0][(wp + i) & (N - 1)] = l[i]; ring[1][(wp + i) & (N - 1)] = r[i];
            double a = hp[0].p(sh[0].p(l[i])), b = hp[1].p(sh[1].p(r[i]));
            blockSum += a * a + b * b;
            if (++blockCnt >= BLOCK) {
                double ms = blockSum / blockCnt; blockSum = 0; blockCnt = 0;
                if (nb < 30) blocks[nb++] = ms; else { std::memmove(blocks, blocks + 1, sizeof(double) * 29); blocks[29] = ms; }
                if (nb >= 4) { double s = 0; for (int k = nb - 4; k < nb; k++) s += blocks[k]; s /= 4.0;
                    momentary.store(lufs(s)); int c = nWin.load(); if (c < MAXW) { win[c] = (float)s; nWin.store(c + 1); } }
                if (nb >= 30) { double s = 0; for (int k = 0; k < 30; k++) s += blocks[k]; shortTerm.store(lufs(s / 30.0)); }
            }
            // true peak: 4x Catmull-Rom между предыдущими отсчётами
            const float* ch[2] = {l, r};
            for (int c = 0; c < 2; c++) {
                float x0 = prev[c][0], x1 = prev[c][1], x2 = prev[c][2], x3 = ch[c][i];
                tp = std::fmax(tp, std::fabs(x2));
                for (int k = 1; k < 4; k++) { float t = k * 0.25f;
                    float v = 0.5f * ((2.f * x1) + (-x0 + x2) * t + (2.f * x0 - 5.f * x1 + 4.f * x2 - x3) * t * t + (-x0 + 3.f * x1 - 3.f * x2 + x3) * t * t * t);
                    tp = std::fmax(tp, std::fabs(v)); }
                prev[c][0] = x1; prev[c][1] = x2; prev[c][2] = x3;
            }
        }
        w.store((wp + n) & (N - 1), std::memory_order_release);
        if (tp > 1e-6f) { float db = 20.f * std::log10(tp); if (db > truePeakDb.load()) truePeakDb.store(db); }
    }

    // UI-поток: integrated loudness с абсолютным (-70) и относительным (-10 LU) гейтом
    float integrated() const {
        int n = nWin.load(); if (n < 1) return -120.f;
        double s = 0; int c = 0;
        for (int i = 0; i < n; i++) if (lufs(win[i]) > -70.f) { s += win[i]; c++; }
        if (!c) return -120.f;
        float rel = lufs(s / c) - 10.f; s = 0; c = 0;
        for (int i = 0; i < n; i++) if (lufs(win[i]) > rel) { s += win[i]; c++; }
        return c ? lufs(s / c) : -120.f;
    }
    // UI-поток: последние n отсчётов (старые -> новые)
    void copy(float* l, float* r, int n) const {
        if (n > N) n = N; int wp = w.load(std::memory_order_acquire);
        for (int i = 0; i < n; i++) { int idx = (wp - n + i) & (N - 1); l[i] = ring[0][idx]; r[i] = ring[1][idx]; }
    }
};

}  // namespace mdaw
''',
    'app/src/main/cpp/Arrangement.cpp': '''// Arrangement.cpp - линейный таймлайн: воспроизведение размещённых клипов, автоматизация, приём данных от UI.
#include "Engine.h"
#include "Stems.h"

namespace mdaw {

bool Engine::splitStems(int t, int s, const int* dst) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES || clips[t][s].type != 1 || !clips[t][s].sample) return false;
    SampleData* sd = clips[t][s].sample;
    sd->refs.fetch_add(1);
    int n = std::min(sd->frames, SR * 120); float bars = clips[t][s].lenBeats / 4.f;
    std::vector<float> l(sd->l, sd->l + n), r(sd->r, sd->r + n);
    sampleRelease(sd);
    std::array<std::vector<float>, 8> o;
    if (!stems::split(l, r, o, (float)SR)) return false;
    for (int k = 0; k < 4; k++) {
        if (dst[k] < 0 || dst[k] >= MAX_TRACKS || !trk[dst[k]].exists) return false;
        std::vector<float> inter((size_t)n * 2); for (int i = 0; i < n; i++) { inter[(size_t)i * 2] = o[k * 2][i]; inter[(size_t)i * 2 + 1] = o[k * 2 + 1][i]; }
        if (!setClipAudio(dst[k], s, inter.data(), n, 2, SR, bars)) return false;
    }
    return true;
}

int Engine::waveform(int t, int s, int bins, float* out) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES || clips[t][s].type != 1 || !clips[t][s].sample || bins < 1) return 0;
    const SampleData* sd = clips[t][s].sample; int n = sd->frames;
    for (int b = 0; b < bins; b++) {
        long long a = (long long)n * b / bins, e = std::max(a + 1, (long long)n * (b + 1) / bins); float mn = 1e9f, mx = -1e9f;
        long long step = std::max<long long>(1, (e - a) / 64);
        for (long long i = a; i < e && i < n; i += step) { float v = 0.5f * (sd->l[i] + sd->r[i]); mn = std::min(mn, v); mx = std::max(mx, v); }
        out[b * 2] = mn > 1e8f ? 0.f : mn; out[b * 2 + 1] = mx < -1e8f ? 0.f : mx;
    }
    return n;
}

bool Engine::setArrangement(const float* pl, int nP, const float* ln, int lf) {
    Arr* a = new Arr();
    nP = std::min(nP, ARR_MAX_PLACE);
    for (int i = 0; i < nP; i++) {
        ArrPlace p{(int)pl[i * 4], (int)pl[i * 4 + 1], pl[i * 4 + 2], pl[i * 4 + 3]};
        if (p.track < 0 || p.track >= MAX_TRACKS || p.scene < 0 || p.scene >= MAX_SCENES || p.len <= 0.f || p.start < 0.f) continue;
        a->pl[a->nPlace++] = p;
    }
    std::sort(a->pl, a->pl + a->nPlace, [](const ArrPlace& x, const ArrPlace& y) { return x.start < y.start; });
    int i = 0;
    while (i + 3 <= lf && a->nLane < ARR_MAX_LANES) {
        ArrLane& L = a->lane[a->nLane]; L.track = (int)ln[i]; L.param = (int)ln[i + 1]; int n = (int)ln[i + 2]; i += 3;
        if (n < 0 || i + n * 2 > lf) break;
        L.n = std::min(n, ARR_MAX_PTS);
        for (int k = 0; k < L.n; k++) L.pts[k] = ArrPt{ln[i + k * 2], ln[i + k * 2 + 1]};
        i += n * 2;
        std::sort(L.pts, L.pts + L.n, [](const ArrPt& x, const ArrPt& y) { return x.beat < y.beat; });
        if (L.track >= 0 && L.track < MAX_TRACKS && L.n > 0) a->nLane++;
    }
    cmd(OP_ARR_PUT, 0, 0, 0, 0, 0, a);
    return true;
}

void Engine::analyzerStats(float* o) { o[0] = an.momentary.load(); o[1] = an.shortTerm.load(); o[2] = an.integrated(); o[3] = an.truePeakDb.load(); }

int Engine::pollArrEvents(float* out, int maxEv) {
    int n = 0; ArrEv e;
    while (n < maxEv && arrEv.pop(e)) { out[n * 3] = (float)e.track; out[n * 3 + 1] = (float)e.slot; out[n * 3 + 2] = e.beat; n++; }
    return n;
}

// вызывается в аудио-потоке в начале чанка [b0, b1)
void Engine::arrangementStep(double b0, double b1) {
    const Arr& A = *arr;
    bool jumped = arrPrev < 0.0 || std::fabs(b0 - arrPrev) > 1e-6;
    for (int i = 0; i < A.nPlace; i++) {
        const ArrPlace& p = A.pl[i];
        int t = p.track; if (!trk[t].exists || clips[t][p.scene].type == 0) continue;
        double end = (double)p.start + p.len;
        if (jumped) {
            if (b0 >= p.start - 1e-9 && b0 < end - 1e-9) {
                startClip(t, p.scene, LG_OFF);
                double cl = std::max(0.25f, clips[t][p.scene].lenBeats);
                rt[t].clipBeat = std::fmod(b0 - p.start, cl); rt[t].fadeIn = rt[t].clipBeat > 0 ? 1.f : 0.f;
            }
        } else {
            if (p.start >= b0 - 1e-9 && p.start < b1 - 1e-9) startClip(t, p.scene, LG_OFF);
            else if (end > b0 + 1e-9 && end <= b1 + 1e-9 && rt[t].playing == p.scene) {
                bool nextStarts = false;
                for (int k = 0; k < A.nPlace; k++) if (A.pl[k].track == t && std::fabs(A.pl[k].start - end) < 1e-4) nextStarts = true;
                if (!nextStarts) stopNow(t);
            }
        }
    }
    if (jumped) {
        for (int t = 0; t < MAX_TRACKS; t++) {
            if (!trk[t].exists || trk[t].type == TT_GROUP || rt[t].playing < 0) continue;
            bool covered = false;
            for (int i = 0; i < A.nPlace; i++) if (A.pl[i].track == t && b0 >= A.pl[i].start - 1e-9 && b0 < A.pl[i].start + A.pl[i].len - 1e-9) { covered = true; break; }
            if (!covered) stopNow(t);
        }
    }
    arrPrev = b1;
}

void Engine::applyAutomation(double b) {
    const Arr& A = *arr;
    for (int i = 0; i < A.nLane; i++) {
        const ArrLane& L = A.lane[i]; int t = L.track; if (!trk[t].exists || L.n == 0) continue;
        float v;
        if (b <= L.pts[0].beat) v = L.pts[0].value;
        else if (b >= L.pts[L.n - 1].beat) v = L.pts[L.n - 1].value;
        else {
            int k = 0; while (k + 1 < L.n && L.pts[k + 1].beat <= b) k++;
            double span = L.pts[k + 1].beat - L.pts[k].beat; float f = span > 1e-9 ? (float)((b - L.pts[k].beat) / span) : 0.f;
            v = L.pts[k].value + (L.pts[k + 1].value - L.pts[k].value) * f;
        }
        Track& T = trk[t];
        switch (L.param) {
            case 0: T.vol = clampf(v, 0.f, 1.f); break;
            case 1: T.pan = clampf(v, -1.f, 1.f); break;
            case 2: T.sendA = clampf(v, 0.f, 1.f); break;
            case 3: T.sendB = clampf(v, 0.f, 1.f); break;
            case 4: T.stripCut = clampf(v, 0.f, 1.f); break;
        }
    }
}

}  // namespace mdaw
''',
    'app/src/main/cpp/DSP.h': '''// DSP.h - базовые DSP-блоки (без выделения памяти в обработке).
#pragma once
// Защита от денормалей (медленные субнормальные числа в хвостах ревербератора/дилэя/фильтров перегружают ARM-процессор):
//   1) в обратных связях добавляется смещение 1e-18 (-360 дБ), 2) в аудио-потоке включается flush-to-zero (см. enableFlushToZero).
#if defined(__SSE__)
#include <xmmintrin.h>
#endif
inline void enableFlushToZero() {
#if defined(__aarch64__)
    unsigned long long fpcr; asm volatile("mrs %0, fpcr" : "=r"(fpcr)); fpcr |= (1ull << 24); asm volatile("msr fpcr, %0" : : "r"(fpcr));
#elif defined(__SSE__)
    _mm_setcsr(_mm_getcsr() | 0x8040);   // FTZ | DAZ
#endif
}
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>

namespace mdaw {

constexpr int SR = 48000;
constexpr float PI_F = 3.14159265358979f;
constexpr float TWO_PI_F = 6.28318530717959f;

inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
inline float dbToLin(float db) { return std::pow(10.f, db * 0.05f); }
inline float linToDb(float x) { return 20.f * std::log10(std::max(x, 1e-9f)); }
inline float midiToHz(float n) { return 440.f * std::pow(2.f, (n - 69.f) / 12.f); }
inline float expMap(float v, float lo, float hi) { return lo * std::pow(hi / lo, clampf(v, 0.f, 1.f)); }
inline float softClip(float x) {
    if (x > 1.5f) return 1.f;
    if (x < -1.5f) return -1.f;
    return x - (x * x * x) / 6.75f;
}
// Фейдер 0..1 -> усиление: 0.85 = 0 дБ, 1.0 = +6 дБ, внизу до -60 дБ и тишина.
inline float faderToDb(float v) {
    if (v <= 0.002f) return -90.f;
    if (v >= 0.85f) return (v - 0.85f) / 0.15f * 6.f;
    return 60.f * (v / 0.85f - 1.f);
}
inline float faderToGain(float v) { return v <= 0.002f ? 0.f : dbToLin(faderToDb(v)); }

struct Rng {
    uint32_t s = 22222u;
    void seed(uint32_t x) { s = x ? x : 1u; }
    float next() { s = s * 1664525u + 1013904223u; return ((s >> 8) * (1.f / 8388608.f)) - 1.f; }
    float uni() { return (next() + 1.f) * 0.5f; }
};

inline float hermite(float y0, float y1, float y2, float y3, float t) {
    float c1 = 0.5f * (y2 - y0);
    float c2 = y0 - 2.5f * y1 + 2.f * y2 - 0.5f * y3;
    float c3 = 0.5f * (y3 - y0) + 1.5f * (y1 - y2);
    return ((c3 * t + c2) * t + c1) * t + y1;
}

enum BQType { BQ_LP, BQ_HP, BQ_BP, BQ_NOTCH, BQ_PEAK, BQ_LSHELF, BQ_HSHELF };

struct Biquad {
    float b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0;
    void set(int type, float f, float q, float gdb = 0.f) {
        f = clampf(f, 15.f, SR * 0.45f);
        q = std::max(q, 0.1f);
        float w = TWO_PI_F * f / SR, cw = std::cos(w), sw = std::sin(w), al = sw / (2.f * q);
        float A = std::pow(10.f, gdb / 40.f);
        float sq = 2.f * std::sqrt(A) * al;
        float a0 = 1, aa1 = 0, aa2 = 0, bb0 = 1, bb1 = 0, bb2 = 0;
        switch (type) {
            case BQ_LP: bb0 = (1 - cw) / 2; bb1 = 1 - cw; bb2 = bb0; a0 = 1 + al; aa1 = -2 * cw; aa2 = 1 - al; break;
            case BQ_HP: bb0 = (1 + cw) / 2; bb1 = -(1 + cw); bb2 = bb0; a0 = 1 + al; aa1 = -2 * cw; aa2 = 1 - al; break;
            case BQ_BP: bb0 = al; bb1 = 0; bb2 = -al; a0 = 1 + al; aa1 = -2 * cw; aa2 = 1 - al; break;
            case BQ_NOTCH: bb0 = 1; bb1 = -2 * cw; bb2 = 1; a0 = 1 + al; aa1 = -2 * cw; aa2 = 1 - al; break;
            case BQ_PEAK: bb0 = 1 + al * A; bb1 = -2 * cw; bb2 = 1 - al * A; a0 = 1 + al / A; aa1 = -2 * cw; aa2 = 1 - al / A; break;
            case BQ_LSHELF:
                bb0 = A * ((A + 1) - (A - 1) * cw + sq); bb1 = 2 * A * ((A - 1) - (A + 1) * cw);
                bb2 = A * ((A + 1) - (A - 1) * cw - sq); a0 = (A + 1) + (A - 1) * cw + sq;
                aa1 = -2 * ((A - 1) + (A + 1) * cw); aa2 = (A + 1) + (A - 1) * cw - sq; break;
            case BQ_HSHELF:
                bb0 = A * ((A + 1) + (A - 1) * cw + sq); bb1 = -2 * A * ((A - 1) + (A + 1) * cw);
                bb2 = A * ((A + 1) + (A - 1) * cw - sq); a0 = (A + 1) - (A - 1) * cw + sq;
                aa1 = 2 * ((A - 1) - (A + 1) * cw); aa2 = (A + 1) - (A - 1) * cw - sq; break;
        }
        float ia = 1.f / a0;
        b0 = bb0 * ia; b1 = bb1 * ia; b2 = bb2 * ia; a1 = aa1 * ia; a2 = aa2 * ia;
    }
    inline float proc(float x) {
        float y = b0 * x + z1;
        z1 = b1 * x - a1 * y + z2;
        z2 = b2 * x - a2 * y + 1e-18f;
        return y;
    }
    void reset() { z1 = z2 = 0; }
    void coefs(const Biquad& o) { b0 = o.b0; b1 = o.b1; b2 = o.b2; a1 = o.a1; a2 = o.a2; }
};
struct Adsr {
    enum { IDLE, ATK, DEC, SUS, REL };
    int st = IDLE;
    float v = 0, s = 0.7f, atkInc = 0.01f, decC = 0.999f, relC = 0.999f;
    void set(float a, float d, float sus, float r) {
        atkInc = 1.f / (std::max(a, 0.0008f) * SR);
        decC = std::exp(-5.f / (std::max(d, 0.002f) * SR));
        relC = std::exp(-5.f / (std::max(r, 0.002f) * SR));
        s = sus;
    }
    void on() { st = ATK; }
    void off() { if (st != IDLE) st = REL; }
    void kill() { st = IDLE; v = 0; }
    inline float tick() {
        switch (st) {
            case ATK: v += atkInc; if (v >= 1.f) { v = 1.f; st = DEC; } break;
            case DEC: v = s + (v - s) * decC; if (v - s < 0.0005f) { v = s; st = SUS; } break;
            case SUS: v = s; break;
            case REL: v *= relC; if (v < 1e-4f) { v = 0; st = IDLE; } break;
            default: v = 0; break;
        }
        return v;
    }
};

// PolyBLEP
inline float polyBlep(float t, float dt) {
    if (t < dt) { t /= dt; return t + t - t * t - 1.f; }
    if (t > 1.f - dt) { t = (t - 1.f) / dt; return t * t + t + t + 1.f; }
    return 0.f;
}

// ---------------- Reverb (Freeverb-подобный) ----------------
class Reverb {
    struct Comb {
        std::vector<float> b; int i = 0; float f = 0;
        void init(int n) { b.assign(n, 0.f); i = 0; f = 0; }
        inline float proc(float x, float fb, float damp) {
            float o = b[i]; f = o * (1.f - damp) + f * damp + 1e-18f; b[i] = x + f * fb;
            if (++i >= (int)b.size()) i = 0; return o;
        }
    };
    struct AP {
        std::vector<float> b; int i = 0;
        void init(int n) { b.assign(n, 0.f); i = 0; }
        inline float proc(float x) {
            float bo = b[i]; float o = -x + bo; b[i] = x + bo * 0.5f + 1e-18f;
            if (++i >= (int)b.size()) i = 0; return o;
        }
    };
    Comb cl[8], cr[8]; AP al[4], ar[4];
public:
    float room = 0.84f, damp = 0.25f, width = 1.f;
    Reverb() {
        static const int ct[8] = {1215, 1293, 1390, 1475, 1548, 1622, 1695, 1760};
        static const int at[4] = {605, 480, 371, 245};
        for (int i = 0; i < 8; i++) { cl[i].init(ct[i]); cr[i].init(ct[i] + 23); }
        for (int i = 0; i < 4; i++) { al[i].init(at[i]); ar[i].init(at[i] + 23); }
    }
    void reset() {
        for (int i = 0; i < 8; i++) { cl[i].init((int)cl[i].b.size()); cr[i].init((int)cr[i].b.size()); }
        for (int i = 0; i < 4; i++) { al[i].init((int)al[i].b.size()); ar[i].init((int)ar[i].b.size()); }
    }
    inline void proc(float inL, float inR, float& oL, float& oR) {
        float in = (inL + inR) * 0.015f, sl = 0, sr = 0;
        for (int i = 0; i < 8; i++) { sl += cl[i].proc(in, room, damp); sr += cr[i].proc(in, room, damp); }
        for (int i = 0; i < 4; i++) { sl = al[i].proc(sl); sr = ar[i].proc(sr); }
        float w1 = 0.5f + 0.5f * width, w2 = 0.5f - 0.5f * width;
        oL = (sl * w1 + sr * w2) * 3.f; oR = (sr * w1 + sl * w2) * 3.f;
    }
};

// ---------------- Ping-Pong Delay с синхронизацией по долям ----------------
class PingPong {
    std::vector<float> bl, br; int w = 0; float dsm = SR * 0.25f, lpL = 0, lpR = 0;
    int N;
public:
    PingPong() : N(SR * 4) { bl.assign(N, 0.f); br.assign(N, 0.f); }
    void reset() { std::fill(bl.begin(), bl.end(), 0.f); std::fill(br.begin(), br.end(), 0.f); lpL = lpR = 0; }
    inline float rd(const std::vector<float>& b, float d) const {
        float p = (float)w - d; while (p < 0) p += N;
        int i0 = (int)p; float f = p - i0; int i1 = i0 + 1; if (i1 >= N) i1 = 0;
        return b[i0] * (1.f - f) + b[i1] * f;
    }
    inline void proc(float inL, float inR, float timeSamples, float fb, float tone, float pp, float& oL, float& oR) {
        timeSamples = clampf(timeSamples, 64.f, (float)(N - 4));
        dsm += (timeSamples - dsm) * 0.0008f;
        float rl = rd(bl, dsm), rr = rd(br, dsm);
        lpL += (rl - lpL) * tone + 1e-18f; lpR += (rr - lpR) * tone + 1e-18f;
        float mono = (inL + inR) * 0.5f;
        bl[w] = (pp * mono + (1.f - pp) * inL) + (pp * lpR + (1.f - pp) * lpL) * fb;
        br[w] = ((1.f - pp) * inR) + (pp * lpL + (1.f - pp) * lpR) * fb;
        if (++w >= N) w = 0;
        oL = rl; oR = rr;
    }
};

// ---------------- Brickwall Lookahead Limiter ----------------
class Limiter {
    static constexpr int LA = 96;  // 2 мс lookahead
    float dl[LA] = {0}, dr[LA] = {0}, gi[LA], gm[LA];
    int w = 0; float sum = 0, rel = 1.f;
public:
    float ceiling = 0.98f, release = 0.0002f;
    Limiter() { for (int i = 0; i < LA; i++) { gi[i] = 1.f; gm[i] = 1.f; } sum = (float)LA; }
    void reset() { std::memset(dl, 0, sizeof dl); std::memset(dr, 0, sizeof dr); for (int i = 0; i < LA; i++) { gi[i] = 1.f; gm[i] = 1.f; } sum = (float)LA; rel = 1.f; w = 0; }
    inline void proc(float& l, float& r) {
        float pk = std::max(std::fabs(l), std::fabs(r));
        float g = pk > ceiling ? ceiling / pk : 1.f;
        dl[w] = l; dr[w] = r; gi[w] = g;
        float mn = 1.f; for (int i = 0; i < LA; i++) mn = std::min(mn, gi[i]);
        sum += mn - gm[w]; gm[w] = mn;
        float avg = sum * (1.f / LA);
        if (avg < rel) rel = avg; else rel += (1.f - rel) * release;
        float gg = std::min(avg, rel);
        int rp = w + 1; if (rp >= LA) rp = 0;
        l = dl[rp] * gg; r = dr[rp] * gg;
        if (++w >= LA) w = 0;
    }
};

}  // namespace mdaw
''',
    'app/src/main/cpp/Demo.cpp': '''// Demo.cpp - встроенный демо-сет (175 BPM, F minor, Neurofunk / DnB по референсу)
#include "Engine.h"

namespace mdaw {

namespace {
using V = std::vector<float>;
constexpr double DEMO_BPM = 175.0;
constexpr double SPB = 60.0 / DEMO_BPM;
constexpr int LOOP8 = (int)(8.0 * SPB * SR);
constexpr int LOOP16 = (int)(16.0 * SPB * SR);

inline void addAt(V& b, long long i, float x) {
    if (b.empty()) return;
    long long n = (long long)b.size();
    b[(size_t)(((i % n) + n) % n)] += x;
}
inline int beatFr(double beats) { return (int)std::lround(beats * SPB * SR); }

void kick(V& b, double at, float a) {
    int st = beatFr(at); float ph = 0;
    for (int i = 0; i < SR / 3; i++) {
        float t = (float)i / SR, f = 52.f + 165.f * std::exp(-t * 42.f); ph += f / SR;
        float click = (i < 90) ? 0.35f * (1.f - i / 90.f) : 0.f;
        addAt(b, st + i, (std::tanh(std::sin(TWO_PI_F * ph) * 1.4f) * std::exp(-t * 9.5f) * 0.95f + click) * a);
    }
}

void snare(V& b, double at, float a, Rng& r) {
    int st = beatFr(at); float lp = 0, ph = 0; Biquad bp; bp.set(BQ_BP, 1800.f, 1.4f);
    for (int i = 0; i < SR / 4; i++) {
        float t = (float)i / SR, n = r.next(); lp += (n - lp) * 0.6f; ph += (210.f + 90.f * std::exp(-t * 35.f)) / SR;
        float body = std::sin(TWO_PI_F * ph) * std::exp(-t * 24.f) * 0.65f;
        float snap = bp.proc(n - lp) * std::exp(-t * 18.f) * 0.9f;
        addAt(b, st + i, std::tanh((body + snap) * 1.3f) * a);
    }
}

void hat(V& b, double at, float a, float dec, Rng& r) {
    int st = beatFr(at); float prev = 0;
    int n = (int)(dec * 6.f * SR);
    for (int i = 0; i < n; i++) {
        float t = (float)i / SR, x = r.next(), y = x - prev; prev = x;
        addAt(b, st + i, y * std::exp(-t / dec) * a * 0.48f);
    }
}

void metallicFx(V& b, double at, double lenB, float a, Rng& r) {
    int st = beatFr(at), n = beatFr(lenB); Biquad bp1, bp2;
    for (int i = 0; i < n; i++) {
        float t = (float)i / SR, prog = (float)i / std::max(1, n);
        if ((i & 31) == 0) {
            float f = 600.f + prog * 3400.f + 400.f * std::sin(t * 28.f);
            bp1.set(BQ_BP, f, 6.f); bp2.set(BQ_BP, f * 1.49f, 5.f);
        }
        float nz = r.next();
        float s = (bp1.proc(nz) + bp2.proc(nz) * 0.7f) * (0.2f + 0.8f * prog * prog);
        addAt(b, st + i, std::tanh(s * 2.f) * a * 0.35f);
    }
}

void reeseBass(V& b, double at, double lenB, int midi, float cutBase, float cutEnv, float a) {
    int st = beatFr(at), n = beatFr(lenB);
    float hz = midiToHz((float)midi), ph1 = 0, ph2 = 0, ph3 = 0, subPh = 0;
    Biquad f1, f2;
    for (int i = 0; i < n + 1500; i++) {
        float t = (float)i / SR, dt = hz / SR;
        ph1 += dt; if (ph1 >= 1.f) ph1 -= 1.f;
        ph2 += dt * 1.007f; if (ph2 >= 1.f) ph2 -= 1.f;
        ph3 += dt * 0.993f; if (ph3 >= 1.f) ph3 -= 1.f;
        subPh += dt * 0.5f; if (subPh >= 1.f) subPh -= 1.f;
        if ((i & 15) == 0) {
            float lfo = 0.5f + 0.5f * std::sin(TWO_PI_F * t * 5.8f);
            float cut = cutBase + cutEnv * (0.4f * std::exp(-t * 6.f) + 0.6f * lfo);
            f1.set(BQ_LP, cut, 4.2f); f2.coefs(f1);
        }
        float saw = (2.f * ph1 - 1.f - polyBlep(ph1, dt)) * 0.4f
                  + (2.f * ph2 - 1.f - polyBlep(ph2, dt * 1.007f)) * 0.3f
                  + (2.f * ph3 - 1.f - polyBlep(ph3, dt * 0.993f)) * 0.3f;
        float mid = f2.proc(f1.proc(std::tanh(saw * 2.4f)));
        float sub = std::sin(TWO_PI_F * subPh) * 0.55f;
        float env = i < n ? std::min(1.f, t / 0.005f) : std::exp(-(float)(i - n) / 400.f);
        addAt(b, st + i, (mid * 0.7f + sub) * env * a);
    }
}
void darkPad(V& l, V& r, double at, double lenB, const int* notes, int cnt, float cut, float a) {
    int st = beatFr(at), n = beatFr(lenB);
    for (int k = 0; k < cnt; k++) for (int d = 0; d < 3; d++) {
        float hz = midiToHz((float)notes[k]) * std::pow(2.f, (d - 1) * 11.f / 1200.f);
        float ph = (float)(k * 0.27 + d * 0.19); Biquad f; f.set(BQ_LP, cut, 1.1f);
        float pan = (d - 1) * 0.7f;
        for (int i = 0; i < n + SR / 3; i++) {
            float t = (float)i / SR; ph += hz / SR; if (ph >= 1.f) ph -= 1.f;
            float env = std::min(1.f, t / 0.35f) * (i < n ? 1.f : std::exp(-(float)(i - n) / 6000.f));
            float s = f.proc(2.f * ph - 1.f) * env * a;
            addAt(l, st + i, s * (1.f - 0.5f * pan) * 0.5f);
            addAt(r, st + i, s * (1.f + 0.5f * pan) * 0.5f);
        }
    }
}

void norm(V& v, float peak) {
    float m = 1e-6f; for (float x : v) m = std::max(m, std::fabs(x));
    for (float& x : v) x *= peak / m;
}

void putAudio(Engine& e, int t, int s, const V* l, const V* r, float lenBeats) {
    int n = (int)l->size(); std::vector<float> il((size_t)n * 2);
    for (int i = 0; i < n; i++) { il[(size_t)i * 2] = (*l)[i]; il[(size_t)i * 2 + 1] = r ? (*r)[i] : (*l)[i]; }
    e.setClipAudio(t, s, il.data(), n, 2, SR, lenBeats / 4.f);
}
void notes(Engine& e, int t, int s, const std::vector<float>& d, float len) {
    e.setClipNotes(t, s, d.data(), (int)d.size() / 4, len);
}
}  // namespace

void Engine::buildDemo() {
    Rng r; r.seed(175);
    cmd(OP_TRK_CREATE, 7, TT_GROUP, -1, 0, 0);
    for (int t = 0; t < 4; t++) cmd(OP_TRK_CREATE, t, TT_AUDIO, (t < 2) ? 7 : -1, 0, 0);
    for (int t = 4; t < 7; t++) cmd(OP_TRK_CREATE, t, TT_INST, -1, 0, 0);

    // 3 сцены в F minor (175 BPM): 0 = Intro / Metallic, 1 = Build / Break, 2 = Neurofunk Drop
    for (int s = 0; s < 3; s++) {
        V d(LOOP8, 0.f), h(LOOP8, 0.f), b(LOOP8, 0.f);
        if (s == 0) {
            metallicFx(d, 0.0, 8.0, 0.8f, r);
            kick(d, 0.0, 0.7f); kick(d, 4.0, 0.7f);
        } else if (s == 1) {
            for (int bar = 0; bar < 2; bar++) {
                double o = bar * 4.0;
                kick(d, o + 0.0, 0.9f); kick(d, o + 2.5, 0.85f);
                snare(d, o + 1.0, 0.85f, r); snare(d, o + 3.0, 0.85f, r);
            }
            metallicFx(d, 4.0, 4.0, 1.0f, r);
            for (int q = 0; q < 8; q++) snare(d, 6.0 + q * 0.25, 0.45f + 0.07f * q, r);
        } else {
            for (int bar = 0; bar < 2; bar++) {
                double o = bar * 4.0;
                kick(d, o + 0.0, 1.0f); kick(d, o + 2.5, 0.95f);
                if (bar == 1) kick(d, o + 3.75, 0.65f);
                snare(d, o + 1.0, 1.0f, r); snare(d, o + 3.0, 1.0f, r);
                snare(d, o + 1.75, 0.35f, r); snare(d, o + 2.25, 0.4f, r);
            }
        }
        norm(d, 0.88f); putAudio(*this, 0, s, &d, nullptr, 8);

        for (int k = 0; k < 32; k++) {
            double at = k * 0.25;
            if (s == 0 && k % 2 == 0) hat(h, at, 0.45f, 0.015f, r);
            else if (s >= 1) {
                float vel = (k % 4 == 0) ? 0.85f : (k % 2 == 0 ? 0.6f : 0.35f);
                hat(h, at, vel, (k % 8 == 6) ? 0.06f : 0.014f, r);
            }
        }
        norm(h, 0.55f); putAudio(*this, 1, s, &h, nullptr, 8);

        if (s == 0) {
            reeseBass(b, 0.0, 7.5, 29, 140.f, 450.f, 0.75f);
        } else if (s == 1) {
            reeseBass(b, 0.0, 3.5, 29, 220.f, 900.f, 0.8f);
            reeseBass(b, 4.0, 3.5, 32, 260.f, 1100.f, 0.85f);
        } else {
            reeseBass(b, 0.0, 1.75, 29, 320.f, 1800.f, 0.9f);
            reeseBass(b, 2.0, 1.25, 32, 380.f, 2100.f, 0.9f);
            reeseBass(b, 3.25, 0.75, 34, 420.f, 2200.f, 0.85f);
            reeseBass(b, 4.0, 1.75, 29, 340.f, 1900.f, 0.9f);
            reeseBass(b, 6.0, 1.0, 37, 450.f, 2400.f, 0.9f);
            reeseBass(b, 7.0, 0.85, 36, 400.f, 2000.f, 0.85f);
        }
        norm(b, 0.85f); putAudio(*this, 2, s, &b, nullptr, 8);

        V pl(LOOP16, 0.f), pr(LOOP16, 0.f);
        static const int ch[4][3] = {{53, 56, 60}, {49, 53, 56}, {56, 60, 63}, {51, 55, 58}};
        for (int c = 0; c < 4; c++) {
            int nn[3]; for (int k = 0; k < 3; k++) nn[k] = ch[c][k] + (s == 2 ? 12 : 0);
            darkPad(pl, pr, c * 4.0, 4.0, nn, 3, 650.f + 750.f * s, 0.28f);
        }
        norm(pl, 0.65f); norm(pr, 0.65f); putAudio(*this, 3, s, &pl, &pr, 16);
    }

    // MIDI-клипы в F minor
    { std::vector<float> n0, n1, n2;
      for (int k = 0; k < 8; k++) n0.insert(n0.end(), {k * 2.0f, 1.5f, 29.f, 105.f});
      for (int k = 0; k < 16; k++) { int p = (k % 4 == 2) ? 32 : 29; n1.insert(n1.end(), {k * 1.0f, 0.75f, (float)p, 110.f}); }
      static const int bassSeq[8] = {29, 29, 32, 34, 29, 36, 37, 39};
      for (int k = 0; k < 32; k++) n2.insert(n2.end(), {k * 0.5f, 0.4f, (float)bassSeq[k % 8], k % 2 == 0 ? 120.f : 90.f});
      notes(*this, 4, 0, n0, 16); notes(*this, 4, 1, n1, 16); notes(*this, 4, 2, n2, 16); }

    { std::vector<float> a, b, c;
      for (int k = 0; k < 16; k++) if (k % 4 == 0) a.insert(a.end(), {k * 1.0f, 0.25f, 36.f, 110.f});
      for (int bar = 0; bar < 4; bar++) {
          float o = bar * 4.0f;
          b.insert(b.end(), {o + 0.0f, 0.25f, 36.f, 120.f}); b.insert(b.end(), {o + 2.5f, 0.25f, 36.f, 115.f});
          b.insert(b.end(), {o + 1.0f, 0.25f, 38.f, 115.f}); b.insert(b.end(), {o + 3.0f, 0.25f, 38.f, 115.f});
      }
      for (int bar = 0; bar < 4; bar++) {
          float o = bar * 4.0f;
          c.insert(c.end(), {o + 0.0f, 0.25f, 36.f, 125.f}); c.insert(c.end(), {o + 2.5f, 0.25f, 36.f, 120.f});
          c.insert(c.end(), {o + 1.0f, 0.25f, 38.f, 120.f}); c.insert(c.end(), {o + 3.0f, 0.25f, 38.f, 120.f});
          for (int q = 0; q < 8; q++) c.insert(c.end(), {o + q * 0.5f, 0.12f, 42.f, q % 2 == 0 ? 105.f : 70.f});
      }
      notes(*this, 5, 0, a, 16); notes(*this, 5, 1, b, 16); notes(*this, 5, 2, c, 16); }

    { static const int ch[4][4] = {{53, 56, 60, 65}, {49, 53, 56, 61}, {56, 60, 63, 68}, {51, 55, 58, 63}};
      for (int s = 0; s < 3; s++) {
          std::vector<float> a;
          for (int k = 0; k < 64; k++) {
              int c = k / 16, i = (s == 0) ? (k % 4) : ((k % 8 < 4) ? k % 4 : 3 - k % 4);
              a.insert(a.end(), {k * 0.25f, 0.2f, (float)(ch[c][i] + (s == 2 ? 12 : 0)), k % 4 == 0 ? 105.f : 80.f});
          }
          notes(*this, 6, s, a, 16);
      }
    }

    setInstrument(4, 1); setInstrument(5, 4); setInstrument(6, 3);
    cmd(OP_INST_SET, 4, 7, 0, 0.45f, 0); cmd(OP_INST_SET, 4, 15, 0, 0.8f, 0);
    cmd(OP_INST_SET, 6, 15, 0, 0.6f, 0);
    setEffect(7, 0, 1); setEffect(7, 1, 3); cmd(OP_FX_SET, 7, 1, 0, 0.22f, 0); cmd(OP_FX_SET, 7, 1, 4, 0.45f, 0);
    setEffect(2, 0, 0); cmd(OP_FX_SET, 2, 0, 0, 0.65f, 0);
    cmd(OP_MOD_SET, 2, 0, 0, 1, 0); cmd(OP_MOD_SET, 2, 0, 1, 0.35f, 0); cmd(OP_MOD_SET, 2, 0, 3, 1, 0);
    cmd(OP_ROUTE_SET, 2, 0, 0 | (6 << 2) | (0 << 5) | (0 << 7), 0.32f, 0);
    setEffect(3, 0, 5); setEffect(3, 1, 12); cmd(OP_FX_SET, 3, 1, 1, 0.4f, 0);
    cmd(OP_TRK_SET, 3, 2, 0, 0.4f, 0); cmd(OP_TRK_SET, 1, 3, 0, 0.25f, 0); cmd(OP_TRK_SET, 6, 3, 0, 0.3f, 0);
    cmd(OP_TRK_SET, 3, 0, 0, 0.7f, 0); cmd(OP_TRK_SET, 4, 0, 0, 0.75f, 0); cmd(OP_TRK_SET, 6, 0, 0, 0.7f, 0); cmd(OP_TRK_SET, 5, 0, 0, 0.85f, 0);
    cmd(OP_BPM, 0, 0, 0, 175.f, 0);
    sceneCount = 5;
    cmd(OP_CLIP_SET, 1, 0, 9, (float)ACT_NEXT, 0); cmd(OP_CLIP_SET, 1, 0, 12, 2.f, 0);
    cmd(OP_CLIP_SET, 3, 0, 7, (float)LG_SYNCED, 0);
}

}  // namespace mdaw
''',
    'app/src/main/cpp/Effects.h': '''// Effects.h - аудио-эффекты трека. Все параметры нормализованы 0..1 (p) + модуляция (m).
#pragma once
#include "DSP.h"

namespace mdaw {

struct FxCtx { double bpm; double beat; };

constexpr int FX_COUNT = 17;
static const float LFO_BEATS[8] = {16, 8, 4, 2, 1, 0.5f, 0.25f, 0.125f};
static const float DLY_BEATS[7] = {0.25f, 0.5f, 0.75f, 1.f, 1.5f, 2.f, 4.f};
inline int pick(float v, int n) { int i = (int)(v * n); return i >= n ? n - 1 : (i < 0 ? 0 : i); }

struct Effect {
    float p[8], m[8];
    int type = 0;
    Effect() { for (int i = 0; i < 8; i++) { p[i] = 0.5f; m[i] = 0.f; } }
    virtual ~Effect() {}
    virtual void process(float* l, float* r, int n, const FxCtx& c) = 0;
    virtual void reset() {}
    inline float v(int i) const { return clampf(p[i] + m[i], 0.f, 1.f); }
};

// 0 Filter: cutoff, reso, mode(LP/HP/BP/Notch), lfoAmt, lfoRate, drive, mix
struct FxFilter : Effect {
    Biquad f[2];
    FxFilter() { p[0] = 0.7f; p[1] = 0.2f; p[2] = 0.f; p[3] = 0.f; p[4] = 0.4f; p[5] = 0.f; p[6] = 1.f; }
    void reset() override { f[0].reset(); f[1].reset(); }
    void process(float* l, float* r, int n, const FxCtx& c) override {
        float lfo = std::sin(TWO_PI_F * (float)std::fmod(c.beat / LFO_BEATS[pick(v(4), 8)], 1.0));
        float cut = expMap(clampf(v(0) + v(3) * lfo * 0.5f, 0.f, 1.f), 25.f, 18000.f);
        static const int mt[4] = {BQ_LP, BQ_HP, BQ_BP, BQ_NOTCH};
        float q = 0.6f + v(1) * v(1) * 14.f;
        for (int i = 0; i < 2; i++) f[i].set(mt[pick(v(2), 4)], cut, q);
        float dg = 1.f + v(5) * 8.f, mix = v(6);
        for (int i = 0; i < n; i++) {
            float xl = l[i], xr = r[i];
            float yl = f[0].proc(v(5) > 0.01f ? softClip(xl * dg) : xl);
            float yr = f[1].proc(v(5) > 0.01f ? softClip(xr * dg) : xr);
            l[i] = xl + (yl - xl) * mix; r[i] = xr + (yr - xr) * mix;
        }
    }
};

// 1 Compressor: thresh, ratio, attack, release, makeup, mix
struct FxComp : Effect {
    float env = 0;
    FxComp() { p[0] = 0.6f; p[1] = 0.3f; p[2] = 0.3f; p[3] = 0.4f; p[4] = 0.2f; p[5] = 1.f; }
    void reset() override { env = 0; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float th = -60.f + v(0) * 60.f, ratio = 1.f + v(1) * v(1) * 19.f;
        float at = std::exp(-1.f / (expMap(v(2), 0.1f, 100.f) * 0.001f * SR));
        float rl = std::exp(-1.f / (expMap(v(3), 10.f, 1000.f) * 0.001f * SR));
        float mk = dbToLin(v(4) * 24.f), mix = v(5);
        for (int i = 0; i < n; i++) {
            float lv = std::max(std::fabs(l[i]), std::fabs(r[i]));
            env = lv > env ? at * env + (1.f - at) * lv : rl * env + (1.f - rl) * lv;
            float db = linToDb(env), over = db - th, gr = 0.f;
            if (over > 3.f) gr = over * (1.f - 1.f / ratio);
            else if (over > -3.f) { float k = (over + 3.f); gr = (k * k / 12.f) * (1.f - 1.f / ratio); }
            float g = dbToLin(-gr) * mk;
            l[i] = l[i] + (l[i] * g - l[i]) * mix; r[i] = r[i] + (r[i] * g - r[i]) * mix;
        }
    }
};

// 2 EQ: lowGain, midGain, midFreq, midQ, highGain, lowCut
struct FxEq : Effect {
    Biquad lo[2], mid[2], hi[2], hp[2];
    FxEq() { p[0] = 0.5f; p[1] = 0.5f; p[2] = 0.5f; p[3] = 0.4f; p[4] = 0.5f; p[5] = 0.f; }
    void reset() override { for (int i = 0; i < 2; i++) { lo[i].reset(); mid[i].reset(); hi[i].reset(); hp[i].reset(); } }
    void process(float* l, float* r, int n, const FxCtx&) override {
        bool hpOn = v(5) > 0.01f;
        for (int i = 0; i < 2; i++) {
            lo[i].set(BQ_LSHELF, 120.f, 0.7f, (v(0) - 0.5f) * 30.f);
            mid[i].set(BQ_PEAK, expMap(v(2), 200.f, 8000.f), 0.3f + v(3) * 4.f, (v(1) - 0.5f) * 30.f);
            hi[i].set(BQ_HSHELF, 6000.f, 0.7f, (v(4) - 0.5f) * 30.f);
            hp[i].set(BQ_HP, expMap(v(5), 20.f, 500.f), 0.707f);
        }
        for (int i = 0; i < n; i++) {
            float a = hi[0].proc(mid[0].proc(lo[0].proc(l[i]))), b = hi[1].proc(mid[1].proc(lo[1].proc(r[i])));
            if (hpOn) { a = hp[0].proc(a); b = hp[1].proc(b); }
            l[i] = a; r[i] = b;
        }
    }
};

// 3 Saturator: drive, type(soft/hard/fold/tube), tone, output, mix
struct FxSat : Effect {
    Biquad lp[2];
    FxSat() { p[0] = 0.3f; p[1] = 0.f; p[2] = 0.8f; p[3] = 0.6f; p[4] = 1.f; }
    void reset() override { lp[0].reset(); lp[1].reset(); }
    inline float shape(float x, int t) {
        switch (t) {
            case 0: return std::tanh(x);
            case 1: return clampf(x, -1.f, 1.f);
            case 2: { float y = x; for (int k = 0; k < 3 && std::fabs(y) > 1.f; k++) y = y > 1.f ? 2.f - y : (y < -1.f ? -2.f - y : y); return y; }
            default: return std::tanh(x + 0.3f) - 0.2913f;
        }
    }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float dg = dbToLin(v(0) * 30.f), out = dbToLin((v(3) - 0.6f) * 24.f), mix = v(4);
        int t = pick(v(1), 4);
        for (int i = 0; i < 2; i++) lp[i].set(BQ_LP, expMap(v(2), 800.f, 20000.f), 0.707f);
        for (int i = 0; i < n; i++) {
            float a = lp[0].proc(shape(l[i] * dg, t)) * out, b = lp[1].proc(shape(r[i] * dg, t)) * out;
            l[i] += (a - l[i]) * mix; r[i] += (b - r[i]) * mix;
        }
    }
};

// 4 Bitcrush: bits, downsample, mix
struct FxCrush : Effect {
    float hl = 0, hr = 0; int cnt = 0;
    FxCrush() { p[0] = 0.4f; p[1] = 0.2f; p[2] = 1.f; }
    void reset() override { hl = hr = 0; cnt = 0; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        int bits = 16 - (int)(v(0) * 14.f), hold = 1 + (int)(v(1) * 31.f);
        float q = std::pow(2.f, (float)bits - 1.f), mix = v(2);
        for (int i = 0; i < n; i++) {
            if (cnt <= 0) { hl = std::round(l[i] * q) / q; hr = std::round(r[i] * q) / q; cnt = hold; }
            cnt--;
            l[i] += (hl - l[i]) * mix; r[i] += (hr - r[i]) * mix;
        }
    }
};

struct ModDelayLine {
    float b[4096]; int w = 0;
    ModDelayLine() { std::memset(b, 0, sizeof b); }
    inline void push(float x) { b[w] = x; w = (w + 1) & 4095; }
    inline float read(float d) const {
        float pf = (float)w - d; while (pf < 0) pf += 4096.f;
        int i0 = (int)pf & 4095, i1 = (i0 + 1) & 4095; float f = pf - std::floor(pf);
        return b[i0] * (1.f - f) + b[i1] * f;
    }
};

// 5 Chorus & 7 Flanger
struct FxChorus : Effect {
    ModDelayLine d[2]; float ph = 0, fbL = 0, fbR = 0; bool flanger;
    explicit FxChorus(bool fl) : flanger(fl) {
        if (fl) { p[0] = 0.2f; p[1] = 0.6f; p[2] = 0.6f; p[3] = 0.5f; } else { p[0] = 0.3f; p[1] = 0.5f; p[2] = 0.4f; p[3] = 0.5f; }
    }
    void reset() override { d[0] = ModDelayLine(); d[1] = ModDelayLine(); fbL = fbR = 0; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float rate = expMap(v(0), 0.05f, 6.f) / SR, mix = v(3);
        float base = flanger ? 0.002f * SR : (0.008f + v(2) * 0.02f) * SR;
        float depth = flanger ? 0.0018f * SR * v(1) : 0.006f * SR * v(1);
        float fb = flanger ? (v(2) - 0.5f) * 1.8f : 0.f;
        for (int i = 0; i < n; i++) {
            ph += rate; if (ph >= 1.f) ph -= 1.f;
            float la = std::sin(TWO_PI_F * ph), lb = std::sin(TWO_PI_F * (ph + 0.25f));
            d[0].push(l[i] + fbL * fb); d[1].push(r[i] + fbR * fb);
            float wl = d[0].read(base + depth * la), wr = d[1].read(base + depth * lb);
            fbL = wl; fbR = wr;
            l[i] += (wl - l[i]) * mix * (flanger ? 0.7f : 1.f);
            r[i] += (wr - r[i]) * mix * (flanger ? 0.7f : 1.f);
        }
    }
};
// 6 Phaser: rate, depth, feedback, center, mix
struct FxPhaser : Effect {
    float zl[6] = {0}, zr[6] = {0}, ph = 0, fbl = 0, fbr = 0;
    FxPhaser() { p[0] = 0.3f; p[1] = 0.6f; p[2] = 0.4f; p[3] = 0.5f; p[4] = 0.5f; }
    void reset() override { std::fill(zl, zl + 6, 0.f); std::fill(zr, zr + 6, 0.f); fbl = fbr = 0; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float rate = expMap(v(0), 0.05f, 8.f) / SR, mix = v(4), fb = v(2) * 0.9f;
        for (int i = 0; i < n; i++) {
            ph += rate; if (ph >= 1.f) ph -= 1.f;
            float lfo = 0.5f + 0.5f * std::sin(TWO_PI_F * ph);
            float fc = expMap(clampf(v(3) * 0.8f + lfo * v(1) * 0.5f, 0.f, 1.f), 150.f, 6000.f);
            float t = std::tan(PI_F * fc / SR), a = (t - 1.f) / (t + 1.f);
            float xl = l[i] + fbl * fb, xr = r[i] + fbr * fb, yl = xl, yr = xr;
            for (int s = 0; s < 6; s++) {
                float o = a * yl + zl[s]; zl[s] = yl - a * o; yl = o;
                float o2 = a * yr + zr[s]; zr[s] = yr - a * o2; yr = o2;
            }
            fbl = yl; fbr = yr;
            l[i] += (0.5f * (l[i] + yl) - l[i]) * mix * 2.f; r[i] += (0.5f * (r[i] + yr) - r[i]) * mix * 2.f;
        }
    }
};

// 8 Delay: division, feedback, tone, pingpong, mix
struct FxDelay : Effect {
    PingPong pp;
    FxDelay() { p[0] = 0.5f; p[1] = 0.4f; p[2] = 0.6f; p[3] = 1.f; p[4] = 0.35f; }
    void reset() override { pp.reset(); }
    void process(float* l, float* r, int n, const FxCtx& c) override {
        float t = DLY_BEATS[pick(v(0), 7)] * (float)(60.0 * SR / c.bpm);
        float fb = v(1) * 0.92f, tone = 0.05f + v(2) * 0.9f, mix = v(4);
        for (int i = 0; i < n; i++) {
            float a, b; pp.proc(l[i], r[i], t, fb, tone, v(3), a, b);
            l[i] += a * mix; r[i] += b * mix;
        }
    }
};

// 9 Reverb: size, damp, width, mix
struct FxReverb : Effect {
    Reverb rv;
    FxReverb() { p[0] = 0.6f; p[1] = 0.4f; p[2] = 1.f; p[3] = 0.3f; }
    void reset() override { rv.reset(); }
    void process(float* l, float* r, int n, const FxCtx&) override {
        rv.room = 0.6f + v(0) * 0.38f; rv.damp = v(1) * 0.8f; rv.width = v(2);
        float mix = v(3);
        for (int i = 0; i < n; i++) { float a, b; rv.proc(l[i], r[i], a, b); l[i] += a * mix; r[i] += b * mix; }
    }
};

// 10 Tremolo/AutoPan: rate, depth, mode, shape
struct FxTrem : Effect {
    FxTrem() { p[0] = 0.5f; p[1] = 0.6f; p[2] = 0.f; p[3] = 0.f; }
    void process(float* l, float* r, int n, const FxCtx& c) override {
        double cyc = c.beat / LFO_BEATS[pick(v(0), 8)], fpb = 60.0 * SR / c.bpm, inc = 1.0 / (LFO_BEATS[pick(v(0), 8)] * fpb);
        int shp = pick(v(3), 3); bool pan = v(2) > 0.5f; float d = v(1);
        for (int i = 0; i < n; i++) {
            float ph = (float)std::fmod(cyc + inc * i, 1.0), lf;
            if (shp == 0) lf = std::sin(TWO_PI_F * ph);
            else if (shp == 1) lf = 1.f - 4.f * std::fabs(ph - 0.5f);
            else lf = ph < 0.5f ? 1.f : -1.f;
            if (pan) { float gl = 1.f - d * std::max(0.f, lf), gr = 1.f + d * std::min(0.f, lf); l[i] *= gl; r[i] *= gr; }
            else { float g = 1.f - d * (0.5f - 0.5f * lf); l[i] *= g; r[i] *= g; }
        }
    }
};

// 11 Gate: thresh, release, floor
struct FxGate : Effect {
    float env = 0, g = 0;
    FxGate() { p[0] = 0.3f; p[1] = 0.3f; p[2] = 0.f; }
    void reset() override { env = 0; g = 0; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float th = dbToLin(-70.f + v(0) * 70.f), fl = v(2) < 0.01f ? 0.f : dbToLin(-80.f + v(2) * 80.f);
        float rl = std::exp(-1.f / (expMap(v(1), 5.f, 500.f) * 0.001f * SR));
        for (int i = 0; i < n; i++) {
            float lv = std::max(std::fabs(l[i]), std::fabs(r[i]));
            env = lv > env ? lv : env * 0.9995f;
            float tgt = env > th ? 1.f : fl;
            g = tgt > g ? g + (tgt - g) * 0.05f : tgt + (g - tgt) * rl;
            l[i] *= g; r[i] *= g;
        }
    }
};

// 12 Pump (темпо-синхронное «сайдчейн»-приглушение): rate, depth, curve, offset
struct FxPump : Effect {
    FxPump() { p[0] = 0.5f; p[1] = 0.7f; p[2] = 0.4f; p[3] = 0.f; }
    void process(float* l, float* r, int n, const FxCtx& c) override {
        double per = LFO_BEATS[pick(v(0), 8)], fpb = 60.0 * SR / c.bpm, inc = 1.0 / (per * fpb);
        double ph0 = c.beat / per + v(3);
        float d = v(1), k = 1.f + v(2) * 5.f;
        for (int i = 0; i < n; i++) {
            float ph = (float)std::fmod(ph0 + inc * i, 1.0);
            float g = 1.f - d * std::pow(1.f - ph, k);
            l[i] *= g; r[i] *= g;
        }
    }
};

// 13 Utility: gain, width, pan, mono
struct FxUtil : Effect {
    FxUtil() { p[0] = 0.667f; p[1] = 0.5f; p[2] = 0.5f; p[3] = 0.f; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float g = dbToLin(-24.f + v(0) * 36.f), w = v(1) * 2.f, pn = v(2) * 2.f - 1.f;
        float gl = pn > 0 ? 1.f - pn : 1.f, gr = pn < 0 ? 1.f + pn : 1.f; bool mono = v(3) > 0.5f;
        for (int i = 0; i < n; i++) {
            float mid = (l[i] + r[i]) * 0.5f, side = (l[i] - r[i]) * 0.5f * w;
            if (mono) side = 0;
            l[i] = (mid + side) * g * gl; r[i] = (mid - side) * g * gr;
        }
    }
};

// 14 Stutter: grid, chance, interval, mix
struct FxStutter : Effect {
    std::vector<float> bl, br; int w = 0, N, rp = 0, sliceLen = 0; bool act = false; long long lastIdx = -1; Rng rng;
    FxStutter() : N(SR * 4) { bl.assign(N, 0.f); br.assign(N, 0.f); p[0] = 0.5f; p[1] = 0.5f; p[2] = 0.3f; p[3] = 1.f; }
    void reset() override { std::fill(bl.begin(), bl.end(), 0.f); std::fill(br.begin(), br.end(), 0.f); act = false; lastIdx = -1; rng.seed(77); }
    void process(float* l, float* r, int n, const FxCtx& c) override {
        static const float G[4] = {1.f, 0.5f, 0.25f, 0.125f}, IV[4] = {1.f, 2.f, 4.f, 8.f};
        double fpb = 60.0 * SR / c.bpm, iv = IV[pick(v(2), 4)];
        long long idx = (long long)std::floor(c.beat / iv);
        if (idx != lastIdx) {
            lastIdx = idx; act = rng.uni() < v(1);
            if (act) { sliceLen = std::max(32, (int)(G[pick(v(0), 4)] * fpb)); rp = 0; }
        }
        float mix = v(3);
        for (int i = 0; i < n; i++) {
            float il = l[i], ir = r[i];
            bl[w] = il; br[w] = ir;
            if (act) {
                int pos = (w - sliceLen + rp + N) % N; if (++rp >= sliceLen) rp = 0;
                l[i] = il + (bl[pos] - il) * mix; r[i] = ir + (br[pos] - ir) * mix;
            }
            if (!act) { if (++w >= N) w = 0; }
        }
    }
};

// 15 Ring mod: freq, mix
struct FxRing : Effect {
    float ph = 0;
    FxRing() { p[0] = 0.4f; p[1] = 0.5f; }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float inc = expMap(v(0), 20.f, 4000.f) / SR, mix = v(1);
        for (int i = 0; i < n; i++) {
            ph += inc; if (ph >= 1.f) ph -= 1.f;
            float s = std::sin(TWO_PI_F * ph);
            l[i] += (l[i] * s - l[i]) * mix; r[i] += (r[i] * s - r[i]) * mix;
        }
    }
};

// 16 Limiter: gain, ceiling, release
struct FxLimiter : Effect {
    Limiter lim;
    FxLimiter() { p[0] = 0.2f; p[1] = 0.9f; p[2] = 0.3f; }
    void reset() override { lim.reset(); }
    void process(float* l, float* r, int n, const FxCtx&) override {
        float g = dbToLin(v(0) * 18.f);
        lim.ceiling = dbToLin(-12.f + v(1) * 12.f);
        lim.release = 1.f / (expMap(v(2), 10.f, 1000.f) * 0.001f * SR);
        for (int i = 0; i < n; i++) { float a = l[i] * g, b = r[i] * g; lim.proc(a, b); l[i] = a; r[i] = b; }
    }
};

inline Effect* makeEffect(int type) {
    Effect* e = nullptr;
    switch (type) {
        case 0: e = new FxFilter(); break;     case 1: e = new FxComp(); break;
        case 2: e = new FxEq(); break;         case 3: e = new FxSat(); break;
        case 4: e = new FxCrush(); break;      case 5: e = new FxChorus(false); break;
        case 6: e = new FxPhaser(); break;     case 7: e = new FxChorus(true); break;
        case 8: e = new FxDelay(); break;      case 9: e = new FxReverb(); break;
        case 10: e = new FxTrem(); break;      case 11: e = new FxGate(); break;
        case 12: e = new FxPump(); break;      case 13: e = new FxUtil(); break;
        case 14: e = new FxStutter(); break;   case 15: e = new FxRing(); break;
        case 16: e = new FxLimiter(); break;
        default: return nullptr;
    }
    e->type = type;
    return e;
}

}  // namespace mdaw
''',
    'app/src/main/cpp/Engine.h': '''// Engine.h - сессионный движок: клипы, сцены, треки (до 128), группы, модуляторы, рендер/экспорт.
#pragma once
#include <functional>
#include <mutex>
#include <thread>
#include "DSP.h"
#include "Effects.h"
#include "Instruments.h"
#include "Analyzer.h"

namespace mdaw {

constexpr int MAX_TRACKS = 128, MAX_SCENES = 128, CHUNK = 64, FX_SLOTS = 4, MOD_SLOTS = 4, MOD_ROUTES = 8;
constexpr int MAX_NOTES = 512, SNAP_HDR = 16, SNAP_TRK = 8, SNAP_SIZE = SNAP_HDR + MAX_TRACKS * SNAP_TRK;
constexpr int REC_SECONDS = 32;
constexpr int IDLE_CHUNKS = 8 * 48000 / 64;

enum TrackType { TT_AUDIO = 0, TT_INST = 1, TT_GROUP = 2 };
enum LaunchMode { LM_TRIGGER = 0, LM_GATE = 1, LM_TOGGLE = 2, LM_REPEAT = 3 };
enum Legato { LG_OFF = 0, LG_CONTINUE = 1, LG_SYNCED = 2 };
enum WarpMode { WM_OFF = 0, WM_REPITCH = 1, WM_BEATS = 2, WM_TONES = 3, WM_TEXTURE = 4, WM_COMPLEX = 5 };
enum Action { ACT_NONE = 0, ACT_STOP, ACT_AGAIN, ACT_PREV, ACT_NEXT, ACT_FIRST, ACT_LAST, ACT_ANY, ACT_OTHER };
enum ReleaseAct { REL_NONE = 0, REL_STOP, REL_RETURN, REL_NEXT, REL_PREV };

enum Op {
    OP_PLAY = 1, OP_STOP, OP_BPM, OP_GLOBALQ, OP_METRO,
    OP_LAUNCH = 10, OP_RELEASE, OP_STOP_TRACK, OP_STOP_ALL, OP_LAUNCH_SCENE,
    OP_TRK_SET = 20, OP_RET_SET, OP_MASTER_SET, OP_SCENE_BPM, OP_PROJECT, OP_TRK_CREATE, OP_TRK_DELETE,
    OP_CLIP_SET = 30, OP_CLIP_CLEAR, OP_CLIP_PUT,
    OP_INST_SET = 40, OP_INST_PUT, OP_NOTE_ON, OP_NOTE_OFF, OP_ALL_OFF, OP_INST_SAMPLE, OP_MIDI_REC,
    OP_FX_PUT = 50, OP_FX_SET, OP_FX_BYPASS,
    OP_MOD_SET = 60, OP_ROUTE_SET, OP_ROUTE_CLEAR,
    OP_REC_BUF = 70,
    OP_ARR_PUT = 80, OP_ARR_ON, OP_ARR_REC, OP_SEEK, OP_WARP_MK
};

constexpr int ARR_MAX_PLACE = 1024, ARR_MAX_LANES = 128, ARR_MAX_PTS = 64;
struct ArrPlace { int track, scene; float start, len; };
struct ArrPt { float beat, value; };
struct ArrLane { int track, param, n; ArrPt pts[ARR_MAX_PTS]; };
struct Arr { int nPlace = 0, nLane = 0; ArrPlace pl[ARR_MAX_PLACE]; ArrLane lane[ARR_MAX_LANES]; };
struct ArrEv { int track, slot; float beat; };

struct NoteEv { float start, len; uint8_t pitch, vel; };
struct NoteList { std::atomic<int> count{0}; NoteEv n[MAX_NOTES]; };

struct ClipCfg {
    uint8_t type = 0;
    bool loop = true, reverse = false;
    uint8_t warpMode = WM_COMPLEX, launchMode = LM_TRIGGER, legato = LG_OFF, launchQ = 255;
    uint8_t actA = ACT_NONE, actB = ACT_NONE, chance = 100, repeats = 1, releaseAct = REL_NONE;
    uint8_t envType = 0; float envDepth = 0.5f;
    uint8_t nMk = 0; float mk[16][2] = {};
    float lenBeats = 8.f, startBeat = 0.f, srcBpm = 175.f, gainDb = 0.f, transpose = 0.f, detune = 0.f;
    SampleData* sample = nullptr;
    NoteList* notes = nullptr;
};

struct ModSlot {
    uint8_t type = 0, shape = 0, sync = 1;
    float rate = 0.5f, value = 0.5f, steps[8] = {0.f, 0.5f, 1.f, 0.5f, 0.25f, 0.75f, 0.5f, 0.1f};
    float phase = 0, out = 0, hold = 0, prevRand = 0, lastPh = 0;
    Rng rng;
};
struct Route { uint8_t src = 0, tgt = 0, slot = 0, param = 0; float amount = 0.f; };

struct Track {
    bool exists = false;
    uint8_t type = TT_AUDIO; int parent = -1, depth = 0;
    float vol = 0.85f, pan = 0.f, sendA = 0.f, sendB = 0.f;
    bool active = true, solo = false, arm = false; uint8_t xf = 1, monitor = 1, stripType = 0;
    float stripCut = 0.6f, stripRes = 0.2f, stripDrive = 0.f;
    Instrument* inst = nullptr; Effect* fx[FX_SLOTS] = {nullptr, nullptr, nullptr, nullptr};
    bool fxOn[FX_SLOTS] = {true, true, true, true};
    ModSlot mod[MOD_SLOTS]; Route route[MOD_ROUTES]; bool hadMods = false;
    SampleData* recBuf = nullptr;
    float mVol = 0, mPan = 0, mSA = 0, mSB = 0, mCut = 0;
};

struct Grain { double pos = 0; int age = 0, len = 1; bool on = false; };

struct TrackRT {
    int playing = -1, queued = -1, prev = -1;
    bool qAlt = false, qRec = false, qNow = false, held = false, altLaunched = false, audible = true;
    int loops = 0;
    double clipBeat = 0, rdPos = 0, idealPos = 0;
    Grain g[2]; int grainTimer = 0, grainNext = 0;
    float xfPos = 0, tailL = 0, tailR = 0, fadeIn = 1.f, gPrev = 0.f;
    int xfN = 0; double xfRd = 0;
    bool noteHeld[128]; float noteOff[128]; bool midiRec = false; int recIdx[128]; float lastVel = 0;
    int recState = 0, recSlot = -1, recPos = 0; double recBeats = 0, recBpm = 175;
    Biquad stripL, stripR; float envF = 0, mtrL = 0, mtrR = 0;
    int idle = 0;
};

struct Cmd { int op, a, b, c; float f1, f2; void* ptr; };
struct Retired { int kind; void* p; };

template <typename T, int N>
struct Ring {
    T buf[N]; std::atomic<int> r{0}, w{0};
    bool push(const T& v) {
        int ww = w.load(std::memory_order_relaxed), nx = (ww + 1) % N;
        if (nx == r.load(std::memory_order_acquire)) return false;
        buf[ww] = v; w.store(nx, std::memory_order_release); return true;
    }
    bool pop(T& v) {
        int rr = r.load(std::memory_order_relaxed);
        if (rr == w.load(std::memory_order_acquire)) return false;
        v = buf[rr]; r.store((rr + 1) % N, std::memory_order_release); return true;
    }
};

struct RenderJob {
    int source = 0, srcTrack = 0, startScene = -1;
    double beats = 16, tailSec = 0;
    bool preFader = false, ignoreMute = false;
    int bits = 24;
    bool dither = true, normalize = false;
};

class Engine {
public:
    Engine();
    ~Engine();
    void process(float* out, int frames, const float* in, int inCh);
    void cmd(int op, int a, int b, int c, float f1, float f2, void* ptr = nullptr);
    void snapshot(float* out);
    void drainRetired();
    bool setClipAudio(int t, int s, const float* interleaved, int frames, int ch, int rate, float bars);
    bool setClipNotes(int t, int s, const float* data, int count, float lenBeats);
    int getNotes(int t, int s, float* out, int cap);
    bool getClipInfo(int t, int s, float* out);
    bool duplicateClip(int t, int s, int t2, int s2);
    bool getTrackCfg(int t, float* out);
    void getProjectCfg(float* out);
    void captureScene(int dst);
    bool setInstrument(int t, int type);
    bool setEffect(int t, int slot, int type);
    std::atomic<int> scrubCount{0};
    std::atomic<bool> analyzerOn{false};
    void analyzerStats(float* out);
    void analyzerScope(float* l, float* r, int n) { an.copy(l, r, n); }
    void analyzerReset() { an.reset(); }
    bool splitStems(int t, int s, const int* dst);
    int waveform(int t, int s, int bins, float* out);
    bool setArrangement(const float* places, int nPlaces, const float* lanes, int laneFloats);
    int pollArrEvents(float* out, int maxEv);
    bool setInstrumentSample(int t, const float* interleaved, int frames, int ch, int rate, int rootNote);
    void armBuffer(int t);
    void buildDemo();
    int renderToFd(const RenderJob& job, int fd);
    int bounceToClip(const RenderJob& job, int dstTrack, int dstSlot);
    std::atomic<float> progress{0.f};
    std::atomic<bool> cancel{false};
    std::atomic<double> arrExportStart{0.0};
    void renderBlock(float* out, int frames) { runFrames(out, frames, nullptr, 0); }
    int sceneCount = 8;
    long long renderCore(const RenderJob& job, const std::function<void(const float*, int)>& sink);

private:
    friend struct EngineTest;
    Track trk[MAX_TRACKS]; TrackRT rt[MAX_TRACKS]; ClipCfg clips[MAX_TRACKS][MAX_SCENES];
    float sceneBpm[MAX_SCENES];
    int order[MAX_TRACKS], nOrder = 0; bool orderDirty = true;
    double bpm = 175.0, beat = 0.0; bool playing = false; int globalQ = 5; bool emptyStop = true, recQuant = true;
    long long lastQ = -1, lastBi = -1;
    float tbL[MAX_TRACKS][CHUNK], tbR[MAX_TRACKS][CHUNK];
    float retL[2][CHUNK], retR[2][CHUNK], mixL[CHUNK], mixR[CHUNK];
    float retVol[2] = {0.85f, 0.85f}, retP[2][3] = {{0.6f, 0.4f, 0.f}, {0.2f, 0.45f, 0.6f}};
    float masterVol = 0.85f, xfPos = 0.5f, metroVol = 0.5f, limCeil = 0.98f; bool metroOn = false, limOn = true;
    Reverb reverb; PingPong pingpong; Limiter limiter; Rng rng;
    float clickPh = 0, clickEnv = 0, clickHz = 1000.f;
    std::atomic<float> mtr[MAX_TRACKS][2], mtrM[2], mtrR[4], inPeak{0.f}; std::atomic<int> clipRev{0};
    std::atomic<float> cpu{0.f};
    void scrubOutput(float* out, int frames);
    std::atomic<bool> offline{false}, busy{false};
    float* capOut = nullptr; int capTrack = -1; bool capPre = false; bool renderMaskOn = false; bool renderMask[MAX_TRACKS]; bool renderIgnoreMute = false;
    float passOff = 0.f, passScale = 1.f;
    float capBufL[CHUNK], capBufR[CHUNK];
    Analyzer an;
    Arr* arr = nullptr; bool arrOn = false, arrRec = false; double arrPrev = -1.0; Ring<ArrEv, 2048> arrEv;
    void arrangementStep(double b0, double b1);
    void applyAutomation(double b);
    Ring<Cmd, 8192> cmds; Ring<Retired, 4096> retired; std::mutex pushMx;
    void retire(int kind, void* p);

    void runFrames(float* out, int frames, const float* in, int inCh);
    void processChunk(int n, const float* inL, const float* inR, float* outL, float* outR);
    void applyCmd(const Cmd& c);
    void rebuildOrder();
    void computeAudible();
    void fireQuant(long long q);
    int unitFor(int t, bool stop) const;
    void doLaunch(int t, int slot, bool alt, bool rec);
    void queueStop(int t);
    void doRelease(int t, int slot);
    void startClip(int t, int slot, int legato);
    void stopNow(int t);
    void releaseMidi(int t);
    bool handleWrap(int t);
    int pickTarget(int t, int cur, int act);
    void launchScene(int s, bool immediate, const bool* mask);
    void finalizeRec(int t);
    void updateMods(int t, int n);
    void processTrack(int t, int n, const float* inL, const float* inR);
    void renderAudio(int t, int n, float* L, float* R);
    void scheduleMidi(int t, int n);
    void midiNoteOn(int t, int pitch, int vel);
    void midiNoteOff(int t, int pitch);
    void resetTrackRT(int t);
    void resetAllFx();
    ClipCfg* newCfgFrom(int t, int s);
};

}  // namespace mdaw
''',
    'app/src/main/cpp/Engine.cpp': '''// Engine.cpp - команды, транспорт, запуск клипов (квантование, legato, ALT, gate, toggle, repeat, Next/Follow Actions).
#include "Engine.h"
#include <chrono>
#include <thread>

namespace mdaw {

static const int Q_UNITS[9] = {0, 1, 2, 4, 8, 16, 32, 64, 128};

Engine::Engine() {
    for (int i = 0; i < MAX_SCENES; i++) sceneBpm[i] = 0.f;
    for (int t = 0; t < MAX_TRACKS; t++) { mtr[t][0] = 0.f; mtr[t][1] = 0.f; resetTrackRT(t); }
    mtrM[0] = mtrM[1] = 0.f; for (int i = 0; i < 4; i++) mtrR[i] = 0.f;
    rng.seed(2024);
}

Engine::~Engine() {
    for (int t = 0; t < MAX_TRACKS; t++) {
        for (int s = 0; s < MAX_SCENES; s++) { sampleRelease(clips[t][s].sample); delete clips[t][s].notes; }
        delete trk[t].inst; for (auto* f : trk[t].fx) delete f; sampleRelease(trk[t].recBuf);
    }
    delete arr;
    drainRetired();
}

void Engine::resetTrackRT(int t) {
    TrackRT& R = rt[t]; R = TrackRT();
    for (int i = 0; i < 128; i++) { R.noteHeld[i] = false; R.noteOff[i] = 0.f; R.recIdx[i] = -1; }
}

void Engine::retire(int kind, void* p) { if (p) { Retired r{kind, p}; retired.push(r); } }

void Engine::drainRetired() {
    Retired r;
    while (retired.pop(r)) {
        switch (r.kind) {
            case 1: sampleRelease((SampleData*)r.p); break;
            case 2: delete (NoteList*)r.p; break;
            case 3: delete (Instrument*)r.p; break;
            case 4: delete (Effect*)r.p; break;
            case 5: delete (ClipCfg*)r.p; break;
            case 6: delete (Arr*)r.p; break;
        }
    }
}

void Engine::cmd(int op, int a, int b, int c, float f1, float f2, void* ptr) {
    std::lock_guard<std::mutex> g(pushMx);
    Cmd cm{op, a, b, c, f1, f2, ptr};
    for (int i = 0; i < 2000 && !cmds.push(cm); i++) std::this_thread::sleep_for(std::chrono::milliseconds(1));
}

void Engine::applyCmd(const Cmd& c) {
    auto okT = [&](int t) { return t >= 0 && t < MAX_TRACKS && trk[t].exists; };
    switch (c.op) {
        case OP_PLAY: playing = true; lastQ = -1; lastBi = -1; break;
        case OP_STOP:
            playing = false;
            for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) { stopNow(t); rt[t].recState = 0; rt[t].midiRec = false; }
            if (c.a == 1) { beat = 0; lastQ = -1; lastBi = -1; }
            break;
        case OP_BPM: bpm = clampf(c.f1, 20.f, 300.f); break;
        case OP_GLOBALQ: globalQ = std::max(0, std::min(8, c.a)); break;
        case OP_METRO: metroOn = c.a != 0; if (c.b == 1) metroVol = c.f1; break;
        case OP_LAUNCH: doLaunch(c.a, c.b, (c.c & 1) != 0, (c.c & 2) != 0); break;
        case OP_RELEASE: doRelease(c.a, c.b); break;
        case OP_STOP_TRACK: if (okT(c.a)) queueStop(c.a); break;
        case OP_STOP_ALL: for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) queueStop(t); break;
        case OP_LAUNCH_SCENE: if (!playing) { playing = true; lastQ = -1; lastBi = -1; } launchScene(c.a, c.b != 0, nullptr); break;
        case OP_TRK_CREATE: case OP_TRK_DELETE: {
            int t = c.a; if (t < 0 || t >= MAX_TRACKS) break;
            for (int s = 0; s < MAX_SCENES; s++) { retire(1, clips[t][s].sample); retire(2, clips[t][s].notes); clips[t][s] = ClipCfg(); }
            retire(3, trk[t].inst); for (auto* f : trk[t].fx) retire(4, f); retire(1, trk[t].recBuf);
            trk[t] = Track(); resetTrackRT(t);
            if (c.op == OP_TRK_CREATE) { trk[t].exists = true; trk[t].type = (uint8_t)c.b; trk[t].parent = c.c; }
            orderDirty = true; clipRev++;
            break;
        }
        case OP_TRK_SET: {
            if (!okT(c.a)) break;
            Track& T = trk[c.a]; float f = c.f1;
            switch (c.b) {
                case 0: T.vol = clampf(f, 0.f, 1.f); break;
                case 1: T.pan = clampf(f, -1.f, 1.f); break;
                case 2: T.sendA = clampf(f, 0.f, 1.f); break;
                case 3: T.sendB = clampf(f, 0.f, 1.f); break;
                case 4: T.active = f > 0.5f; break;
                case 5: T.solo = f > 0.5f; break;
                case 6: T.xf = (uint8_t)clampf(f, 0.f, 2.f); break;
                case 7: T.arm = f > 0.5f; if (!T.arm && rt[c.a].recState) { rt[c.a].recState = 0; rt[c.a].queued = -1; } break;
                case 8: T.monitor = (uint8_t)clampf(f, 0.f, 2.f); break;
                case 9: T.stripType = (uint8_t)clampf(f, 0.f, 2.f); break;
                case 10: T.stripCut = clampf(f, 0.f, 1.f); break;
                case 11: T.stripRes = clampf(f, 0.f, 1.f); break;
                case 12: T.stripDrive = clampf(f, 0.f, 1.f); break;
                case 13: T.parent = (int)f; orderDirty = true; break;
                case 14: T.type = (uint8_t)f; orderDirty = true; break;
            }
            break;
        }
        case OP_RET_SET: {
            int r = c.a & 1;
            if (c.b == 0) retVol[r] = clampf(c.f1, 0.f, 1.f); else if (c.b >= 1 && c.b <= 3) retP[r][c.b - 1] = clampf(c.f1, 0.f, 1.f);
            break;
        }
        case OP_MASTER_SET:
            switch (c.b) {
                case 0: masterVol = clampf(c.f1, 0.f, 1.f); break;
                case 1: xfPos = clampf(c.f1, 0.f, 1.f); break;
                case 2: limCeil = dbToLin(clampf(c.f1, -12.f, 0.f)); limiter.ceiling = limCeil; break;
                case 3: limOn = c.f1 > 0.5f; break;
                case 4: metroVol = clampf(c.f1, 0.f, 1.f); break;
                case 5: emptyStop = c.f1 > 0.5f; break;
                case 6: recQuant = c.f1 > 0.5f; break;
            }
            break;
        case OP_SCENE_BPM: if (c.a >= 0 && c.a < MAX_SCENES) sceneBpm[c.a] = c.f1; break;
        case OP_CLIP_SET: {
            if (!okT(c.a) || c.b < 0 || c.b >= MAX_SCENES) break;
            ClipCfg& k = clips[c.a][c.b]; float f = c.f1; int iv = (int)std::lround(f);
            switch (c.c) {
                case 0: k.gainDb = clampf(f, -48.f, 24.f); break;
                case 1: k.transpose = clampf(f, -48.f, 48.f); break;
                case 2: k.loop = f > 0.5f; break;
                case 4: k.warpMode = (uint8_t)std::max(0, std::min(5, iv)); break;
                case 5: k.lenBeats = clampf(f, 0.25f, 512.f); break;
                case 6: k.launchMode = (uint8_t)std::max(0, std::min(3, iv)); break;
                case 7: k.legato = (uint8_t)std::max(0, std::min(2, iv)); break;
                case 8: k.launchQ = (uint8_t)std::max(0, std::min(255, iv)); break;
                case 9: k.actA = (uint8_t)std::max(0, std::min(8, iv)); break;
                case 10: k.actB = (uint8_t)std::max(0, std::min(8, iv)); break;
                case 11: k.chance = (uint8_t)std::max(0, std::min(100, iv)); break;
                case 12: k.repeats = (uint8_t)std::max(1, std::min(64, iv)); break;
                case 13: k.releaseAct = (uint8_t)std::max(0, std::min(4, iv)); break;
                case 14: k.startBeat = clampf(f, 0.f, 512.f); break;
                case 15: k.reverse = f > 0.5f; break;
                case 16: k.srcBpm = clampf(f, 20.f, 400.f); break;
                case 17: k.detune = clampf(f, -50.f, 50.f); break;
                case 18: k.envType = (uint8_t)std::max(0, std::min(5, iv)); break;
                case 19: k.envDepth = clampf(f, 0.f, 1.f); break;
            }
            break;
        }
        case OP_CLIP_CLEAR: {
            if (!okT(c.a) || c.b < 0 || c.b >= MAX_SCENES) break;
            ClipCfg& k = clips[c.a][c.b];
            if (rt[c.a].playing == c.b) stopNow(c.a);
            retire(1, k.sample); retire(2, k.notes); k = ClipCfg(); clipRev++;
            break;
        }
        case OP_CLIP_PUT: {
            ClipCfg* n = (ClipCfg*)c.ptr;
            if (!n) break;
            if (!okT(c.a) || c.b < 0 || c.b >= MAX_SCENES) { sampleRelease(n->sample); delete n->notes; n->sample = nullptr; n->notes = nullptr; retire(5, n); break; }
            ClipCfg& k = clips[c.a][c.b];
            if (rt[c.a].playing == c.b && k.type != n->type) stopNow(c.a);
            retire(1, k.sample); retire(2, k.notes);
            k = *n; retire(5, n); clipRev++;
            break;
        }
        case OP_INST_SET: if (okT(c.a) && trk[c.a].inst && c.b >= 0 && c.b < 16) trk[c.a].inst->p[c.b] = c.f1; break;
        case OP_INST_PUT: if (okT(c.a)) { Instrument* o = trk[c.a].inst; trk[c.a].inst = (Instrument*)c.ptr; retire(3, o); } else retire(3, c.ptr); break;
        case OP_NOTE_ON: if (okT(c.a)) { int p = std::max(0, std::min(127, c.b)); if (trk[c.a].inst) { trk[c.a].inst->noteOn(p, c.c / 127.f); rt[c.a].lastVel = c.c / 127.f; rt[c.a].idle = 0; if (rt[c.a].midiRec) midiNoteOn(c.a, p, c.c); } } break;
        case OP_NOTE_OFF: if (okT(c.a) && trk[c.a].inst) { int p = std::max(0, std::min(127, c.b)); midiNoteOff(c.a, p); } break;
        case OP_ALL_OFF:
            for (int t = 0; t < MAX_TRACKS; t++) if ((c.a < 0 || c.a == t) && trk[t].exists && trk[t].inst) trk[t].inst->allOff();
            break;
        case OP_INST_SAMPLE: {
            SampleData* s = (SampleData*)c.ptr;
            if (okT(c.a) && trk[c.a].inst && trk[c.a].inst->type == 5) retire(1, trk[c.a].inst->swapSample(s, c.b)); else retire(1, s);
            break;
        }
        case OP_MIDI_REC: if (okT(c.a)) rt[c.a].midiRec = c.b != 0; break;
        case OP_FX_PUT:
            if (okT(c.a) && c.b >= 0 && c.b < FX_SLOTS) { Effect* o = trk[c.a].fx[c.b]; trk[c.a].fx[c.b] = (Effect*)c.ptr; retire(4, o); } else retire(4, c.ptr);
            break;
        case OP_FX_SET: if (okT(c.a) && c.b >= 0 && c.b < FX_SLOTS && trk[c.a].fx[c.b] && c.c >= 0 && c.c < 8) trk[c.a].fx[c.b]->p[c.c] = c.f1; break;
        case OP_FX_BYPASS: if (okT(c.a) && c.b >= 0 && c.b < FX_SLOTS) trk[c.a].fxOn[c.b] = c.c == 0; break;
        case OP_MOD_SET: {
            if (!okT(c.a) || c.b < 0 || c.b >= MOD_SLOTS) break;
            ModSlot& m = trk[c.a].mod[c.b];
            switch (c.c) {
                case 0: m.type = (uint8_t)c.f1; break; case 1: m.rate = c.f1; break; case 2: m.shape = (uint8_t)c.f1; break;
                case 3: m.sync = c.f1 > 0.5f; break; case 4: m.value = c.f1; break;
                default: if (c.c >= 10 && c.c < 18) m.steps[c.c - 10] = c.f1;
            }
            break;
        }
        case OP_ROUTE_SET: {
            if (!okT(c.a) || c.b < 0 || c.b >= MOD_ROUTES) break;
            Route& r = trk[c.a].route[c.b];
            r.src = c.c & 3; r.tgt = (c.c >> 2) & 7; r.slot = (c.c >> 5) & 3; r.param = (c.c >> 7) & 15; r.amount = c.f1;
            trk[c.a].hadMods = true;
            break;
        }
        case OP_ROUTE_CLEAR: if (okT(c.a) && c.b >= 0 && c.b < MOD_ROUTES) { trk[c.a].route[c.b] = Route(); trk[c.a].hadMods = true; } break;
        case OP_WARP_MK:
            if (okT(c.a) && c.b >= 0 && c.b < MAX_SCENES) {
                ClipCfg& cl = clips[c.a][c.b];
                if (c.c == 255) cl.nMk = (uint8_t)std::max(0, std::min(16, (int)c.f1));
                else if (c.c >= 0 && c.c < 16) { cl.mk[c.c][0] = c.f1; cl.mk[c.c][1] = c.f2; }
            }
            break;
        case OP_ARR_PUT: { Arr* o = arr; arr = (Arr*)c.ptr; retire(6, o); arrPrev = -1.0; break; }
        case OP_ARR_ON: arrOn = c.a != 0; arrPrev = -1.0; break;
        case OP_ARR_REC: arrRec = c.a != 0; if (arrRec) arrOn = false; break;
        case OP_SEEK:
            beat = std::max(0.0, (double)c.f1); lastQ = -1; lastBi = -1; arrPrev = -1.0;
            for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) stopNow(t);
            break;
        case OP_REC_BUF: if (okT(c.a)) { SampleData* o = trk[c.a].recBuf; trk[c.a].recBuf = (SampleData*)c.ptr; retire(1, o); } else retire(1, c.ptr); break;
    }
}

void Engine::rebuildOrder() {
    orderDirty = false; nOrder = 0;
    int depth[MAX_TRACKS], maxD = 0;
    for (int t = 0; t < MAX_TRACKS; t++) {
        Track& T = trk[t]; depth[t] = 0;
        if (!T.exists) continue;
        if (T.parent == t || T.parent >= MAX_TRACKS || (T.parent >= 0 && (!trk[T.parent].exists || trk[T.parent].type != TT_GROUP))) T.parent = -1;
    }
    for (int t = 0; t < MAX_TRACKS; t++) {
        if (!trk[t].exists) continue;
        int d = 0, p = trk[t].parent;
        while (p >= 0 && d < 16) { d++; p = trk[p].parent; }
        if (d >= 16) { trk[t].parent = -1; d = 0; }
        depth[t] = d; trk[t].depth = d; maxD = std::max(maxD, d);
    }
    for (int d = maxD; d >= 0; d--) for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists && depth[t] == d) order[nOrder++] = t;
}

void Engine::computeAudible() {
    bool any = false;
    for (int i = 0; i < nOrder; i++) if (trk[order[i]].solo) { any = true; break; }
    for (int i = 0; i < nOrder; i++) rt[order[i]].audible = !any;
    if (!any) return;
    for (int i = 0; i < nOrder; i++) {
        int t = order[i]; if (!trk[t].solo) continue;
        rt[t].audible = true;
        for (int p = trk[t].parent, g = 0; p >= 0 && g < 16; p = trk[p].parent, g++) rt[p].audible = true;
        if (trk[t].type == TT_GROUP) for (int k = 0; k < nOrder; k++) {
            int c = order[k]; for (int p = trk[c].parent, g = 0; p >= 0 && g < 16; p = trk[p].parent, g++) if (p == t) { rt[c].audible = true; break; }
        }
    }
}

int Engine::unitFor(int t, bool stop) const {
    const TrackRT& R = rt[t];
    if (!stop && R.queued >= 0 && R.queued < MAX_SCENES) { uint8_t q = clips[t][R.queued].launchQ; if (q != 255) return Q_UNITS[std::min<int>(q, 8)]; }
    return Q_UNITS[globalQ];
}

void Engine::queueStop(int t) {
    TrackRT& R = rt[t];
    if (R.playing < 0 && R.recState == 0) { R.queued = -1; return; }
    R.queued = -2; R.qNow = !playing; R.qAlt = R.qRec = false;
}

void Engine::doLaunch(int t, int slot, bool alt, bool rec) {
    if (t < 0 || t >= MAX_TRACKS || !trk[t].exists || slot < 0 || slot >= MAX_SCENES) return;
    Track& T = trk[t]; TrackRT& R = rt[t];
    if (T.type == TT_GROUP) return;
    bool wasStopped = !playing;
    if (!playing) { playing = true; lastQ = -1; lastBi = -1; }
    ClipCfg& c = clips[t][slot];
    if (c.type == 0) {
        if (R.recState == 2 && R.recSlot == slot) { R.queued = -3; R.qNow = false; return; }
        if (T.arm && T.type == TT_AUDIO && T.recBuf && R.recState == 0) { R.queued = slot; R.qRec = true; R.qAlt = false; R.qNow = wasStopped; R.recSlot = slot; R.recState = 1; return; }
        queueStop(t);
        return;
    }
    if (R.playing == slot && c.launchMode == LM_TOGGLE && !alt) { queueStop(t); return; }
    R.queued = slot; R.qAlt = alt; R.qRec = rec; R.qNow = alt || wasStopped; R.held = true;
}

void Engine::doRelease(int t, int slot) {
    if (t < 0 || t >= MAX_TRACKS || !trk[t].exists || slot < 0 || slot >= MAX_SCENES) return;
    TrackRT& R = rt[t]; ClipCfg& c = clips[t][slot];
    R.held = false;
    if (R.queued == slot && R.playing != slot && c.launchMode == LM_GATE) { R.queued = -1; return; }
    if (R.playing != slot) return;
    int act = c.releaseAct;
    if (act == REL_NONE && c.launchMode == LM_GATE) act = REL_STOP;
    if (act == REL_NONE && R.altLaunched) act = REL_RETURN;
    bool imm = R.altLaunched;
    switch (act) {
        case REL_STOP: if (imm) stopNow(t); else queueStop(t); break;
        case REL_RETURN: if (R.prev >= 0 && clips[t][R.prev].type != 0) { int p = R.prev; R.prev = -1; startClip(t, p, LG_SYNCED); } else if (imm) stopNow(t); else queueStop(t); break;
        case REL_NEXT: case REL_PREV: { int tg = pickTarget(t, slot, act == REL_NEXT ? ACT_NEXT : ACT_PREV); if (tg >= 0) { R.queued = tg; R.qNow = imm; R.qAlt = false; } break; }
    }
    R.altLaunched = false;
}
void Engine::startClip(int t, int slot, int legato) {
    TrackRT& R = rt[t]; ClipCfg& c = clips[t][slot];
    if (c.type == 0) return;
    releaseMidi(t);
    double nb = 0.0, len = std::max(0.25f, c.lenBeats);
    if (R.playing >= 0 && legato == LG_CONTINUE) nb = std::fmod(R.clipBeat, len);
    else if (legato == LG_SYNCED) nb = std::fmod(beat, len);
    R.playing = slot; R.clipBeat = nb; R.loops = 0; R.xfN = 0; R.rdPos = -1.0;
    if (arrRec && playing) { ArrEv e{t, slot, (float)beat}; arrEv.push(e); }
    R.fadeIn = (legato == LG_OFF) ? 0.f : 1.f;
    R.g[0].on = R.g[1].on = false; R.grainTimer = 0;
    if (c.type == 2) { for (int i = 0; i < 128; i++) { R.noteHeld[i] = false; R.noteOff[i] = 0.f; } }
}

void Engine::stopNow(int t) {
    TrackRT& R = rt[t];
    releaseMidi(t);
    if (arrRec && R.playing >= 0) { ArrEv e{t, -1, (float)beat}; arrEv.push(e); }
    R.playing = -1; R.queued = -1; R.loops = 0; R.held = false; R.altLaunched = false; R.rdPos = -1.0;
    R.qAlt = R.qRec = R.qNow = false;
    if (R.recState == 1) R.recState = 0;
}

void Engine::releaseMidi(int t) {
    TrackRT& R = rt[t]; Track& T = trk[t];
    if (!T.inst) return;
    for (int i = 0; i < 128; i++) if (R.noteHeld[i]) { T.inst->noteOff(i); R.noteHeld[i] = false; }
}

int Engine::pickTarget(int t, int cur, int act) {
    int idx[MAX_SCENES], n = 0;
    for (int s = 0; s < MAX_SCENES; s++) if (clips[t][s].type != 0) idx[n++] = s;
    if (n == 0) return -1;
    int pos = 0; for (int i = 0; i < n; i++) if (idx[i] == cur) pos = i;
    switch (act) {
        case ACT_NEXT: return idx[(pos + 1) % n];
        case ACT_PREV: return idx[(pos + n - 1) % n];
        case ACT_FIRST: return idx[0];
        case ACT_LAST: return idx[n - 1];
        case ACT_ANY: return idx[(int)(rng.uni() * n) % n];
        case ACT_OTHER: if (n == 1) return idx[0]; { int k = (int)(rng.uni() * (n - 1)) % (n - 1); return idx[k >= pos ? k + 1 : k]; }
        default: return cur;
    }
}

bool Engine::handleWrap(int t) {
    TrackRT& R = rt[t]; ClipCfg& c = clips[t][R.playing];
    R.loops++;
    int act = ACT_NONE;
    if ((c.actA || c.actB) && R.loops >= c.repeats) act = (rng.uni() * 100.f < (float)c.chance) ? c.actA : c.actB;
    if (act == ACT_STOP) { stopNow(t); return false; }
    if (act != ACT_NONE) {
        int tg = pickTarget(t, R.playing, act);
        if (act == ACT_AGAIN || tg == R.playing) { R.loops = 0; }
        else if (tg >= 0) { startClip(t, tg, LG_OFF); R.fadeIn = 1.f; return true; }
    }
    if (!c.loop) { stopNow(t); return false; }
    double len = std::max(0.25f, c.lenBeats);
    R.clipBeat = std::fmod(R.clipBeat, len);
    return true;
}

void Engine::launchScene(int s, bool immediate, const bool* mask) {
    if (s < 0 || s >= MAX_SCENES) return;
    if (sceneBpm[s] > 20.f) bpm = sceneBpm[s];
    for (int t = 0; t < MAX_TRACKS; t++) {
        if (!trk[t].exists || trk[t].type == TT_GROUP) continue;
        if (mask && !mask[t]) continue;
        if (clips[t][s].type != 0) {
            if (immediate) startClip(t, s, LG_OFF); else doLaunch(t, s, false, false);
        } else if (emptyStop) {
            if (immediate) stopNow(t); else queueStop(t);
        }
    }
}

void Engine::fireQuant(long long q) {
    for (int t = 0; t < MAX_TRACKS; t++) {
        if (!trk[t].exists) continue;
        TrackRT& R = rt[t];
        if (R.queued != -1) {
            int qd = R.queued, u = unitFor(t, qd < 0);
            bool go = R.qNow || u == 0 || (q >= 0 && (q % u) == 0);
            if (!go) continue;
            if (qd == -2) stopNow(t);
            else if (qd == -3) finalizeRec(t);
            else if (qd >= 0 && qd < MAX_SCENES) {
                ClipCfg& c = clips[t][qd];
                if (R.qRec && c.type == 0 && R.recState == 1) {
                    stopNow(t); R.recState = 2; R.recSlot = qd; R.recPos = 0; R.recBeats = 0; R.recBpm = bpm;
                } else if (c.type != 0) {
                    int lg = R.qAlt ? LG_SYNCED : c.legato;
                    if (R.qAlt && R.playing >= 0 && R.playing != qd) R.prev = R.playing;
                    bool alt = R.qAlt; bool rec = R.qRec;
                    startClip(t, qd, lg); R.altLaunched = alt;
                    if (c.type == 2 && rec) R.midiRec = true;
                }
            }
            R.queued = -1; R.qAlt = R.qRec = R.qNow = false;
        } else if (R.held && R.playing >= 0 && clips[t][R.playing].launchMode == LM_REPEAT && q >= 0) {
            int u = unitFor(t, true); if (u > 0 && (q % u) == 0) startClip(t, R.playing, LG_OFF);
        }
    }
}

void Engine::finalizeRec(int t) {
    TrackRT& R = rt[t]; Track& T = trk[t];
    int slot = R.recSlot;
    if (R.recState == 0 || !T.recBuf || slot < 0 || slot >= MAX_SCENES || R.recPos < SR / 20) { R.recState = 0; return; }
    double beatsRec = R.recBeats, len;
    if (globalQ >= 3) len = std::max(1.0, std::round(beatsRec)); else len = std::max(1.0, std::round(beatsRec * 4.0) / 4.0);
    ClipCfg nc; nc.type = 1; nc.sample = T.recBuf; nc.lenBeats = (float)len; nc.srcBpm = (float)(60.0 * len * SR / std::max(1, R.recPos));
    nc.sample->frames = R.recPos; nc.warpMode = WM_COMPLEX;
    T.recBuf = nullptr;
    retire(1, clips[t][slot].sample); retire(2, clips[t][slot].notes);
    clips[t][slot] = nc;
    R.recState = 0; clipRev++;
    startClip(t, slot, LG_OFF); R.fadeIn = 1.f;
}

void Engine::midiNoteOn(int t, int pitch, int vel) {
    TrackRT& R = rt[t];
    if (R.playing < 0) return;
    ClipCfg& c = clips[t][R.playing];
    if (c.type != 2 || !c.notes) return;
    double L = std::max(0.25f, c.lenBeats), pos = std::fmod(R.clipBeat, L), q = pos;
    if (recQuant) { q = std::round(pos * 4.0) / 4.0; if (q > pos) q = pos; if (q >= L) q = 0; }
    int idx = c.notes->count.load();
    if (idx >= MAX_NOTES) return;
    c.notes->n[idx] = NoteEv{(float)q, 0.25f, (uint8_t)pitch, (uint8_t)std::max(1, std::min(127, vel))};
    R.recIdx[pitch] = idx;
    c.notes->count.store(idx + 1, std::memory_order_release);
}

void Engine::midiNoteOff(int t, int pitch) {
    TrackRT& R = rt[t];
    if (trk[t].inst) trk[t].inst->noteOff(pitch);
    int idx = R.recIdx[pitch];
    if (idx >= 0 && R.playing >= 0) {
        ClipCfg& c = clips[t][R.playing];
        if (c.type == 2 && c.notes && idx < c.notes->count.load()) {
            double L = std::max(0.25f, c.lenBeats), pos = std::fmod(R.clipBeat, L);
            double len = pos - c.notes->n[idx].start; if (len < 0) len += L;
            c.notes->n[idx].len = (float)std::max(0.0625, len);
        }
    }
    R.recIdx[pitch] = -1;
}
void Engine::process(float* out, int frames, const float* in, int inCh) {
    enableFlushToZero();
    if (offline.load()) { std::memset(out, 0, sizeof(float) * 2 * frames); return; }
    busy.store(true);
    if (offline.load()) { busy.store(false); std::memset(out, 0, sizeof(float) * 2 * frames); return; }
    auto t0 = std::chrono::steady_clock::now();
    runFrames(out, frames, in, inCh);
    scrubOutput(out, frames);
    double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    float load = (float)(el / (frames / (double)SR));
    cpu.store(cpu.load() * 0.9f + load * 0.1f);
    busy.store(false);
}

void Engine::scrubOutput(float* out, int frames) {
    bool bad = false;
    for (int i = 0, n = frames * 2; i < n; i++) {
        float v = out[i];
        if (!(v == v) || v > 1e6f || v < -1e6f) { bad = true; break; }
        out[i] = v > 1.f ? 1.f : (v < -1.f ? -1.f : v);
    }
    if (bad) {
        std::memset(out, 0, sizeof(float) * 2 * frames);
        resetAllFx();
        scrubCount.fetch_add(1, std::memory_order_relaxed);
    }
}

void Engine::runFrames(float* out, int frames, const float* in, int inCh) {
    Cmd cm;
    while (cmds.pop(cm)) applyCmd(cm);
    if (orderDirty) rebuildOrder();
    int done = 0;
    float inL[CHUNK], inR[CHUNK], oL[CHUNK], oR[CHUNK];
    while (done < frames) {
        int n = std::min(CHUNK, frames - done);
        if (playing) {
            double fpb = 60.0 * SR / bpm, pos = beat * 4.0, frac = pos - std::floor(pos + 1e-9);
            double toNext = frac < 1e-9 ? 1.0 : 1.0 - frac;
            int fr = (int)std::ceil(toNext * 0.25 * fpb - 1e-6); if (fr < 1) fr = 1;
            n = std::min(n, fr);
        }
        for (int i = 0; i < n; i++) {
            if (in && inCh >= 1) { inL[i] = in[(done + i) * inCh]; inR[i] = inCh >= 2 ? in[(done + i) * inCh + 1] : inL[i]; }
            else inL[i] = inR[i] = 0.f;
        }
        if (in) { float pk = 0; for (int i = 0; i < n; i++) pk = std::max(pk, std::fabs(inL[i])); if (pk > inPeak.load()) inPeak.store(pk); }
        processChunk(n, inL, inR, oL, oR);
        if (out) for (int i = 0; i < n; i++) { out[(done + i) * 2] = oL[i]; out[(done + i) * 2 + 1] = oR[i]; }
        if (capOut) {
            if (capTrack >= 0) for (int i = 0; i < n; i++) { capOut[(done + i) * 2] = capBufL[i]; capOut[(done + i) * 2 + 1] = capBufR[i]; }
            else for (int i = 0; i < n; i++) { capOut[(done + i) * 2] = oL[i]; capOut[(done + i) * 2 + 1] = oR[i]; }
        }
        done += n;
    }
}

void Engine::processChunk(int n, const float* inL, const float* inR, float* outL, float* outR) {
    bool off = offline.load();
    if (playing && arr && arrOn && !arrRec) { double b1 = beat + (double)n * bpm / (60.0 * SR); arrangementStep(beat, b1); applyAutomation(beat); }
    if (playing) {
        long long q = (long long)std::floor(beat * 4.0 + 1e-6);
        bool cross = q != lastQ; lastQ = q;
        fireQuant(cross ? q : -1);
        long long bi = (long long)std::floor(beat + 1e-6);
        if (bi != lastBi) { lastBi = bi; if (metroOn && !off) { clickEnv = 1.f; clickPh = 0.f; clickHz = (bi % 4 == 0) ? 1600.f : 1000.f; } }
    }
    for (int i = 0; i < nOrder; i++) { int t = order[i]; std::memset(tbL[t], 0, sizeof(float) * n); std::memset(tbR[t], 0, sizeof(float) * n); }
    for (int k = 0; k < 2; k++) { std::memset(retL[k], 0, sizeof(float) * n); std::memset(retR[k], 0, sizeof(float) * n); }
    std::memset(mixL, 0, sizeof(float) * n); std::memset(mixR, 0, sizeof(float) * n);
    for (int i = 0; i < nOrder; i++) updateMods(order[i], n);
    computeAudible();
    for (int i = 0; i < nOrder; i++) {
        int t = order[i]; if (renderMaskOn && !renderMask[t]) continue;
        const Track& T = trk[t]; TrackRT& R = rt[t];
        if (T.type != TT_GROUP && t != capTrack) {
            bool act = R.playing >= 0 || R.queued >= 0 || R.recState != 0 || R.midiRec || R.envF > 1e-5f ||
                       (T.type == TT_AUDIO && (T.monitor == 0 || (T.monitor == 1 && T.arm)));
            if (act) R.idle = 0; else if (R.idle < IDLE_CHUNKS) R.idle++; else continue;
        }
        processTrack(t, n, inL, inR);
    }

    bool skipRet = renderMaskOn && capTrack >= 0;
    if (!skipRet) {
        float gA = faderToGain(retVol[0]), gB = faderToGain(retVol[1]);
        reverb.room = 0.6f + retP[0][0] * 0.38f; reverb.damp = retP[0][1] * 0.8f; reverb.width = 1.f;
        float dt = DLY_BEATS[pick(retP[1][0], 7)] * (float)(60.0 * SR / bpm);
        float fb = retP[1][1] * 0.92f, tone = 0.05f + retP[1][2] * 0.9f;
        float pa = 0, pb = 0, qa = 0, qb = 0;
        for (int i = 0; i < n; i++) {
            float a, b, c, d;
            reverb.proc(retL[0][i], retR[0][i], a, b);
            pingpong.proc(retL[1][i], retR[1][i], dt, fb, tone, 1.f, c, d);
            a *= gA; b *= gA; c *= gB; d *= gB;
            mixL[i] += a + c; mixR[i] += b + d;
            pa = std::max(pa, std::fabs(a)); pb = std::max(pb, std::fabs(b)); qa = std::max(qa, std::fabs(c)); qb = std::max(qb, std::fabs(d));
        }
        mtrR[0] = std::max(mtrR[0].load(), pa); mtrR[1] = std::max(mtrR[1].load(), pb);
        mtrR[2] = std::max(mtrR[2].load(), qa); mtrR[3] = std::max(mtrR[3].load(), qb);
    }
    float mg = faderToGain(masterVol), pl = 0, pr = 0;
    for (int i = 0; i < n; i++) {
        float l = mixL[i] * mg, r = mixR[i] * mg;
        if (clickEnv > 0.0005f && !off) {
            float cs = std::sin(TWO_PI_F * clickPh) * clickEnv * metroVol * 0.5f; clickPh += clickHz / SR; if (clickPh >= 1.f) clickPh -= 1.f;
            clickEnv *= 0.9985f; l += cs; r += cs;
        }
        if (limOn) limiter.proc(l, r); else { l = clampf(l, -1.f, 1.f); r = clampf(r, -1.f, 1.f); }
        outL[i] = l; outR[i] = r; pl = std::max(pl, std::fabs(l)); pr = std::max(pr, std::fabs(r));
    }
    if (!off && analyzerOn.load(std::memory_order_relaxed)) an.push(outL, outR, n);
    mtrM[0] = std::max(mtrM[0].load(), pl); mtrM[1] = std::max(mtrM[1].load(), pr);
    if (playing) beat += (double)n * bpm / (60.0 * SR);
}
void Engine::snapshot(float* o) {
    drainRetired();
    for (int i = 0; i < SNAP_SIZE; i++) o[i] = 0.f;
    o[0] = (float)beat; o[1] = (float)bpm; o[2] = playing ? 1.f : 0.f; o[3] = metroOn ? 1.f : 0.f;
    o[4] = mtrM[0].exchange(0.f); o[5] = mtrM[1].exchange(0.f);
    for (int i = 0; i < 4; i++) o[6 + i] = mtrR[i].exchange(0.f);
    o[10] = (float)clipRev.load(); o[11] = progress.load(); o[12] = cpu.load(); o[13] = (float)sceneCount; o[14] = (float)globalQ; o[15] = inPeak.exchange(0.f);
    for (int t = 0; t < MAX_TRACKS; t++) {
        float* p = o + SNAP_HDR + t * SNAP_TRK; const TrackRT& R = rt[t];
        p[0] = mtr[t][0].exchange(0.f); p[1] = mtr[t][1].exchange(0.f);
        p[2] = (float)R.playing; p[3] = (float)R.queued;
        float pr = 0.f; if (R.playing >= 0) { float L = std::max(0.25f, clips[t][R.playing].lenBeats); pr = (float)(std::fmod(R.clipBeat, (double)L) / L); }
        p[4] = pr;
        p[5] = (float)R.recState + (trk[t].recBuf ? 10.f : 0.f) + (R.midiRec ? 20.f : 0.f);
        p[6] = R.recState ? (float)R.recSlot : -1.f; p[7] = trk[t].mod[0].out;
    }
}

ClipCfg* Engine::newCfgFrom(int t, int s) {
    ClipCfg* n = new ClipCfg(clips[t][s]);
    if (n->sample) n->sample->refs++;
    if (n->notes) {
        NoteList* nl = new NoteList(); int cnt = std::min(MAX_NOTES, n->notes->count.load());
        std::memcpy(nl->n, n->notes->n, sizeof(NoteEv) * cnt); nl->count.store(cnt); n->notes = nl;
    }
    return n;
}

static SampleData* makeSample(const float* in, int frames, int ch, int rate) {
    if (frames < 4 || ch < 1) return nullptr;
    double ratio = (double)rate / SR; int outN = rate == SR ? frames : (int)std::floor(frames / ratio);
    SampleData* sd = new SampleData(outN, ch >= 2);
    auto at = [&](int i, int c) { i = std::max(0, std::min(frames - 1, i)); return in[i * ch + c]; };
    for (int i = 0; i < outN; i++) {
        if (rate == SR) { sd->l[i] = at(i, 0); if (ch >= 2) sd->r[i] = at(i, 1); continue; }
        double pos = i * ratio; int i0 = (int)pos; float t = (float)(pos - i0);
        sd->l[i] = hermite(at(i0 - 1, 0), at(i0, 0), at(i0 + 1, 0), at(i0 + 2, 0), t);
        if (ch >= 2) sd->r[i] = hermite(at(i0 - 1, 1), at(i0, 1), at(i0 + 1, 1), at(i0 + 2, 1), t);
    }
    return sd;
}

bool Engine::setClipAudio(int t, int s, const float* in, int frames, int ch, int rate, float bars) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES) return false;
    SampleData* sd = makeSample(in, frames, ch, rate);
    if (!sd) return false;
    ClipCfg* cfg = new ClipCfg();
    cfg->type = 1; cfg->sample = sd;
    double sec = sd->frames / (double)SR, b;
    if (bars > 0.f) b = bars;
    else {
        static const double C[5] = {1, 2, 4, 8, 16}; double est = sec / 2.0, best = 1e9; b = 1;
        for (double cand : C) { double d = std::fabs(std::log(std::max(est, 1e-3) / cand)); if (d < best) { best = d; b = cand; } }
    }
    cfg->lenBeats = (float)(b * 4.0); cfg->srcBpm = (float)(60.0 * cfg->lenBeats / sec);
    cmd(OP_CLIP_PUT, t, s, 0, 0, 0, cfg);
    return true;
}

bool Engine::setClipNotes(int t, int s, const float* d, int count, float lenBeats) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES) return false;
    ClipCfg* cfg = new ClipCfg();
    if (clips[t][s].type == 2) { *cfg = clips[t][s]; cfg->sample = nullptr; cfg->notes = nullptr; }
    cfg->type = 2; cfg->lenBeats = std::max(0.25f, lenBeats);
    NoteList* nl = new NoteList(); count = std::min(count, MAX_NOTES);
    for (int i = 0; i < count; i++) nl->n[i] = NoteEv{d[i * 4], d[i * 4 + 1], (uint8_t)d[i * 4 + 2], (uint8_t)d[i * 4 + 3]};
    std::sort(nl->n, nl->n + count, [](const NoteEv& a, const NoteEv& b) { return a.start < b.start; });
    nl->count.store(count); cfg->notes = nl;
    cmd(OP_CLIP_PUT, t, s, 0, 0, 0, cfg);
    return true;
}

int Engine::getNotes(int t, int s, float* out, int cap) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES || clips[t][s].type != 2 || !clips[t][s].notes) return 0;
    NoteList* nl = clips[t][s].notes; int n = std::min(nl->count.load(), cap / 4);
    for (int i = 0; i < n; i++) { out[i * 4] = nl->n[i].start; out[i * 4 + 1] = nl->n[i].len; out[i * 4 + 2] = nl->n[i].pitch; out[i * 4 + 3] = nl->n[i].vel; }
    return n;
}

bool Engine::getClipInfo(int t, int s, float* o) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES) return false;
    const ClipCfg& c = clips[t][s];
    o[0] = c.type; o[1] = c.lenBeats; o[2] = c.srcBpm; o[3] = c.sample ? (float)c.sample->frames : 0.f; o[4] = c.startBeat;
    o[5] = c.notes ? (float)c.notes->count.load() : 0.f; o[6] = c.gainDb; o[7] = c.transpose;
    o[8] = c.warpMode; o[9] = c.launchMode; o[10] = c.legato; o[11] = c.launchQ; o[12] = c.actA; o[13] = c.actB; o[14] = c.chance; o[15] = c.repeats;
    o[16] = c.releaseAct; o[17] = c.loop ? 1.f : 0.f; o[18] = c.reverse ? 1.f : 0.f; o[19] = c.detune;
    o[20] = c.envType; o[21] = c.envDepth;
    return true;
}

bool Engine::getTrackCfg(int t, float* o) {
    for (int i = 0; i < 176; i++) o[i] = 0.f;
    if (t < 0 || t >= MAX_TRACKS) return false;
    const Track& T = trk[t];
    o[0] = T.exists ? 1.f : 0.f; o[1] = T.type; o[2] = (float)T.parent; o[3] = T.vol; o[4] = T.pan; o[5] = T.sendA; o[6] = T.sendB;
    o[7] = T.active ? 1.f : 0.f; o[8] = T.solo ? 1.f : 0.f; o[9] = T.xf; o[10] = T.arm ? 1.f : 0.f; o[11] = T.monitor;
    o[12] = T.stripType; o[13] = T.stripCut; o[14] = T.stripRes; o[15] = T.stripDrive;
    o[16] = T.inst ? (float)T.inst->type : -1.f;
    for (int s = 0; s < FX_SLOTS; s++) { o[17 + s] = T.fx[s] ? (float)T.fx[s]->type : -1.f; o[21 + s] = T.fxOn[s] ? 1.f : 0.f; }
    if (T.inst) for (int i = 0; i < 16; i++) o[25 + i] = T.inst->p[i];
    for (int s = 0; s < FX_SLOTS; s++) if (T.fx[s]) for (int i = 0; i < 8; i++) o[41 + s * 8 + i] = T.fx[s]->p[i];
    for (int s = 0; s < MOD_SLOTS; s++) {
        const ModSlot& m = T.mod[s]; float* q = o + 80 + s * 13;
        q[0] = m.type; q[1] = m.rate; q[2] = m.shape; q[3] = m.sync; q[4] = m.value; for (int i = 0; i < 8; i++) q[5 + i] = m.steps[i];
    }
    for (int r = 0; r < MOD_ROUTES; r++) { const Route& ro = T.route[r]; float* q = o + 132 + r * 5; q[0] = ro.src; q[1] = ro.tgt; q[2] = ro.slot; q[3] = ro.param; q[4] = ro.amount; }
    return true;
}

void Engine::getProjectCfg(float* o) {
    for (int i = 0; i < 64; i++) o[i] = 0.f;
    o[0] = (float)bpm; o[1] = (float)globalQ; o[2] = retVol[0]; o[3] = retVol[1];
    for (int i = 0; i < 3; i++) { o[4 + i] = retP[0][i]; o[7 + i] = retP[1][i]; }
    o[10] = masterVol; o[11] = xfPos; o[12] = metroVol; o[13] = linToDb(limCeil); o[14] = limOn ? 1.f : 0.f; o[15] = emptyStop ? 1.f : 0.f; o[16] = recQuant ? 1.f : 0.f;
    o[17] = (float)sceneCount; o[18] = metroOn ? 1.f : 0.f;
    for (int i = 0; i < 32 && i < MAX_SCENES; i++) o[20 + i] = sceneBpm[i];
}

bool Engine::duplicateClip(int t, int s, int t2, int s2) {
    if (t < 0 || t >= MAX_TRACKS || s < 0 || s >= MAX_SCENES || t2 < 0 || t2 >= MAX_TRACKS || s2 < 0 || s2 >= MAX_SCENES || clips[t][s].type == 0) return false;
    cmd(OP_CLIP_PUT, t2, s2, 0, 0, 0, newCfgFrom(t, s));
    return true;
}

void Engine::captureScene(int dst) {
    if (dst < 0 || dst >= MAX_SCENES) return;
    for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists && trk[t].type != TT_GROUP && rt[t].playing >= 0) duplicateClip(t, rt[t].playing, t, dst);
    cmd(OP_SCENE_BPM, dst, 0, 0, (float)bpm, 0);
    if (dst >= sceneCount) sceneCount = dst + 1;
}

bool Engine::setInstrument(int t, int type) { cmd(OP_INST_PUT, t, 0, 0, 0, 0, type >= 0 ? makeInstrument(type) : nullptr); return true; }
bool Engine::setEffect(int t, int slot, int type) { cmd(OP_FX_PUT, t, slot, 0, 0, 0, type >= 0 ? makeEffect(type) : nullptr); return true; }

bool Engine::setInstrumentSample(int t, const float* in, int frames, int ch, int rate, int root) {
    SampleData* sd = makeSample(in, frames, ch, rate);
    if (!sd) return false;
    cmd(OP_INST_SAMPLE, t, root, 0, 0, 0, sd); return true;
}

void Engine::armBuffer(int t) { cmd(OP_REC_BUF, t, 0, 0, 0, 0, new SampleData(SR * REC_SECONDS, true)); }

}  // namespace mdaw
''',
    'app/src/main/cpp/EngineAudio.cpp': '''// EngineAudio.cpp - воспроизведение аудио-клипов (warp/гранулярный стретч + огибающие клипа), MIDI-планировщик, модуляторы, обработка трека.
#include "Engine.h"

namespace mdaw {

static inline float readH(const float* d, int frames, double pos, bool wrap, int rs, int rl) {
    int i = (int)std::floor(pos); float t = (float)(pos - i);
    auto g = [&](int k) -> float {
        if (wrap) { k = rs + (((k - rs) % rl) + rl) % rl; }
        if (k < 0 || k >= frames) return 0.f;
        return d[k];
    };
    return hermite(g(i - 1), g(i), g(i + 1), g(i + 2), t);
}

static double warpSrcBeat(const ClipCfg& c, double cb) {
    double pa = 0.0, pb = c.startBeat;
    for (int k = 0; k < c.nMk; k++) {
        double a = c.mk[k][0], b = c.mk[k][1];
        if (cb < a) { double d = a - pa; return d > 1e-9 ? pb + (b - pb) * (cb - pa) / d : b; }
        pa = a; pb = b;
    }
    return pb + (cb - pa);
}

static inline float clipEnvGain(int type, float depth, double cb, double len) {
    if (type <= 0 || depth <= 0.001f) return 1.f;
    double p = len > 1e-6 ? std::fmod(cb, len) / len : 0.0;
    float g = 1.f;
    switch (type) {
        case 1: g = (float)std::min(1.0, p / 0.25); break;                                  // Fade In
        case 2: g = (float)std::min(1.0, (1.0 - p) / 0.25); break;                          // Fade Out
        case 3: { double ph = std::fmod(cb, 1.0); g = (float)(ph * ph); break; }            // Duck (sidechain)
        case 4: g = 0.5f + 0.5f * std::sin(TWO_PI_F * (float)std::fmod(cb * 2.0, 1.0)); break; // Tremolo 1/8
        case 5: g = std::fmod(cb * 4.0, 1.0) < 0.5 ? 1.f : 0.f; break;                      // Gate 1/16
    }
    return 1.f - depth * (1.f - g);
}

void Engine::renderAudio(int t, int n, float* L, float* Rr) {
    TrackRT& R = rt[t];
    int cur = -2, frames = 0, mode = 0;
    const ClipCfg* c = nullptr; SampleData* s = nullptr;
    double srcFPB = 1, rs = 0, rl = 1, pitch = 1, gain = 1;
    auto load = [&]() -> bool {
        cur = R.playing;
        if (cur < 0) return false;
        c = &clips[t][cur];
        if (c->type != 1 || !c->sample) return false;
        s = c->sample; frames = s->frames;
        srcFPB = 60.0 * SR / std::max(20.f, c->srcBpm);
        rs = std::min<double>(c->startBeat * srcFPB, std::max(0, frames - 1));
        rl = std::max(64.0, (double)c->lenBeats * srcFPB);
        pitch = std::pow(2.0, (c->transpose + c->detune * 0.01) / 12.0);
        gain = dbToLin(c->gainDb); mode = c->warpMode;
        return true;
    };
    bool have = load();
    const double bpb = bpm / (60.0 * SR);
    static const int GL[6] = {1024, 1024, 1024, 4096, 2048, 3072};
    for (int i = 0; i < n; i++) {
        if (R.playing != cur) have = load();
        if (!have) {
            L[i] += R.tailL; Rr[i] += R.tailR; R.tailL *= 0.992f; R.tailR *= 0.992f;
            if (std::fabs(R.tailL) < 1e-7f) R.tailL = 0.f; if (std::fabs(R.tailR) < 1e-7f) R.tailR = 0.f;
            continue;
        }
        const bool rev = c->reverse, mono = (s->l == s->r);
        float oL = 0.f, oR = 0.f; double step = 0.0;
        double ideal = rev ? (c->startBeat + c->lenBeats - R.clipBeat) * srcFPB : (c->startBeat + R.clipBeat) * srcFPB;
        if (c->nMk > 0 && mode != WM_OFF) ideal = warpSrcBeat(*c, rev ? c->lenBeats - R.clipBeat : R.clipBeat) * srcFPB;
        if (mode == WM_OFF || mode == WM_REPITCH) {
            double pos;
            if (mode == WM_OFF) {
                if (R.rdPos < 0) R.rdPos = rs + R.clipBeat * srcFPB;
                pos = rev ? (rs + rl) - (R.rdPos - rs) : R.rdPos; step = pitch;
            } else { pos = ideal; step = bpb * pitch * srcFPB; }
            oL = readH(s->l, frames, pos, false, 0, 1); oR = mono ? oL : readH(s->r, frames, pos, false, 0, 1);
            if (R.xfN > 0) {
                float w = (float)R.xfN / 240.f;
                float aL = readH(s->l, frames, R.xfRd, false, 0, 1), aR = mono ? aL : readH(s->r, frames, R.xfRd, false, 0, 1);
                oL = oL * (1.f - w) + aL * w; oR = oR * (1.f - w) + aR * w;
                R.xfRd += rev ? -step : step; R.xfN--;
            }
            if (mode == WM_OFF) { R.rdPos += step; R.clipBeat = (R.rdPos - rs) / srcFPB; }
            else R.clipBeat += bpb * pitch;
            if (R.clipBeat >= c->lenBeats) { R.xfN = 240; R.xfRd = pos + (rev ? -step : step); }
        } else {
            int G = GL[mode], ri = (int)rs, rli = std::max(1, (int)rl);
            if (R.grainTimer <= 0) {
                Grain& g = R.g[R.grainNext]; bool first = !R.g[0].on && !R.g[1].on;
                R.grainNext ^= 1; g.on = true; g.len = G; g.age = first ? G / 2 : 0;
                g.pos = ideal + (mode == WM_TEXTURE ? rng.next() * G * 0.25 : 0.0);
                R.grainTimer = G / 2;
            }
            R.grainTimer--;
            for (int k = 0; k < 2; k++) {
                Grain& g = R.g[k]; if (!g.on) continue;
                float w = 0.5f - 0.5f * std::cos(TWO_PI_F * (float)g.age / (float)g.len);
                oL += w * readH(s->l, frames, g.pos, true, ri, rli); oR += w * (mono ? 0.f : readH(s->r, frames, g.pos, true, ri, rli));
                if (mono) oR = oL;
                g.pos += rev ? -pitch : pitch;
                if (++g.age >= g.len) g.on = false;
            }
            R.clipBeat += bpb;
        }
        float eg = clipEnvGain(c->envType, c->envDepth, R.clipBeat, c->lenBeats);
        oL *= (float)gain * eg; oR *= (float)gain * eg;
        float w = R.fadeIn;
        if (w < 1.f) { oL = oL * w + R.tailL * (1.f - w); oR = oR * w + R.tailR * (1.f - w); R.fadeIn = std::min(1.f, w + 1.f / 240.f); }
        R.tailL = oL; R.tailR = oR;
        L[i] += oL; Rr[i] += oR;
        if (R.clipBeat >= c->lenBeats) {
            have = handleWrap(t);
            R.rdPos = -1.0;
            if (have) have = load();
        }
    }
}
void Engine::scheduleMidi(int t, int n) {
    TrackRT& R = rt[t]; Track& T = trk[t];
    if (!T.inst || R.playing < 0) return;
    double bpb = bpm / (60.0 * SR), remain = n * bpb;
    int guard = 0;
    while (remain > 1e-12 && guard++ < 8) {
        if (R.playing < 0) return;
        ClipCfg& c = clips[t][R.playing];
        if (c.type != 2 || !c.notes) return;
        double len = std::max(0.25f, c.lenBeats), s0 = R.clipBeat;
        if (s0 >= len - 1e-12) { if (!handleWrap(t)) return; continue; }
        double s1 = std::min(len, s0 + remain);
        int cnt = c.notes->count.load(std::memory_order_acquire);
        int tr = (int)c.transpose;
        for (int i = 0; i < cnt; i++) {
            const NoteEv& e = c.notes->n[i];
            if (e.start >= s0 && e.start < s1) {
                int p = std::max(0, std::min(127, e.pitch + tr));
                if (R.noteHeld[p]) T.inst->noteOff(p);
                T.inst->noteOn(p, e.vel / 127.f); R.lastVel = e.vel / 127.f;
                R.noteHeld[p] = true; R.noteOff[p] = (float)std::min(len, (double)e.start + e.len);
            }
        }
        for (int p = 0; p < 128; p++) if (R.noteHeld[p] && R.noteOff[p] <= s1 + 1e-9) { T.inst->noteOff(p); R.noteHeld[p] = false; }
        remain -= (s1 - s0); R.clipBeat = s1;
        if (s1 >= len - 1e-12) { if (!handleWrap(t)) return; }
    }
}

void Engine::updateMods(int t, int n) {
    Track& T = trk[t]; TrackRT& R = rt[t];
    bool any = false;
    for (int r = 0; r < MOD_ROUTES; r++) if (T.route[r].tgt) { any = true; break; }
    if (!any) {
        if (T.hadMods) {
            T.mVol = T.mPan = T.mSA = T.mSB = T.mCut = 0.f;
            for (auto* f : T.fx) if (f) for (int i = 0; i < 8; i++) f->m[i] = 0.f;
            if (T.inst) for (int i = 0; i < 16; i++) T.inst->m[i] = 0.f;
            for (auto& m : T.mod) m.out = 0.f;
            T.hadMods = false;
        }
        return;
    }
    T.hadMods = true;
    double dt = n / (double)SR;
    for (int s = 0; s < MOD_SLOTS; s++) {
        ModSlot& m = T.mod[s]; float out = 0.f;
        switch (m.type) {
            case 1: {
                float ph;
                if (m.sync) ph = (float)std::fmod(beat / LFO_BEATS[pick(m.rate, 8)], 1.0);
                else { m.phase += (float)(expMap(m.rate, 0.05f, 20.f) * dt); m.phase -= std::floor(m.phase); ph = m.phase; }
                if (ph < m.lastPh) { m.prevRand = m.hold; m.hold = m.rng.next(); }
                m.lastPh = ph;
                switch (m.shape) {
                    case 0: out = std::sin(TWO_PI_F * ph); break;
                    case 1: out = 1.f - 4.f * std::fabs(ph - 0.5f); break;
                    case 2: out = 2.f * ph - 1.f; break;
                    case 3: out = ph < 0.5f ? 1.f : -1.f; break;
                    case 4: out = m.hold; break;
                    default: out = m.prevRand + (m.hold - m.prevRand) * ph; break;
                }
                break;
            }
            case 2: { float ph = (float)std::fmod(beat / LFO_BEATS[pick(m.rate, 8)], 1.0); out = m.steps[(int)(ph * 8.f) & 7]; break; }
            case 3: out = std::min(1.f, R.envF * 2.f); break;
            case 4: out = m.value; break;
            case 5: out = R.lastVel; break;
            case 6: out = R.playing >= 0 ? (float)(std::fmod(R.clipBeat, (double)std::max(0.25f, clips[t][R.playing].lenBeats)) / std::max(0.25f, clips[t][R.playing].lenBeats)) : 0.f; break;
            default: out = 0.f;
        }
        m.out = out;
    }
    T.mVol = T.mPan = T.mSA = T.mSB = T.mCut = 0.f;
    for (auto* f : T.fx) if (f) for (int i = 0; i < 8; i++) f->m[i] = 0.f;
    if (T.inst) for (int i = 0; i < 16; i++) T.inst->m[i] = 0.f;
    for (int r = 0; r < MOD_ROUTES; r++) {
        const Route& ro = T.route[r]; if (!ro.tgt) continue;
        float v = T.mod[ro.src & 3].out * ro.amount;
        switch (ro.tgt) {
            case 1: T.mVol += v; break; case 2: T.mPan += v; break; case 3: T.mSA += v; break; case 4: T.mSB += v; break;
            case 5: T.mCut += v; break;
            case 6: if (T.fx[ro.slot & 3]) T.fx[ro.slot & 3]->m[ro.param & 7] += v; break;
            case 7: if (T.inst) T.inst->m[ro.param & 15] += v; break;
        }
    }
}

void Engine::processTrack(int t, int n, const float* inL, const float* inR) {
    Track& T = trk[t]; TrackRT& R = rt[t];
    float* L = tbL[t]; float* Rr = tbR[t];
    FxCtx fc{bpm, beat};
    if (T.type == TT_AUDIO) {
        renderAudio(t, n, L, Rr);
        if (R.recState == 2 && T.recBuf) {
            int cap = T.recBuf->cap;
            for (int i = 0; i < n && R.recPos < cap; i++) { T.recBuf->l[R.recPos] = inL[i]; T.recBuf->r[R.recPos] = inR[i]; R.recPos++; }
            R.recBeats += n * bpm / (60.0 * SR);
            if (R.recPos >= cap) finalizeRec(t);
        }
        bool mon = T.monitor == 0 || (T.monitor == 1 && T.arm && R.playing < 0);
        if (mon) for (int i = 0; i < n; i++) { L[i] += inL[i]; Rr[i] += inR[i]; }
    } else if (T.type == TT_INST) {
        scheduleMidi(t, n);
        if (T.inst) T.inst->render(L, Rr, n, bpm);
    }
    float pk = 0.f;
    for (int i = 0; i < n; i++) pk = std::max(pk, std::max(std::fabs(L[i]), std::fabs(Rr[i])));
    R.envF = pk > R.envF ? pk : R.envF * 0.93f;
    for (int s = 0; s < FX_SLOTS; s++) if (T.fx[s] && T.fxOn[s]) T.fx[s]->process(L, Rr, n, fc);
    if (T.stripType || T.stripDrive > 0.01f) {
        float cut = expMap(clampf(T.stripCut + T.mCut, 0.f, 1.f), 20.f, 20000.f), q = 0.6f + T.stripRes * T.stripRes * 10.f;
        bool filt = T.stripType != 0; float dg = 1.f + T.stripDrive * 3.f; bool dr = T.stripDrive > 0.01f;
        if (filt) { R.stripL.set(T.stripType == 1 ? BQ_LP : BQ_HP, cut, q); R.stripR.coefs(R.stripL); }
        for (int i = 0; i < n; i++) {
            float a = L[i], b = Rr[i];
            if (dr) { a = softClip(a * dg); b = softClip(b * dg); }
            if (filt) { a = R.stripL.proc(a); b = R.stripR.proc(b); }
            L[i] = a; Rr[i] = b;
        }
    }
    if (t == capTrack && capPre) for (int i = 0; i < n; i++) { capBufL[i] = L[i]; capBufR[i] = Rr[i]; }
    float vol = faderToGain(clampf(T.vol + T.mVol, 0.f, 1.f)), pan = clampf(T.pan + T.mPan, -1.f, 1.f);
    float gl = pan > 0 ? 1.f - pan : 1.f, gr = pan < 0 ? 1.f + pan : 1.f;
    float xg = 1.f;
    if (T.xf == 0) xg = std::cos(xfPos * PI_F * 0.5f); else if (T.xf == 2) xg = std::sin(xfPos * PI_F * 0.5f);
    bool on = (T.active && R.audible) || (renderIgnoreMute && renderMaskOn && renderMask[t]);
    float target = on ? vol * xg : 0.f;
    float sa = clampf(T.sendA + T.mSA, 0.f, 1.f), sb = clampf(T.sendB + T.mSB, 0.f, 1.f); sa *= sa; sb *= sb;
    float* dL = T.parent >= 0 ? tbL[T.parent] : mixL; float* dR = T.parent >= 0 ? tbR[T.parent] : mixR;
    float g0 = R.gPrev, pl = 0.f, pr = 0.f;
    for (int i = 0; i < n; i++) {
        float g = g0 + (target - g0) * (float)(i + 1) / (float)n;
        float l = L[i] * g * gl, r = Rr[i] * g * gr;
        if (t == capTrack && !capPre) { capBufL[i] = l; capBufR[i] = r; }
        pl = std::max(pl, std::fabs(l)); pr = std::max(pr, std::fabs(r));
        dL[i] += l; dR[i] += r;
        if (sa > 0.0001f) { retL[0][i] += l * sa; retR[0][i] += r * sa; }
        if (sb > 0.0001f) { retL[1][i] += l * sb; retR[1][i] += r * sb; }
    }
    R.gPrev = target;
    if (pl > mtr[t][0].load()) mtr[t][0].store(pl);
    if (pr > mtr[t][1].load()) mtr[t][1].store(pr);
}

}  // namespace mdaw
''',
    'app/src/main/cpp/EngineRender.cpp': '''// EngineRender.cpp - офлайн-рендер: экспорт WAV 16/24 бит 48 кГц (мастер, трек, группа), Bounce и Group Bounce в клип.
#include <unistd.h>
#include <chrono>
#include <memory>
#include <thread>
#include "Engine.h"

namespace mdaw {

namespace {
bool writeAll(int fd, const void* p, size_t n) {
    const uint8_t* b = (const uint8_t*)p;
    while (n > 0) { ssize_t w = ::write(fd, b, n); if (w <= 0) return false; b += w; n -= (size_t)w; }
    return true;
}
void le32(uint8_t* p, uint32_t v) { p[0] = v & 255; p[1] = (v >> 8) & 255; p[2] = (v >> 16) & 255; p[3] = (v >> 24) & 255; }
void le16(uint8_t* p, uint16_t v) { p[0] = v & 255; p[1] = (v >> 8) & 255; }

struct WavOut {
    int fd, bits; bool dither; Rng rng; long long frames = 0; bool ok = true; std::vector<uint8_t> buf;
    WavOut(int f, int b, bool d) : fd(f), bits(b == 16 ? 16 : b == 32 ? 32 : 24), dither(d) { rng.seed(31337); ok = header(0); }
    bool header(long long n) {
        uint8_t h[44]; int bytes = bits / 8; uint32_t data = (uint32_t)(n * 2 * bytes);
        std::memcpy(h, "RIFF", 4); le32(h + 4, 36 + data); std::memcpy(h + 8, "WAVEfmt ", 8); le32(h + 16, 16);
        le16(h + 20, bits == 32 ? 3 : 1); le16(h + 22, 2); le32(h + 24, SR); le32(h + 28, SR * 2 * bytes); le16(h + 32, (uint16_t)(2 * bytes)); le16(h + 34, (uint16_t)bits);
        std::memcpy(h + 36, "data", 4); le32(h + 40, data);
        return writeAll(fd, h, 44);
    }
    void put(const float* in, int n, float gain) {
        int bytes = bits / 8; buf.resize((size_t)n * 2 * bytes); uint8_t* o = buf.data();
        for (int i = 0; i < n * 2; i++) {
            if (bits == 32) { float f = in[i] * gain; std::memcpy(o, &f, 4); o += 4; continue; }
            float x = clampf(in[i] * gain, -1.f, 1.f);
            if (bits == 16) {
                float d = dither ? (rng.uni() - rng.uni()) : 0.f;
                int v = (int)std::lround(x * 32767.f + d); v = std::max(-32768, std::min(32767, v));
                le16(o, (uint16_t)(int16_t)v); o += 2;
            } else {
                int v = (int)std::lround(x * 8388607.f); v = std::max(-8388608, std::min(8388607, v));
                o[0] = v & 255; o[1] = (v >> 8) & 255; o[2] = (v >> 16) & 255; o += 3;
            }
        }
        if (ok) ok = writeAll(fd, buf.data(), buf.size());
        frames += n;
    }
    void finish() { if (::lseek(fd, 0, SEEK_SET) == 0) header(frames); }
};

struct Saved {
    TrackRT rt[MAX_TRACKS]; double beat, bpm; bool playing; long long lastQ, lastBi;
};
}  // namespace

void Engine::resetAllFx() {
    for (int t = 0; t < MAX_TRACKS; t++) {
        if (!trk[t].exists) continue;
        for (auto* f : trk[t].fx) if (f) f->reset();
        if (trk[t].inst) trk[t].inst->allOff();
        rt[t].tailL = rt[t].tailR = 0.f; rt[t].stripL.reset(); rt[t].stripR.reset();
    }
    limiter.reset(); reverb.reset(); pingpong.reset(); clickEnv = 0.f;
}

long long Engine::renderCore(const RenderJob& job, const std::function<void(const float*, int)>& sink) {
    offline.store(true);
    while (busy.load()) std::this_thread::sleep_for(std::chrono::milliseconds(1));
    std::unique_ptr<Saved> sv(new Saved());
    for (int t = 0; t < MAX_TRACKS; t++) sv->rt[t] = rt[t];
    sv->beat = beat; sv->bpm = bpm; sv->playing = playing; sv->lastQ = lastQ; sv->lastBi = lastBi;
    Cmd cm; while (cmds.pop(cm)) applyCmd(cm);
    if (orderDirty) rebuildOrder();

    bool mask[MAX_TRACKS];
    renderMaskOn = job.source == 1 && job.srcTrack >= 0 && job.srcTrack < MAX_TRACKS && trk[job.srcTrack].exists;
    renderIgnoreMute = renderMaskOn && job.ignoreMute;
    capTrack = renderMaskOn ? job.srcTrack : -1; capPre = job.preFader;
    for (int t = 0; t < MAX_TRACKS; t++) {
        mask[t] = !renderMaskOn;
        if (renderMaskOn && trk[t].exists) { int p = t, g = 0; while (p >= 0 && g++ < 20) { if (p == job.srcTrack) { mask[t] = true; break; } p = trk[p].parent; } }
        renderMask[t] = mask[t];
    }
    resetAllFx(); rng.seed(2024);
    for (int t = 0; t < MAX_TRACKS; t++) for (auto& m : trk[t].mod) { m.phase = 0; m.lastPh = 0; m.rng.seed(100 + t); }
    playing = true; lastQ = -1; lastBi = -1;
    bool sArrOn = arrOn, sArrRec = arrRec; double sArrPrev = arrPrev;
    if (job.startScene == -2) {
        beat = arrExportStart.load(); arrOn = arr != nullptr; arrRec = false; arrPrev = -1.0;
        for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) { stopNow(t); rt[t].recState = 0; rt[t].gPrev = 0.f; }
    }
    if (job.startScene >= 0) {
        beat = 0;
        for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) { stopNow(t); rt[t].recState = 0; rt[t].gPrev = 0.f; }
        launchScene(job.startScene, true, renderMaskOn ? mask : nullptr);
    }
    const int B = 512;
    std::vector<float> tmp((size_t)B * 2), cap((size_t)B * 2);
    capOut = renderMaskOn ? cap.data() : nullptr;
    double startBeat = beat; long long total = 0;
    while (!cancel.load()) {
        double fpb = 60.0 * SR / bpm, remB = job.beats - (beat - startBeat);
        if (remB <= 1e-9) break;
        int n = (int)std::max<long long>(1, std::min<long long>(B, (long long)std::llround(remB * fpb)));
        runFrames(tmp.data(), n, nullptr, 0);
        sink(renderMaskOn ? cap.data() : tmp.data(), n); total += n;
        progress.store(passOff + passScale * (float)std::min(1.0, (beat - startBeat) / std::max(1e-6, job.beats)));
    }
    long long tail = (long long)(job.tailSec * SR);
    if (tail > 0 && !cancel.load()) {
        for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists) stopNow(t);
        while (tail > 0 && !cancel.load()) { int n = (int)std::min<long long>(B, tail); runFrames(tmp.data(), n, nullptr, 0); sink(renderMaskOn ? cap.data() : tmp.data(), n); total += n; tail -= n; }
    }
    capOut = nullptr; capTrack = -1; renderMaskOn = false; renderIgnoreMute = false;
    arrOn = sArrOn; arrRec = sArrRec; arrPrev = sArrPrev;
    resetAllFx();
    for (int t = 0; t < MAX_TRACKS; t++) rt[t] = sv->rt[t];
    beat = sv->beat; bpm = sv->bpm; playing = sv->playing; lastQ = sv->lastQ; lastBi = sv->lastBi;
    for (int t = 0; t < MAX_TRACKS; t++) if (trk[t].exists && trk[t].inst) trk[t].inst->allOff();
    offline.store(false);
    return total;
}

int Engine::renderToFd(const RenderJob& job, int fd) {
    cancel.store(false); progress.store(0.f);
    float gain = 1.f;
    if (job.normalize) {
        float peak = 0.f; passOff = 0.f; passScale = 0.5f;
        renderCore(job, [&](const float* b, int n) { for (int i = 0; i < n * 2; i++) peak = std::max(peak, std::fabs(b[i])); });
        gain = peak > 1e-6f ? 0.95f / peak : 1.f; passOff = 0.5f;
    } else passOff = 0.f;
    WavOut w(fd, job.bits, job.dither && job.bits == 16);
    long long total = renderCore(job, [&](const float* b, int n) { w.put(b, n, gain); });
    w.finish();
    passOff = 0.f; passScale = 1.f; progress.store(cancel.load() ? 0.f : 1.f);
    return w.ok && !cancel.load() ? (int)total : -1;
}

int Engine::bounceToClip(const RenderJob& job, int dstTrack, int dstSlot) {
    cancel.store(false); progress.store(0.f); passOff = 0.f; passScale = 1.f;
    std::vector<float> data; data.reserve((size_t)(job.beats * 30000.0));
    long long total = renderCore(job, [&](const float* b, int n) { data.insert(data.end(), b, b + (size_t)n * 2); });
    progress.store(1.f);
    if (cancel.load() || total < 64 || dstTrack < 0 || dstTrack >= MAX_TRACKS || dstSlot < 0 || dstSlot >= MAX_SCENES) return -1;
    long long tailFr = (long long)(job.tailSec * SR), loopFr = std::max(1LL, total - tailFr);
    SampleData* sd = new SampleData((int)total, true);
    for (long long i = 0; i < total; i++) { sd->l[i] = data[(size_t)i * 2]; sd->r[i] = data[(size_t)i * 2 + 1]; }
    ClipCfg* cfg = new ClipCfg();
    cfg->type = 1; cfg->sample = sd; cfg->lenBeats = (float)job.beats; cfg->srcBpm = (float)(60.0 * job.beats * SR / (double)loopFr); cfg->warpMode = WM_COMPLEX;
    cmd(OP_CLIP_PUT, dstTrack, dstSlot, 0, 0, 0, cfg);
    return (int)total;
}

}  // namespace mdaw
''',
    'app/src/main/cpp/Instruments.h': '''// Instruments.h - встроенные инструменты (полифония, без аллокаций в render).
#pragma once
#include "DSP.h"

namespace mdaw {

struct SampleData {
    float* l = nullptr; float* r = nullptr; int frames = 0, cap = 0; std::atomic<int> refs{1};
    SampleData(int n, bool stereo) : frames(n), cap(n) {
        l = new float[n > 0 ? n : 1](); r = stereo ? new float[n > 0 ? n : 1]() : l;
    }
    ~SampleData() { if (r != l) delete[] r; delete[] l; }
};
inline void sampleRelease(SampleData* s) { if (s && s->refs.fetch_sub(1) == 1) delete s; }

constexpr int INST_COUNT = 7;

struct Instrument {
    float p[16], m[16];
    int type = 0;
    Instrument() { for (int i = 0; i < 16; i++) { p[i] = 0.5f; m[i] = 0.f; } }
    virtual ~Instrument() {}
    virtual void noteOn(int note, float vel) = 0;
    virtual void noteOff(int note) = 0;
    virtual void allOff() = 0;
    virtual void render(float* l, float* r, int n, double bpm) = 0;
    virtual SampleData* swapSample(SampleData* s, int root) { (void)root; return s; }
    inline float v(int i) const { return clampf(p[i] + m[i], 0.f, 1.f); }
};

// ---------------- Таблицы волн ----------------
struct WaveTables {
    static constexpr int N = 2048;
    float t[7][N];
    WaveTables() {
        Rng rng; rng.seed(1234);
        for (int k = 0; k < 7; k++) {
            float mx = 1e-6f;
            for (int i = 0; i < N; i++) {
                float ph = (float)i / N, s = 0.f;
                for (int h = 1; h <= 40; h++) {
                    float a = 0.f, fh = (float)h, phs = 0.f;
                    switch (k) {
                        case 0: a = (h == 1 || h == 2 || h == 3 || h == 4 || h == 6 || h == 8) ? 1.f / (0.6f + 0.25f * h) : 0.f; break;
                        case 1: a = std::exp(-(fh - 3) * (fh - 3) / 4.f) + 0.7f * std::exp(-(fh - 9) * (fh - 9) / 6.f) + 0.3f * std::exp(-(fh - 17) * (fh - 17) / 10.f); break;
                        case 2: a = 1.f / std::sqrt(fh); break;
                        case 3: a = (h & 1) ? 1.f / fh : 0.f; phs = ((h % 4) == 1) ? 0.f : 0.5f; break;
                        case 4: a = ((h & 1) ? 1.f : 0.3f) / std::pow(fh, 0.8f); break;
                        case 5: a = (h == 1 || h == 2 || h == 3 || h == 5 || h == 7 || h == 11 || h == 13) ? 1.f / (1.f + 0.3f * h) : 0.f; phs = 0.1f * h; break;
                        default: { uint32_t z = (uint32_t)h * 2654435761u; a = 1.f / fh; phs = (z >> 16) / 65536.f; } break;
                    }
                    s += a * std::sin(TWO_PI_F * (fh * ph + phs));
                }
                t[k][i] = s; mx = std::max(mx, std::fabs(s));
            }
            for (int i = 0; i < N; i++) t[k][i] /= mx;
        }
    }
    inline float read(int k, float ph) const {
        float x = ph * N; int i = (int)x; float f = x - i; int j = (i + 1) & (N - 1); i &= (N - 1);
        return t[k][i] * (1.f - f) + t[k][j] * f;
    }
};
inline const WaveTables& waveTables() { static WaveTables w; return w; }

// ---------------- SubSynth: Analog / Hybrid / Wave ----------------
class SubSynth : public Instrument {
    struct V {
        bool on = false, gate = false; int note = -1; float vel = 0; uint32_t age = 0;
        float ph[5] = {0, 0, 0, 0, 0}, ph2 = 0, phs = 0, hz = 440.f;
        Adsr env; Biquad a1, a2, b1, b2;
    };
    V vs[8]; uint32_t clock = 0; Rng rng;
    float osc(int shp, float ph, float dt, float pw) {
        switch (shp) {
            case 0: return 2.f * ph - 1.f - polyBlep(ph, dt);
            case 1: { float w = 0.1f + 0.8f * pw; float s = ph < w ? 1.f : -1.f; s += polyBlep(ph, dt); float q = ph - w; if (q < 0) q += 1.f; s -= polyBlep(q, dt); return s; }
            case 2: return 1.f - 4.f * std::fabs(ph - 0.5f);
            case 3: return std::sin(TWO_PI_F * ph);
            case 4: { float sl = (float)std::fmod(ph * (1.f + pw * 7.f), 1.0); return 2.f * sl - 1.f; }
            case 5: return std::sin(std::sin(TWO_PI_F * ph) * (0.5f + pw * 5.f) * 1.5708f * 2.f);
            case 6: return rng.next();
            default: return waveTables().read(std::min(shp - 7, 6), ph);
        }
    }
public:
    explicit SubSynth(int kind) {
        type = kind;
        float d[16] = {0, 0, 0.f, 0.5f, 0.2f, 0.2f, 0.3f, 0.55f, 0.25f, 0.4f, 0.02f, 0.4f, 0.6f, 0.35f, 0.5f, 0.7f};
        if (kind == 1) { float h[16] = {0.15f, 0.f, 0.f, 0.5f, 0.f, 0.f, 0.f, 0.5f, 0.35f, 0.5f, 0.02f, 0.45f, 0.5f, 0.3f, 0.5f, 0.7f}; std::memcpy(d, h, sizeof d); }
        if (kind == 2) { float h[16] = {0.57f, 0.64f, 0.5f, 0.52f, 0.1f, 0.4f, 0.3f, 0.7f, 0.15f, 0.2f, 0.15f, 0.5f, 0.7f, 0.5f, 0.5f, 0.7f}; std::memcpy(d, h, sizeof d); }
        for (int i = 0; i < 16; i++) p[i] = d[i];
        rng.seed(4321);
    }
    void noteOn(int note, float vel) override {
        int k = -1; uint32_t oldest = 0;
        for (int i = 0; i < 8; i++) if (!vs[i].on) { k = i; break; }
        if (k < 0) for (int i = 0; i < 8; i++) { uint32_t a = clock - vs[i].age; if (a >= oldest) { oldest = a; k = i; } }
        V& v0 = vs[k];
        v0.on = true; v0.gate = true; v0.note = note; v0.vel = vel; v0.age = ++clock; v0.hz = midiToHz((float)note);
        for (int i = 0; i < 5; i++) v0.ph[i] = rng.uni();
        v0.ph2 = rng.uni(); v0.phs = 0; v0.env.kill(); v0.env.on();
        v0.a1.reset(); v0.a2.reset(); v0.b1.reset(); v0.b2.reset();
    }
    void noteOff(int note) override { for (auto& x : vs) if (x.on && x.gate && x.note == note) { x.gate = false; x.env.off(); } }
    void allOff() override { for (auto& x : vs) { x.on = false; x.gate = false; x.env.kill(); } }
    void render(float* l, float* r, int n, double) override {
        int s1 = (int)(v(0) * 13.99f), s2 = (int)(v(1) * 13.99f);
        int uni = 1 + (int)(v(5) * 4.99f);
        float spread = v(6) * 50.f, mix2 = v(2), det2 = std::pow(2.f, (v(3) - 0.5f) * 100.f / 1200.f);
        float pw = v(14), vol = v(15) * 0.35f, sub = v(4) * 0.7f, envAmt = v(9), res = v(8);
        float A = expMap(v(10), 0.001f, 4.f), D = expMap(v(11), 0.01f, 4.f), Rr = expMap(v(13), 0.005f, 6.f), S = v(12);
        float uniNorm = 1.f / std::sqrt((float)uni);
        for (auto& x : vs) {
            if (!x.on) continue;
            x.env.set(A, D, S, Rr);
            for (int off = 0; off < n; off += 16) {
                int len = std::min(16, n - off);
                float cut = expMap(clampf(v(7) + envAmt * x.env.v, 0.f, 1.f), 30.f, 18000.f);
                float q = 0.55f + res * res * 12.f;
                x.a1.set(BQ_LP, cut, q); x.a2.coefs(x.a1); x.b1.coefs(x.a1); x.b2.coefs(x.a1);
                for (int i = 0; i < len; i++) {
                    float e = x.env.tick();
                    float dt = x.hz / SR, sl = 0.f, sr = 0.f, so = 0.f;
                    for (int k = 0; k < uni; k++) {
                        float pos = uni == 1 ? 0.f : ((float)k / (uni - 1)) * 2.f - 1.f;
                        float f = dt * std::pow(2.f, pos * spread / 1200.f);
                        x.ph[k] += f; if (x.ph[k] >= 1.f) x.ph[k] -= 1.f;
                        float s = osc(s1, x.ph[k], f, pw) * uniNorm;
                        sl += s * (1.f - 0.8f * pos) * 0.5f; sr += s * (1.f + 0.8f * pos) * 0.5f;
                    }
                    float f2 = dt * det2; x.ph2 += f2; if (x.ph2 >= 1.f) x.ph2 -= 1.f;
                    float o2 = osc(s2, x.ph2, f2, pw);
                    so = o2 * mix2; sl = sl * (1.f - mix2) + so; sr = sr * (1.f - mix2) + so;
                    x.phs += dt * 0.5f; if (x.phs >= 1.f) x.phs -= 1.f;
                    float sb = std::sin(TWO_PI_F * x.phs) * sub; sl += sb; sr += sb;
                    float g = e * x.vel * vol;
                    float yl = x.a2.proc(x.a1.proc(sl)), yr = x.b2.proc(x.b1.proc(sr));
                    l[off + i] += yl * g; r[off + i] += yr * g;
                }
                if (x.env.st == Adsr::IDLE) { x.on = false; break; }
            }
        }
    }
};
// ---------------- FM Four ----------------
class FMSynth : public Instrument {
    struct V { bool on = false, gate = false; int note = -1; float vel = 0, ph[4] = {0, 0, 0, 0}, fb = 0, hz = 440; uint32_t age = 0; Adsr env; };
    V vs[8]; uint32_t clock = 0;
public:
    FMSynth() {
        type = 3;
        float d[16] = {0.f, 0.11f, 0.22f, 0.33f, 0.44f, 0.3f, 0.2f, 0.3f, 0.1f, 0.01f, 0.45f, 0.4f, 0.3f, 0.6f, 0.5f, 0.7f};
        for (int i = 0; i < 16; i++) p[i] = d[i];
    }
    void noteOn(int note, float vel) override {
        int k = -1; uint32_t oldest = 0;
        for (int i = 0; i < 8; i++) if (!vs[i].on) { k = i; break; }
        if (k < 0) for (int i = 0; i < 8; i++) { uint32_t a = clock - vs[i].age; if (a >= oldest) { oldest = a; k = i; } }
        V& x = vs[k]; x.on = true; x.gate = true; x.note = note; x.vel = vel; x.age = ++clock; x.hz = midiToHz((float)note);
        for (int i = 0; i < 4; i++) x.ph[i] = 0.f; x.fb = 0; x.env.kill(); x.env.on();
    }
    void noteOff(int note) override { for (auto& x : vs) if (x.on && x.gate && x.note == note) { x.gate = false; x.env.off(); } }
    void allOff() override { for (auto& x : vs) { x.on = false; x.gate = false; x.env.kill(); } }
    void render(float* l, float* r, int n, double) override {
        static const float RT[9] = {0.5f, 1.f, 2.f, 3.f, 4.f, 5.f, 6.f, 7.f, 8.f};
        static const uint8_t MOD[6][4] = {{2, 4, 8, 0}, {2, 0, 8, 0}, {14, 0, 0, 0}, {4, 0, 8, 0}, {8, 8, 8, 0}, {0, 0, 0, 0}};
        static const uint8_t CAR[6] = {1, 5, 1, 3, 7, 15};
        int algo = pick(v(0), 6);
        float ratio[4], lvl[4] = {1.f, v(5), v(6), v(7)}, det = std::pow(2.f, (v(14) - 0.5f) * 40.f / 1200.f);
        for (int i = 0; i < 4; i++) ratio[i] = RT[pick(v(1 + i), 9)] * det;
        float fbk = v(8) * 2.5f, vol = v(15) * 0.3f, menv = v(13);
        float A = expMap(v(9), 0.001f, 3.f), D = expMap(v(10), 0.02f, 4.f), S = v(11), Rr = expMap(v(12), 0.01f, 5.f);
        for (auto& x : vs) {
            if (!x.on) continue;
            x.env.set(A, D, S, Rr);
            for (int i = 0; i < n; i++) {
                float e = x.env.tick(), ms = (1.f - menv) + menv * e, o[4] = {0, 0, 0, 0}, sum = 0.f;
                for (int op = 3; op >= 0; op--) {
                    float pm = 0.f;
                    for (int j = op + 1; j < 4; j++) if (MOD[algo][op] & (1 << j)) pm += o[j] * 5.f;
                    pm *= ms; if (op == 3) pm += x.fb * fbk;
                    x.ph[op] += x.hz * ratio[op] / SR; if (x.ph[op] >= 1.f) x.ph[op] -= 1.f;
                    float y = std::sin(TWO_PI_F * x.ph[op] + pm) * lvl[op];
                    o[op] = y; if (op == 3) x.fb = y;
                    if (CAR[algo] & (1 << op)) sum += y;
                }
                float g = e * x.vel * vol; l[i] += sum * g; r[i] += sum * g;
            }
            if (x.env.st == Adsr::IDLE) x.on = false;
        }
    }
};

// ---------------- Drum Kit (16 пэдов, ноты 36..51) ----------------
class DrumKit : public Instrument {
    struct D { bool on = false; float t = 0, vel = 0, ph = 0, ph2 = 0, a = 0, b = 0; Biquad bp; };
    D d[16]; Rng rng;
    static float pan(int k) { static const float P[16] = {0, 0, 0, 0.1f, -0.1f, 0.3f, 0.35f, 0.35f, -0.4f, -0.5f, -0.5f, 0.0f, 0.5f, 0.3f, -0.3f, 0.f}; return P[k]; }
public:
    DrumKit() { type = 4; float df[16] = {0.4f, 0.5f, 0.5f, 0.5f, 0.4f, 0.5f, 0.5f, 0.15f, 0.8f}; for (int i = 0; i < 16; i++) p[i] = i < 9 ? df[i] : 0.5f; rng.seed(999); }
    void noteOn(int note, float vel) override {
        int k = note - 36; if (k < 0 || k > 15) return;
        if (k == 6 || k == 7) { d[6].on = false; d[7].on = false; }
        D& x = d[k]; x.on = true; x.t = 0; x.vel = vel; x.ph = 0; x.ph2 = 0; x.a = x.b = 0;
        float hz = 0.f; int ty = BQ_BP; float q = 1.f;
        switch (k) { case 2: case 3: hz = 2500.f; ty = BQ_HP; q = 0.7f; break; case 4: hz = 1300.f; q = 1.5f; break; case 5: hz = 2800.f; q = 2.f; break;
            case 6: case 7: hz = 8000.f; ty = BQ_HP; q = 0.8f; break; case 8: hz = 6500.f; q = 1.f; break; case 9: hz = 5000.f; ty = BQ_HP; q = 0.7f; break; case 13: hz = 800.f; q = 1.2f; break; default: break; }
        if (hz > 0) x.bp.set(ty, hz, q); x.bp.reset();
    }
    void noteOff(int) override {}
    void allOff() override { for (auto& x : d) x.on = false; }
    void render(float* l, float* r, int n, double) override {
        float drive = 1.f + v(7) * 6.f, vol = v(8) * 0.9f, kt = 38.f + v(0) * 40.f, kd = 0.1f + v(1) * 0.7f;
        float sd = 0.05f + v(3) * 0.25f, hd = 0.1f + v(4) * 0.6f, tt = 0.6f + v(5) * 0.9f, pt = 0.6f + v(6) * 0.9f, st = v(2);
        for (int k = 0; k < 16; k++) {
            D& x = d[k]; if (!x.on) continue;
            float pn = pan(k), gl = 0.5f * (1.f - pn) + 0.25f, gr = 0.5f * (1.f + pn) + 0.25f;
            for (int i = 0; i < n; i++) {
                float t = x.t, s = 0.f, nz = rng.next(), life = 0.5f;
                switch (k) {
                    case 0: { float f = kt + 110.f * std::exp(-t * 38.f); x.ph += f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / kd) + nz * std::exp(-t * 700.f) * 0.3f; life = kd * 5.f; break; }
                    case 1: { float f = 44.f + 80.f * std::exp(-t * 30.f); x.ph += f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.9f); life = 4.f; break; }
                    case 2: { x.ph += (170.f + st * 60.f) / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.07f) * 0.7f + x.bp.proc(nz) * std::exp(-t / sd) * 0.9f; life = sd * 6.f; break; }
                    case 3: { x.ph += 230.f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.04f) * 0.6f + x.bp.proc(nz) * std::exp(-t / (sd * 0.6f)) * 0.9f; life = 0.5f; break; }
                    case 4: { float e = std::exp(-t / 0.12f) * (1.f + 0.8f * (t < 0.01f ? 1.f : 0.f) + (t > 0.01f && t < 0.02f ? 0.8f : 0.f) + (t > 0.02f && t < 0.03f ? 0.6f : 0.f)); s = x.bp.proc(nz) * e * 1.6f; life = 0.5f; break; }
                    case 5: { x.ph += 1700.f / SR; s = (x.bp.proc(nz) * 0.5f + std::sin(TWO_PI_F * x.ph)) * std::exp(-t / 0.012f); life = 0.1f; break; }
                    case 6: s = x.bp.proc(nz) * std::exp(-t / 0.03f); life = 0.2f; break;
                    case 7: s = x.bp.proc(nz) * std::exp(-t / hd); life = hd * 6.f; break;
                    case 8: s = x.bp.proc(nz) * (t / 0.02f) * std::exp(-t / 0.05f) * 2.5f; life = 0.4f; break;
                    case 9: s = x.bp.proc(nz) * std::exp(-t / 0.9f); life = 4.f; break;
                    case 10: case 11: case 12: { float base = (k == 10 ? 100.f : (k == 11 ? 140.f : 190.f)) * tt; float f = base * (1.f + 0.8f * std::exp(-t * 30.f)); x.ph += f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.28f); life = 1.4f; break; }
                    case 13: { x.ph += 560.f / SR; x.ph2 += 845.f / SR; float sq = (x.ph - std::floor(x.ph) < 0.5f ? 1.f : -1.f) + (x.ph2 - std::floor(x.ph2) < 0.5f ? 1.f : -1.f); s = x.bp.proc(sq) * std::exp(-t / 0.22f) * 0.8f; life = 1.2f; break; }
                    case 14: { float f = 330.f * pt * (1.f + 0.3f * std::exp(-t * 40.f)); x.ph += f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.12f); life = 0.7f; break; }
                    default: { float f = 3000.f * std::exp(-t * 9.f) + 90.f; x.ph += f / SR; s = std::sin(TWO_PI_F * x.ph) * std::exp(-t / 0.3f) * 0.8f; life = 1.8f; break; }
                }
                s = softClip(s * drive) * x.vel * vol;
                l[i] += s * gl; r[i] += s * gr;
                x.t += 1.f / SR;
                if (x.t > life) { x.on = false; break; }
            }
        }
    }
};
// ---------------- Sampler ----------------
class SamplerInst : public Instrument {
    struct V { bool on = false, gate = false; int note = -1; float vel = 0; double pos = 0; uint32_t age = 0; Adsr env; Biquad fl, fr; };
    V vs[8]; uint32_t clock = 0; SampleData* smp = nullptr; int root = 60;
public:
    SamplerInst() { type = 5; float d[11] = {0.f, 0.f, 0.5f, 1.f, 0.1f, 0.f, 0.f, 0.5f, 1.f, 0.3f, 0.8f}; for (int i = 0; i < 16; i++) p[i] = i < 11 ? d[i] : 0.5f; }
    ~SamplerInst() override { sampleRelease(smp); }
    SampleData* swapSample(SampleData* s, int rootNote) override {
        for (auto& x : vs) { x.on = false; x.env.kill(); }
        SampleData* o = smp; smp = s; root = rootNote; return o;
    }
    void noteOn(int note, float vel) override {
        if (!smp) return;
        int k = -1; uint32_t oldest = 0;
        for (int i = 0; i < 8; i++) if (!vs[i].on) { k = i; break; }
        if (k < 0) for (int i = 0; i < 8; i++) { uint32_t a = clock - vs[i].age; if (a >= oldest) { oldest = a; k = i; } }
        V& x = vs[k]; x.on = true; x.gate = true; x.note = note; x.vel = vel; x.age = ++clock;
        x.pos = v(0) * smp->frames * 0.9; x.env.kill(); x.env.on(); x.fl.reset(); x.fr.reset();
    }
    void noteOff(int note) override { for (auto& x : vs) if (x.on && x.gate && x.note == note) { x.gate = false; x.env.off(); } }
    void allOff() override { for (auto& x : vs) { x.on = false; x.gate = false; x.env.kill(); } }
    void render(float* l, float* r, int n, double) override {
        if (!smp || smp->frames < 4) return;
        bool loop = v(1) > 0.5f; float vol = v(10), tune = (v(2) - 0.5f) * 24.f;
        float A = expMap(v(6), 0.001f, 3.f), D = expMap(v(7), 0.02f, 4.f), Rr = expMap(v(9), 0.005f, 5.f), S = v(8);
        int fr = smp->frames; int start = (int)(v(0) * fr * 0.9f);
        for (auto& x : vs) {
            if (!x.on) continue;
            x.env.set(A, D, S, Rr);
            double rate = std::pow(2.0, (x.note - root + tune) / 12.0);
            float cut = expMap(clampf(v(3) + v(5) * x.env.v * 0.5f, 0.f, 1.f), 30.f, 18000.f);
            x.fl.set(BQ_LP, cut, 0.6f + v(4) * v(4) * 10.f); x.fr.coefs(x.fl);
            for (int i = 0; i < n; i++) {
                int ip = (int)x.pos; float t = (float)(x.pos - ip);
                auto g = [&](const float* d, int k) { if (loop) { int len = std::max(1, fr - start); k = start + (((k - start) % len) + len) % len; } else if (k < 0 || k >= fr) return 0.f; return d[k]; };
                float sl = hermite(g(smp->l, ip - 1), g(smp->l, ip), g(smp->l, ip + 1), g(smp->l, ip + 2), t);
                float sr = hermite(g(smp->r, ip - 1), g(smp->r, ip), g(smp->r, ip + 1), g(smp->r, ip + 2), t);
                float e = x.env.tick() * x.vel * vol;
                l[i] += x.fl.proc(sl) * e; r[i] += x.fr.proc(sr) * e;
                x.pos += rate;
                if (x.pos >= fr) { if (loop) x.pos = start + std::fmod(x.pos - start, (double)std::max(1, fr - start)); else { x.on = false; break; } }
            }
            if (x.env.st == Adsr::IDLE) x.on = false;
        }
    }
};

// ---------------- Pluck ----------------
class PluckSynth : public Instrument {
    struct V { bool on = false, gate = false; int note = -1, len = 100, w = 0; float buf[2048], lp = 0, vel = 0, pan = 0, rel = 1.f; uint32_t age = 0; };
    V vs[8]; uint32_t clock = 0; Rng rng;
public:
    PluckSynth() { type = 6; float d[5] = {0.6f, 0.7f, 0.5f, 0.4f, 0.8f}; for (int i = 0; i < 16; i++) p[i] = i < 5 ? d[i] : 0.5f; rng.seed(55); }
    void noteOn(int note, float vel) override {
        int k = -1; uint32_t oldest = 0;
        for (int i = 0; i < 8; i++) if (!vs[i].on) { k = i; break; }
        if (k < 0) for (int i = 0; i < 8; i++) { uint32_t a = clock - vs[i].age; if (a >= oldest) { oldest = a; k = i; } }
        V& x = vs[k]; x.on = true; x.gate = true; x.note = note; x.vel = vel; x.age = ++clock;
        x.len = clampf(SR / midiToHz((float)note), 8.f, 2040.f); x.w = 0; x.lp = 0; x.rel = 1.f; x.pan = rng.next() * v(3);
        float c = v(2);
        for (int i = 0; i < x.len; i++) { float nz = rng.next(); x.lp = x.lp * c + nz * (1.f - c); x.buf[i] = x.lp * (1.f + c); }
        x.lp = 0;
    }
    void noteOff(int note) override { for (auto& x : vs) if (x.on && x.gate && x.note == note) x.gate = false; }
    void allOff() override { for (auto& x : vs) x.on = false; }
    void render(float* l, float* r, int n, double) override {
        float br = 0.2f + v(0) * 0.78f, fb = 0.9f + v(1) * 0.0995f, vol = v(4) * 0.5f;
        for (auto& x : vs) {
            if (!x.on) continue;
            float gl = 0.5f * (1.f - x.pan) + 0.25f, gr = 0.5f * (1.f + x.pan) + 0.25f;
            for (int i = 0; i < n; i++) {
                int nx = x.w + 1; if (nx >= x.len) nx = 0;
                float y = x.buf[x.w], avg = 0.5f * (y + x.buf[nx]);
                x.lp += (avg - x.lp) * br;
                if (!x.gate) x.rel *= 0.9996f;
                x.buf[x.w] = x.lp * fb * (x.gate ? 1.f : 0.995f);
                x.w = nx;
                float o = y * x.vel * vol * x.rel; l[i] += o * gl; r[i] += o * gr;
            }
            if (!x.gate && x.rel < 0.001f) x.on = false;
        }
    }
};

inline Instrument* makeInstrument(int type) {
    switch (type) {
        case 0: case 1: case 2: return new SubSynth(type);
        case 3: return new FMSynth();
        case 4: return new DrumKit();
        case 5: return new SamplerInst();
        case 6: return new PluckSynth();
        default: return nullptr;
    }
}

}  // namespace mdaw
''',
    'app/src/main/cpp/Params.h': '''// Params.h - единый реестр параметров движка (собственная реализация).
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include "DSP.h"

namespace mdaw { namespace params {

enum Scope { SC_TRACK = 0, SC_RETURN_A = 1, SC_RETURN_B = 2, SC_MASTER = 3, SC_COUNT = 4 };
enum Unit { U_NORM = 0, U_DB, U_PAN, U_HZ, U_BOOL, U_ENUM, U_PERCENT };

struct Desc {
    int idx;
    const char* key;
    const char* name;
    float lo, hi, def;
    Unit unit;
    const char* hint;
    const char* labels;
};

static const Desc TRACK[] = {
    {0,  "track.vol",    "Volume",   0.f, 1.f, 0.85f, U_DB,      "Громкость дорожки. 0 дБ на 85% хода фейдера.", nullptr},
    {1,  "track.pan",    "Pan",     -1.f, 1.f, 0.f,   U_PAN,     "Панорама дорожки. L100% - R100%.", nullptr},
    {2,  "track.sendA",  "Send A",   0.f, 1.f, 0.f,   U_PERCENT, "Посыл на Return A (реверб).", nullptr},
    {3,  "track.sendB",  "Send B",   0.f, 1.f, 0.f,   U_PERCENT, "Посыл на Return B (дилей).", nullptr},
    {4,  "track.active", "Activator",0.f, 1.f, 1.f,   U_BOOL,    "Включение дорожки (выкл = Mute).", nullptr},
    {5,  "track.solo",   "Solo",     0.f, 1.f, 0.f,   U_BOOL,    "Слушать только эту дорожку.", nullptr},
    {6,  "track.xf",     "Crossfader",0.f, 2.f, 1.f,  U_ENUM,    "Назначение на кроссфейдер.", "A|-|B"},
    {7,  "track.arm",    "Arm",      0.f, 1.f, 0.f,   U_BOOL,    "Готовность к записи с входа.", nullptr},
    {8,  "track.mon",    "Monitor",  0.f, 2.f, 1.f,   U_ENUM,    "Прослушивание входа: In / Auto / Off.", "In|Auto|Off"},
    {9,  "track.strip",  "Filter",   0.f, 2.f, 0.f,   U_ENUM,    "Фильтр канала: выкл / ФНЧ / ФВЧ.", "Off|LP|HP"},
    {10, "track.cut",    "Cutoff",   0.f, 1.f, 0.6f,  U_HZ,      "Частота среза фильтра, 20 Гц - 20 кГц.", nullptr},
    {11, "track.res",    "Resonance",0.f, 1.f, 0.2f,  U_PERCENT, "Резонанс фильтра.", nullptr},
    {12, "track.drive",  "Drive",    0.f, 1.f, 0.f,   U_PERCENT, "Мягкий сатуратор канала.", nullptr},
};
static const Desc RETURN_A[] = {
    {0, "retA.vol",  "Volume", 0.f, 1.f, 0.85f, U_DB,      "Громкость Return A.", nullptr},
    {1, "retA.size", "Size",   0.f, 1.f, 0.5f,  U_PERCENT, "Размер комнаты реверберации.", nullptr},
    {2, "retA.damp", "Damp",   0.f, 1.f, 0.5f,  U_PERCENT, "Поглощение высоких частот в хвосте.", nullptr},
};
static const Desc RETURN_B[] = {
    {0, "retB.vol",  "Volume", 0.f, 1.f, 0.85f, U_DB,      "Громкость Return B.", nullptr},
    {1, "retB.time", "Time",   0.f, 1.f, 0.5f,  U_ENUM,    "Длительность задержки от темпа.", "1/16|1/8|1/8D|1/4|1/4D|1/2|1 Bar"},
    {2, "retB.fdbk", "Feedback",0.f, 1.f, 0.4f, U_PERCENT, "Обратная связь дилея.", nullptr},
    {3, "retB.tone", "Tone",   0.f, 1.f, 0.5f,  U_PERCENT, "Тембр повторов.", nullptr},
};
static const Desc MASTER[] = {
    {0, "master.vol",   "Volume",   0.f, 1.f, 0.85f, U_DB,      "Общая громкость.", nullptr},
    {1, "master.xf",    "Crossfader",0.f, 1.f, 0.5f, U_NORM,    "Кроссфейдер A-B (равная мощность).", nullptr},
    {2, "master.ceil",  "Ceiling", -12.f, 0.f, -0.3f, U_DB,     "Потолок лимитера, дБ.", nullptr},
    {3, "master.limit", "Limiter",  0.f, 1.f, 1.f,   U_BOOL,    "Лимитер мастера.", nullptr},
    {4, "master.click", "Click",    0.f, 1.f, 0.5f,  U_PERCENT, "Громкость метронома.", nullptr},
};

inline int count(int scope) {
    switch (scope) {
        case SC_TRACK: return (int)(sizeof(TRACK) / sizeof(Desc));
        case SC_RETURN_A: return (int)(sizeof(RETURN_A) / sizeof(Desc));
        case SC_RETURN_B: return (int)(sizeof(RETURN_B) / sizeof(Desc));
        case SC_MASTER: return (int)(sizeof(MASTER) / sizeof(Desc));
    }
    return 0;
}
inline const Desc* table(int scope) {
    switch (scope) { case SC_TRACK: return TRACK; case SC_RETURN_A: return RETURN_A; case SC_RETURN_B: return RETURN_B; case SC_MASTER: return MASTER; }
    return nullptr;
}
inline const Desc* find(int scope, int idx) {
    const Desc* t = table(scope); int n = count(scope);
    for (int i = 0; i < n; i++) if (t[i].idx == idx) return &t[i];
    return nullptr;
}

inline uint32_t makeId(int scope, int obj, int idx) { return ((uint32_t)(scope & 15) << 28) | ((uint32_t)(obj & 0xFFFF) << 12) | (uint32_t)(idx & 0xFFF); }
inline int idScope(uint32_t id) { return (int)(id >> 28); }
inline int idObject(uint32_t id) { return (int)((id >> 12) & 0xFFFF); }
inline int idParam(uint32_t id) { return (int)(id & 0xFFF); }
inline const Desc* findId(uint32_t id) { return find(idScope(id), idParam(id)); }

inline float clampToRange(const Desc& d, float v) { return v < d.lo ? d.lo : (v > d.hi ? d.hi : v); }
inline float toNorm(const Desc& d, float v) { return d.hi > d.lo ? (clampToRange(d, v) - d.lo) / (d.hi - d.lo) : 0.f; }
inline float fromNorm(const Desc& d, float n) { n = n < 0.f ? 0.f : (n > 1.f ? 1.f : n); return d.lo + n * (d.hi - d.lo); }

inline int format(const Desc& d, float v, char* buf, int n) {
    v = clampToRange(d, v);
    switch (d.unit) {
        case U_DB: { float db = (d.hi <= 0.f + 1e-6f && d.lo < 0.f) ? v : faderToDb(v);
                     return db <= -60.f ? std::snprintf(buf, n, "-inf") : std::snprintf(buf, n, "%.1f dB", db); }
        case U_PAN: { int p = (int)std::lround(std::fabs(v) * 100.f); return p == 0 ? std::snprintf(buf, n, "C") : std::snprintf(buf, n, "%c%d%%", v < 0 ? 'L' : 'R', p); }
        case U_HZ: { float hz = expMap(v, 20.f, 20000.f); return hz >= 1000.f ? std::snprintf(buf, n, "%.2f kHz", hz / 1000.f) : std::snprintf(buf, n, "%.0f Hz", hz); }
        case U_BOOL: return std::snprintf(buf, n, v > 0.5f ? "On" : "Off");
        case U_PERCENT: return std::snprintf(buf, n, "%d%%", (int)std::lround(toNorm(d, v) * 100.f));
        case U_ENUM: {
            const bool scaled = d.key[0] == 'r' && d.key[3] == 'B' && d.idx == 1;
            int want = (int)std::lround(scaled ? std::floor(v * 6.99f) : v), k = 0; const char* s = d.labels ? d.labels : "";
            const char* st = s;
            for (const char* p = s;; p++) { if (*p == '|' || *p == 0) { if (k == want) return std::snprintf(buf, n, "%.*s", (int)(p - st), st); k++; st = p + 1; if (*p == 0) break; } }
            return std::snprintf(buf, n, "%d", want);
        }
        default: return std::snprintf(buf, n, "%.2f", v);
    }
}

}}  // namespace mdaw::params
''',
    'app/src/main/cpp/Stems.h': '''// Stems.h - разделение микса на 4 стэма (Drums / Bass / Vocals / Other) средствами DSP.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <vector>

namespace stems {

using cf = std::complex<float>;

inline void fft(std::vector<cf>& a, bool inv) {
    int n = (int)a.size();
    for (int i = 1, j = 0; i < n; i++) { int bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) std::swap(a[i], a[j]); }
    for (int len = 2; len <= n; len <<= 1) {
        float ang = 2.f * 3.14159265358979f / len * (inv ? 1 : -1); cf wl(std::cos(ang), std::sin(ang));
        for (int i = 0; i < n; i += len) { cf w(1.f, 0.f); for (int k = 0; k < len / 2; k++) { cf u = a[i + k], v = a[i + k + len / 2] * w; a[i + k] = u + v; a[i + k + len / 2] = u - v; w *= wl; } }
    }
    if (inv) for (auto& x : a) x /= (float)n;
}

constexpr int NF = 2048, HOP = 512, NB = NF / 2 + 1, MW = 17;

struct Spec { std::vector<std::vector<cf>> fr; };

inline Spec stft(const std::vector<float>& x, const std::vector<float>& win, int nFrames) {
    Spec s; s.fr.assign(nFrames, std::vector<cf>(NB)); std::vector<cf> buf(NF);
    for (int f = 0; f < nFrames; f++) {
        long long off = (long long)f * HOP - NF / 2 + HOP;
        for (int i = 0; i < NF; i++) { long long p = off + i; buf[i] = cf((p >= 0 && p < (long long)x.size() ? x[p] : 0.f) * win[i], 0.f); }
        fft(buf, false); for (int k = 0; k < NB; k++) s.fr[f][k] = buf[k];
    }
    return s;
}
inline std::vector<float> istft(const Spec& s, int len, const std::vector<float>& win) {
    std::vector<float> out(len, 0.f), norm(len, 0.f); std::vector<cf> buf(NF);
    for (size_t f = 0; f < s.fr.size(); f++) {
        for (int k = 0; k < NB; k++) buf[k] = s.fr[f][k];
        for (int k = 1; k < NF / 2; k++) buf[NF - k] = std::conj(buf[k]);
        fft(buf, true);
        long long off = (long long)f * HOP - NF / 2 + HOP;
        for (int i = 0; i < NF; i++) { long long p = off + i; if (p >= 0 && p < len) { out[p] += buf[i].real() * win[i]; norm[p] += win[i] * win[i]; } }
    }
    for (int i = 0; i < len; i++) if (norm[i] > 1e-6f) out[i] /= norm[i];
    return out;
}

inline float ramp(float x, float a, float b) { return x <= a ? 0.f : x >= b ? 1.f : (x - a) / (b - a); }

inline bool split(const std::vector<float>& l, const std::vector<float>& r, std::array<std::vector<float>, 8>& out, float sr = 48000.f) {
    int len = (int)l.size(); if (len < NF * 2) return false;
    std::vector<float> win(NF); for (int i = 0; i < NF; i++) win[i] = 0.5f - 0.5f * std::cos(2.f * 3.14159265f * i / NF);
    int nFr = (len + HOP - 1) / HOP + NF / HOP;
    Spec L = stft(l, win, nFr), R = stft(r, win, nFr);
    std::vector<std::vector<float>> mag(nFr, std::vector<float>(NB));
    for (int f = 0; f < nFr; f++) for (int k = 0; k < NB; k++) mag[f][k] = std::abs(L.fr[f][k]) + std::abs(R.fr[f][k]);
    std::vector<std::vector<float>> H(nFr, std::vector<float>(NB)), P = H;
    std::vector<float> tmp(MW);
    for (int f = 0; f < nFr; f++) for (int k = 0; k < NB; k++) {
        int c = 0; for (int d = -MW / 2; d <= MW / 2; d++) { int ff = std::max(0, std::min(nFr - 1, f + d)); tmp[c++] = mag[ff][k]; }
        std::nth_element(tmp.begin(), tmp.begin() + MW / 2, tmp.end()); H[f][k] = tmp[MW / 2];
    }
    for (int f = 0; f < nFr; f++) for (int k = 0; k < NB; k++) {
        int c = 0; for (int d = -MW / 2; d <= MW / 2; d++) { int kk = std::max(0, std::min(NB - 1, k + d)); tmp[c++] = mag[f][kk]; }
        std::nth_element(tmp.begin(), tmp.begin() + MW / 2, tmp.end()); P[f][k] = tmp[MW / 2];
    }
    Spec o[4][2]; for (int s = 0; s < 4; s++) for (int c = 0; c < 2; c++) o[s][c].fr.assign(nFr, std::vector<cf>(NB));
    for (int f = 0; f < nFr; f++) for (int k = 0; k < NB; k++) {
        float h2 = H[f][k] * H[f][k], p2 = P[f][k] * P[f][k], den = h2 + p2 + 1e-12f, mh = h2 / den, mp = p2 / den;
        float hz = k * sr / NF;
        float fb = 1.f - ramp(hz, 150.f, 260.f);
        cf a = L.fr[f][k], b = R.fr[f][k];
        float sum = std::abs(a + b), dif = std::abs(a - b), cen = std::max(0.f, 1.f - dif / (sum + 1e-9f)); cen *= cen;
        float band = ramp(hz, 180.f, 320.f) * (1.f - ramp(hz, 4500.f, 8000.f));
        float vw = cen * band;
        float w[4] = {mp, mh * fb, mh * (1.f - fb) * vw, mh * (1.f - fb) * (1.f - vw)};
        for (int s = 0; s < 4; s++) { o[s][0].fr[f][k] = a * w[s]; o[s][1].fr[f][k] = b * w[s]; }
    }
    for (int s = 0; s < 4; s++) { out[s * 2] = istft(o[s][0], len, win); out[s * 2 + 1] = istft(o[s][1], len, win); }
    return true;
}

}  // namespace stems
''',
    'app/src/main/cpp/Strudel.h': '''// Strudel.h - live-coding паттерн-движок TreeDAW (без зависимостей от Android).
#pragma once
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <memory>
#include <numeric>
#include <string>
#include <vector>

namespace strudel {

struct Ev { double t0, t1; std::string name; int srcS, srcE; };

struct Node;
using NP = std::shared_ptr<Node>;
enum NT { N_ATOM, N_REST, N_SEQ, N_STACK, N_ALT, N_FAST, N_SLOW, N_REV, N_DEGRADE };
struct Node {
    NT type = N_REST; std::string text; int srcS = 0, srcE = 0;
    std::vector<NP> kids; std::vector<double> weights;
    double factor = 1.0, prob = 0.5; uint32_t seed = 0;
};

inline uint32_t hash32(uint32_t x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; x ^= x >> 16; return x; }

// ----------------------------------------------------------------- парсер мини-нотации
class Mini {
public:
    Mini(const std::string& s, int base) : s_(s), base_(base) {}
    NP parse(std::string& err) {
        NP n = parseStack(err);
        if (err.empty() && i_ < s_.size()) err = "unexpected '" + std::string(1, s_[i_]) + "' in pattern";
        return n;
    }
private:
    const std::string& s_; int base_; size_t i_ = 0; uint32_t seedCtr_ = 1;
    void ws() { while (i_ < s_.size() && std::isspace((unsigned char)s_[i_])) i_++; }
    static NP mk(NT t) { auto n = std::make_shared<Node>(); n->type = t; return n; }
    NP parseStack(std::string& err) {
        std::vector<NP> parts; parts.push_back(parseSeq(err)); if (!err.empty()) return nullptr;
        ws();
        while (i_ < s_.size() && s_[i_] == ',') { i_++; parts.push_back(parseSeq(err)); if (!err.empty()) return nullptr; ws(); }
        if (parts.size() == 1) return parts[0];
        NP st = mk(N_STACK); st->kids = parts; return st;
    }
    NP parseSeq(std::string& err) {
        NP seq = mk(N_SEQ);
        for (;;) {
            ws();
            if (i_ >= s_.size() || s_[i_] == ']' || s_[i_] == '>' || s_[i_] == ',') break;
            double w = 1.0; int rep = 1;
            NP t = parseTerm(err, w, rep); if (!err.empty()) return nullptr;
            for (int r = 0; r < rep; r++) { seq->kids.push_back(t); seq->weights.push_back(w); }
        }
        if (seq->kids.empty()) { return mk(N_REST); }
        return seq;
    }
    bool number(double& v) {
        size_t st = i_; if (i_ < s_.size() && (s_[i_] == '-' || s_[i_] == '+')) i_++;
        bool dot = false; size_t ds = i_;
        while (i_ < s_.size() && (std::isdigit((unsigned char)s_[i_]) || (!dot && s_[i_] == '.'))) { if (s_[i_] == '.') dot = true; i_++; }
        if (i_ == ds) { i_ = st; return false; }
        v = std::atof(s_.substr(st, i_ - st).c_str()); return true;
    }
    NP parseTerm(std::string& err, double& weight, int& rep) {
        NP node;
        char c = s_[i_];
        if (c == '[') {
            i_++; node = parseStack(err); if (!err.empty()) return nullptr; ws();
            if (i_ >= s_.size() || s_[i_] != ']') { err = "missing ']'"; return nullptr; } i_++;
        } else if (c == '<') {
            i_++; NP inner = parseSeq(err); if (!err.empty()) return nullptr; ws();
            if (i_ >= s_.size() || s_[i_] != '>') { err = "missing '>'"; return nullptr; } i_++;
            NP alt = mk(N_ALT);
            if (inner->type == N_SEQ) alt->kids = inner->kids; else alt->kids.push_back(inner);
            node = alt;
        } else if (c == '~' || c == '-') {
            i_++; node = mk(N_REST);
        } else if (std::isalnum((unsigned char)c) || c == '#' || c == '.') {
            size_t st = i_;
            while (i_ < s_.size() && (std::isalnum((unsigned char)s_[i_]) || s_[i_] == '#' || s_[i_] == '_' || s_[i_] == '.' || (s_[i_] == '-' && i_ > st && std::isdigit((unsigned char)s_[i_ + 1 < s_.size() ? i_ + 1 : i_])))) i_++;
            if (i_ == st) { err = "bad character '" + std::string(1, c) + "'"; return nullptr; }
            node = mk(N_ATOM); node->text = s_.substr(st, i_ - st); node->srcS = base_ + (int)st; node->srcE = base_ + (int)i_;
        } else { err = "unexpected '" + std::string(1, c) + "'"; return nullptr; }
        for (;;) {
            if (i_ >= s_.size()) break;
            char m = s_[i_];
            if (m == '*' || m == '/') {
                i_++; double v; if (!number(v) || v <= 0) { err = "number expected after '" + std::string(1, m) + "'"; return nullptr; }
                NP f = mk(m == '*' ? N_FAST : N_SLOW); f->factor = v; f->kids.push_back(node); node = f;
            } else if (m == '!') {
                i_++; double v; if (number(v)) rep = std::max(1, (int)v); else rep = rep + 1;
            } else if (m == '@') {
                i_++; double v; if (!number(v) || v <= 0) { err = "weight expected after '@'"; return nullptr; } weight = v;
            } else if (m == '?') {
                i_++; double v = 0.5; number(v);
                NP d = mk(N_DEGRADE); d->prob = v; d->seed = hash32(seedCtr_++ * 2654435761u); d->kids.push_back(node); node = d;
            } else if (m == '(') {
                i_++; double k, n, rot = 0; ws();
                if (!number(k)) { err = "euclid: bad k"; return nullptr; } ws(); if (i_ < s_.size() && s_[i_] == ',') i_++; ws();
                if (!number(n) || n < 1 || n > 64) { err = "euclid: bad steps"; return nullptr; } ws();
                if (i_ < s_.size() && s_[i_] == ',') { i_++; ws(); number(rot); } ws();
                if (i_ >= s_.size() || s_[i_] != ')') { err = "missing ')'"; return nullptr; } i_++;
                node = euclid(node, (int)k, (int)n, (int)rot);
            } else break;
        }
        return node;
    }
    static NP euclid(NP child, int k, int n, int rot) {
        std::vector<bool> pat(n, false);
        for (int i = 0; i < n; i++) pat[i] = k > 0 && ((i * k) % n) < k;
        NP seq = mk(N_SEQ);
        for (int i = 0; i < n; i++) { seq->kids.push_back(pat[(((i + rot) % n) + n) % n] ? child : mk(N_REST)); seq->weights.push_back(1.0); }
        return seq;
    }
};
// ----------------------------------------------------------------- запрос событий (по времени начала)
inline void query(const NP& n, double a, double b, std::vector<Ev>& out);

inline void querySeqCycle(const Node& n, long long c, double a, double b, std::vector<Ev>& out) {
    double W = 0; for (double w : n.weights) W += w; if (W <= 0) return;
    double off = 0;
    for (size_t i = 0; i < n.kids.size(); i++) {
        double s = c + off / W, e = c + (off + n.weights[i]) / W; off += n.weights[i];
        if (e <= a || s >= b) continue;
        std::vector<Ev> tmp; query(n.kids[i], (double)c, (double)c + 1.0, tmp);
        for (auto& ev : tmp) {
            Ev m = ev; m.t0 = s + (ev.t0 - c) * (e - s); m.t1 = s + (ev.t1 - c) * (e - s);
            if (m.t0 >= a - 1e-9 && m.t0 < b - 1e-9) out.push_back(m);
        }
    }
}

inline void query(const NP& n, double a, double b, std::vector<Ev>& out) {
    if (!n || b <= a) return;
    long long c0 = (long long)std::floor(a + 1e-9), c1 = (long long)std::ceil(b - 1e-9);
    switch (n->type) {
        case N_REST: break;
        case N_ATOM: for (long long c = c0; c < c1; c++) if (c >= a - 1e-9 && c < b - 1e-9) out.push_back({(double)c, (double)c + 1.0, n->text, n->srcS, n->srcE}); break;
        case N_SEQ: for (long long c = c0; c < c1; c++) querySeqCycle(*n, c, a, b, out); break;
        case N_STACK: for (auto& k : n->kids) query(k, a, b, out); break;
        case N_ALT: {
            long long cnt = (long long)n->kids.size(); if (!cnt) break;
            for (long long c = c0; c < c1; c++) {
                long long k = ((c % cnt) + cnt) % cnt, inner = (c - k) / cnt;
                std::vector<Ev> tmp; query(n->kids[k], (double)inner, (double)inner + 1.0, tmp);
                for (auto& ev : tmp) { Ev m = ev; m.t0 = c + (ev.t0 - inner); m.t1 = c + (ev.t1 - inner); if (m.t0 >= a - 1e-9 && m.t0 < b - 1e-9) out.push_back(m); }
            }
            break;
        }
        case N_FAST: case N_SLOW: {
            double f = n->type == N_FAST ? n->factor : 1.0 / n->factor;
            std::vector<Ev> tmp; query(n->kids[0], a * f, b * f, tmp);
            for (auto& ev : tmp) { Ev m = ev; m.t0 = ev.t0 / f; m.t1 = ev.t1 / f; if (m.t0 >= a - 1e-9 && m.t0 < b - 1e-9) out.push_back(m); }
            break;
        }
        case N_REV: {
            for (long long c = c0; c < c1; c++) {
                std::vector<Ev> tmp; query(n->kids[0], (double)c, (double)c + 1.0, tmp);
                for (auto& ev : tmp) { Ev m = ev; m.t0 = c + (c + 1.0 - ev.t1); m.t1 = c + (c + 1.0 - ev.t0); if (m.t0 >= a - 1e-9 && m.t0 < b - 1e-9) out.push_back(m); }
            }
            break;
        }
        case N_DEGRADE: {
            std::vector<Ev> tmp; query(n->kids[0], a, b, tmp);
            for (auto& ev : tmp) {
                uint32_t h = hash32(n->seed ^ hash32((uint32_t)(int64_t)std::llround(ev.t0 * 1024.0)));
                if ((h & 0xFFFF) / 65536.0 >= n->prob) out.push_back(ev);
            }
            break;
        }
    }
}

inline int period(const NP& n) {
    if (!n) return 1;
    int p = 1;
    if (n->type == N_ALT) p = (int)n->kids.size();
    for (auto& k : n->kids) { int q = period(k); p = std::lcm(p, q); if (p > 16) return 16; }
    if (n->type == N_SLOW) p = (int)std::min<double>(16, std::ceil(p * n->factor));
    return std::max(1, std::min(p, 16));
}

struct Note { float start, len; int pitch, vel; int srcS, srcE; };
struct Result {
    bool ok = false; std::string error;
    int cycles = 1;
    float lenBeats = 4.f;
    int voice = -1;
    int shape = 0;
    float gain = 1.f;
    float lpf = -1.f, hpf = -1.f;
    bool lpfMod = false; float modLo = 0.f, modHi = 0.f, modCycles = 1.f; int modShape = 0;
    std::vector<Note> notes;
};

inline int drumPitch(const std::string& n) {
    static const struct { const char* k; int p; } T[] = {
        {"bd", 36}, {"kick", 36}, {"808", 37}, {"sn", 38}, {"sd", 38}, {"snare", 38}, {"sn2", 39}, {"cp", 40}, {"clap", 40}, {"rm", 41}, {"rim", 41},
        {"hh", 42}, {"ch", 42}, {"oh", 43}, {"sh", 44}, {"shaker", 44}, {"cy", 45}, {"cr", 45}, {"crash", 45}, {"lt", 46}, {"mt", 47}, {"ht", 48},
        {"cb", 49}, {"cow", 49}, {"cg", 50}, {"fx", 51}, {"zap", 51}};
    for (auto& e : T) if (n == e.k) return e.p;
    return -1;
}
inline int notePitch(const std::string& s0, bool offsetMode) {
    std::string s; for (char c : s0) s += (char)std::tolower((unsigned char)c);
    if (s.empty()) return -1;
    if (std::isdigit((unsigned char)s[0]) || s[0] == '-') {
        double v = std::atof(s.c_str()); return offsetMode ? 48 + (int)std::lround(v) : (int)std::lround(v);
    }
    static const int base[7] = {9, 11, 0, 2, 4, 5, 7};
    if (s[0] < 'a' || s[0] > 'g') return -1;
    int semi = base[s[0] - 'a']; size_t i = 1;
    while (i < s.size() && (s[i] == '#' || s[i] == 's' || s[i] == 'b' || s[i] == 'f')) { semi += (s[i] == '#' || s[i] == 's') ? 1 : -1; i++; }
    int oct = 3; if (i < s.size()) { if (!(std::isdigit((unsigned char)s[i]) || s[i] == '-')) return -1; oct = std::atoi(s.c_str() + i); }
    return 12 * (oct + 1) + semi;
}
struct Lex {
    const std::string& s; size_t i = 0;
    explicit Lex(const std::string& str) : s(str) {}
    void ws() { for (;;) { while (i < s.size() && std::isspace((unsigned char)s[i])) i++; if (i + 1 < s.size() && s[i] == '/' && s[i + 1] == '/') { while (i < s.size() && s[i] != '\\n') i++; } else break; } }
    bool eof() { ws(); return i >= s.size(); }
};

inline Result compile(const std::string& code) {
    Result R; Lex L(code);
    std::string kind; NP root; bool offsetMode = false; bool drums = false;
    L.ws();
    size_t st = L.i; while (L.i < code.size() && (std::isalpha((unsigned char)code[L.i]) || code[L.i] == '_')) L.i++;
    kind = code.substr(st, L.i - st);
    if (kind != "s" && kind != "sound" && kind != "note" && kind != "n") { R.error = "start with s(\\"...\\"), note(\\"...\\") or n(\\"...\\")"; return R; }
    L.ws(); if (L.i >= code.size() || code[L.i] != '(') { R.error = "'(' expected after " + kind; return R; } L.i++; L.ws();
    if (L.i >= code.size() || (code[L.i] != '"' && code[L.i] != '\\'' && code[L.i] != '`')) { R.error = "pattern string expected"; return R; }
    char q = code[L.i++]; size_t ps = L.i; while (L.i < code.size() && code[L.i] != q) L.i++;
    if (L.i >= code.size()) { R.error = "unterminated string"; return R; }
    std::string pat = code.substr(ps, L.i - ps); L.i++; L.ws();
    if (L.i >= code.size() || code[L.i] != ')') { R.error = "')' expected"; return R; } L.i++;
    std::string err; { Mini m(pat, (int)ps); root = m.parse(err); } if (!err.empty()) { R.error = err; return R; }
    offsetMode = kind == "n"; drums = kind == "s" || kind == "sound";
    int addSemi = 0;
    for (;;) {
        L.ws(); if (L.i >= code.size()) break;
        if (code[L.i] == ';') { L.i++; continue; }
        if (code[L.i] != '.') { R.error = "'.' expected near position " + std::to_string(L.i); return R; }
        L.i++; size_t ms = L.i; while (L.i < code.size() && (std::isalnum((unsigned char)code[L.i]) || code[L.i] == '_')) L.i++;
        std::string m = code.substr(ms, L.i - ms); L.ws();
        if (L.i >= code.size() || code[L.i] != '(') { R.error = "'(' expected after ." + m; return R; } L.i++;
        int depth = 1; size_t as = L.i; bool inStr = false; char sq = 0;
        while (L.i < code.size()) { char c = code[L.i]; if (inStr) { if (c == sq) inStr = false; } else if (c == '"' || c == '\\'') { inStr = true; sq = c; } else if (c == '(') depth++; else if (c == ')') { if (--depth == 0) break; } L.i++; }
        if (depth != 0) { R.error = "missing ')' in ." + m; return R; }
        std::string args = code.substr(as, L.i - as); L.i++;
        auto trim = [](std::string x) { size_t a = x.find_first_not_of(" \\t\\r\\n"), b = x.find_last_not_of(" \\t\\r\\n"); return a == std::string::npos ? std::string() : x.substr(a, b - a + 1); };
        args = trim(args);
        auto num = [&](double& v) { char* e = nullptr; v = std::strtod(args.c_str(), &e); return e != args.c_str() && trim(e).empty(); };
        auto strArg = [&](std::string& v) { if (args.size() >= 2 && (args == '"' || args == '\\'') && args.back() == args) { v = args.substr(1, args.size() - 2); return true; } return false; };
        double v = 0;
        if (m == "fast" || m == "slow") {
            if (!num(v) || v <= 0) { R.error = "." + m + "(n): positive number expected"; return R; }
            NP f = std::make_shared<Node>(); f->type = m == "fast" ? N_FAST : N_SLOW; f->factor = v; f->kids.push_back(root); root = f;
        } else if (m == "rev") {
            NP f = std::make_shared<Node>(); f->type = N_REV; f->kids.push_back(root); root = f;
        } else if (m == "add") {
            if (!num(v)) { R.error = ".add(n): number expected"; return R; } addSemi += (int)std::lround(v);
        } else if (m == "gain" || m == "velocity") {
            if (!num(v)) { R.error = "." + m + "(x): number expected"; return R; } R.gain = (float)std::max(0.0, std::min(2.0, v));
        } else if (m == "lpf" || m == "hpf" || m == "cutoff") {
            float* dst = m == "hpf" ? &R.hpf : &R.lpf;
            if (num(v)) { *dst = (float)std::max(20.0, std::min(20000.0, v)); }
            else if (m != "hpf") {
                size_t dot = args.find(".range("); std::string sh = dot == std::string::npos ? "" : args.substr(0, dot);
                if (sh != "sine" && sh != "saw" && sh != "tri" && sh != "square" && sh != "rand") { R.error = "." + m + ": number or sine.range(a,b) expected"; return R; }
                size_t e = args.find(')', dot); std::string in = args.substr(dot + 7, e - dot - 7); size_t cm = in.find(',');
                if (cm == std::string::npos) { R.error = ".range(a,b): two numbers expected"; return R; }
                R.lpfMod = true; R.modLo = (float)std::atof(in.substr(0, cm).c_str()); R.modHi = (float)std::atof(in.substr(cm + 1).c_str());
                R.modShape = sh == "sine" ? 0 : sh == "tri" ? 1 : sh == "saw" ? 2 : sh == "square" ? 3 : 4;
                size_t sl = args.find(".slow(", e); if (sl != std::string::npos) R.modCycles = (float)std::max(0.25, std::atof(args.c_str() + sl + 6));
                size_t fs = args.find(".fast(", e); if (fs != std::string::npos) R.modCycles = (float)std::max(0.03125, 1.0 / std::max(0.0001, std::atof(args.c_str() + fs + 6)));
            } else { R.error = ".hpf(x): number expected"; return R; }
        } else if (m == "s" || m == "sound" || m == "voice") {
            std::string sn; if (!strArg(sn)) { R.error = "." + m + "(\\"name\\"): string expected"; return R; }
            if (sn == "sawtooth" || sn == "saw") { R.voice = 0; R.shape = 0; } else if (sn == "square") { R.voice = 0; R.shape = 1; }
            else if (sn == "sine") { R.voice = 0; R.shape = 2; } else if (sn == "triangle" || sn == "tri") { R.voice = 0; R.shape = 3; }
            else if (sn == "fm") R.voice = 3; else if (sn == "wavetable" || sn == "wt") R.voice = 2; else if (sn == "pluck") R.voice = 6;
            else if (sn == "drums" || sn == "drum") R.voice = 4; else { R.error = "unknown voice '" + sn + "' (sawtooth square sine triangle fm wavetable pluck drums)"; return R; }
        } else if (m == "every") {
            size_t cm = args.find(','); if (cm == std::string::npos) { R.error = ".every(n, \\"rev\\")"; return R; }
            int n = std::max(2, std::atoi(args.c_str())); std::string fn = trim(args.substr(cm + 1)); if (fn.size() >= 2) fn = fn.substr(1, fn.size() - 2);
            NP alt = std::make_shared<Node>(); alt->type = N_ALT;
            NP tr = root;
            if (fn == "rev") { tr = std::make_shared<Node>(); tr->type = N_REV; tr->kids.push_back(root); }
            else if (fn.rfind("fast", 0) == 0) { tr = std::make_shared<Node>(); tr->type = N_FAST; tr->factor = std::max(1.0, std::atof(fn.c_str() + 4)); if (tr->factor <= 0) tr->factor = 2; tr->kids.push_back(root); }
            else { R.error = ".every: use \\"rev\\" or \\"fast2\\""; return R; }
            for (int i = 0; i < n - 1; i++) alt->kids.push_back(root);
            alt->kids.push_back(tr);
            NP seq = std::make_shared<Node>(); seq->type = N_SEQ; seq->kids.push_back(alt); seq->weights.push_back(1.0); root = seq;
        } else { R.error = "unknown method ." + m + "(...)"; return R; }
    }
    R.cycles = period(root); R.lenBeats = 4.f * R.cycles;
    if (R.voice < 0 && drums) { R.voice = 4; }
    std::vector<Ev> evs; query(root, 0.0, (double)R.cycles, evs);
    std::sort(evs.begin(), evs.end(), [](const Ev& a, const Ev& b) { return a.t0 < b.t0; });
    for (auto& e : evs) {
        if ((int)R.notes.size() >= 512) { R.error = "too many events (max 512)"; return R; }
        int p = R.voice == 4 ? drumPitch(e.name) : -1;
        if (p < 0) { p = notePitch(e.name, offsetMode); if (p < 0 && drums) p = drumPitch(e.name); }
        if (p < 0) { R.error = "unknown sound or note '" + e.name + "'"; R.notes.clear(); return R; }
        if (R.voice != 4) p += addSemi;
        p = std::max(0, std::min(127, p));
        float len = (float)((e.t1 - e.t0) * 4.0 * 0.92); if (R.voice == 4) len = std::min(len, 0.25f);
        R.notes.push_back({(float)(e.t0 * 4.0), std::max(0.05f, len), p, (int)std::lround(std::min(1.f, 0.8f * R.gain) * 127.f), e.srcS, e.srcE});
    }
    R.ok = true; return R;
}

}  // namespace strudel
''',
    'app/src/main/cpp/native-lib.cpp': '''// native-lib.cpp - аудиопоток Oboe (ввод/вывод 48 кГц) и JNI-мост.
#include <jni.h>
#include <oboe/Oboe.h>
#include <android/log.h>
#include <atomic>
#include <memory>
#include <mutex>
#include <vector>
#include "Engine.h"
#include "Strudel.h"

#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, "MiniDAW", __VA_ARGS__)

namespace {

using namespace mdaw;

class AudioIO : public oboe::AudioStreamDataCallback, public oboe::AudioStreamErrorCallback {
public:
    Engine eng;
    std::shared_ptr<oboe::AudioStream> out, in;
    oboe::LatencyTuner tuner{nullptr};
    std::mutex ioMx;
    std::vector<float> inBuf;
    int inCh = 1;
    std::atomic<bool> wantIn{false};
    std::atomic<int> inErrs{0};

    void openInputLocked() {
        if (in) return;
        oboe::AudioStreamBuilder ib;
        ib.setDirection(oboe::Direction::Input)->setPerformanceMode(oboe::PerformanceMode::LowLatency)
            ->setSharingMode(oboe::SharingMode::Shared)->setFormat(oboe::AudioFormat::Float)
            ->setSampleRate(SR)->setChannelCount(1);
        if (ib.openStream(in) == oboe::Result::OK) {
            inCh = in->getChannelCount();
            inBuf.assign(4096 * std::max(1, inCh), 0.f);
            in->requestStart();
            LOGI("Input stream opened: ch=%d", inCh);
        } else {
            in.reset();
        }
    }

    void closeInputLocked() {
        if (!in) return;
        in->requestStop(); in->close(); in.reset();
        LOGI("Input stream closed");
    }

    void setInputEnabled(bool on) {
        wantIn.store(on, std::memory_order_release);
        std::lock_guard<std::mutex> lk(ioMx);
        if (on) openInputLocked(); else closeInputLocked();
    }

    bool start(bool /*canRec*/) {
        std::lock_guard<std::mutex> lk(ioMx);
        if (out) return true;
        oboe::AudioStreamBuilder ob;
        ob.setDirection(oboe::Direction::Output)->setPerformanceMode(oboe::PerformanceMode::LowLatency)
            ->setSharingMode(oboe::SharingMode::Shared)->setFormat(oboe::AudioFormat::Float)
            ->setSampleRate(SR)->setChannelCount(2)->setDataCallback(this)->setErrorCallback(this);
        auto r = ob.openStream(out);
        if (r != oboe::Result::OK) { LOGI("Out open failed: %s", oboe::convertToText(r)); return false; }
        int burst = out->getFramesPerBurst();
        out->setBufferSizeInFrames(burst * 4);
        tuner = oboe::LatencyTuner(*out);
        LOGI("Out stream: sr=%d burst=%d buf=%d", out->getSampleRate(), burst, out->getBufferSizeInFrames());
        if (wantIn.load(std::memory_order_acquire)) openInputLocked();
        return out->requestStart() == oboe::Result::OK;
    }

    void stop() {
        std::lock_guard<std::mutex> lk(ioMx);
        closeInputLocked();
        if (out) { out->requestStop(); out->close(); out.reset(); }
    }

    void ensureInput() {
        if (!wantIn.load(std::memory_order_acquire)) return;
        std::lock_guard<std::mutex> lk(ioMx);
        if (in && in->getState() == oboe::StreamState::Disconnected) closeInputLocked();
        if (!in && wantIn.load(std::memory_order_acquire)) openInputLocked();
    }

    oboe::DataCallbackResult onAudioReady(oboe::AudioStream*, void* audioData, int32_t frames) override {
        tuner.tune();
        const float* inPtr = nullptr;
        if (in && wantIn.load(std::memory_order_acquire) && in->getState() == oboe::StreamState::Started) {
            int need = frames * inCh;
            if ((int)inBuf.size() >= need) {
                auto rr = in->read(inBuf.data(), frames, 0);
                if (rr && rr.value() > 0) {
                    if (rr.value() < frames) std::memset(inBuf.data() + rr.value() * inCh, 0, sizeof(float) * (frames - rr.value()) * inCh);
                    inPtr = inBuf.data();
                } else if (!rr) {
                    inErrs.fetch_add(1, std::memory_order_relaxed);
                }
            }
        }
        eng.process((float*)audioData, frames, inPtr, inCh);
        return oboe::DataCallbackResult::Continue;
    }

    void onErrorAfterClose(oboe::AudioStream*, oboe::Result) override { start(false); }
};

AudioIO g;

}  // namespace
extern "C" {

#define JNI_FN(name) JNIEXPORT JNICALL Java_com_minidaw_app_Native_##name

jboolean JNI_FN(nativeStart)(JNIEnv*, jclass, jboolean rec) { return g.start(rec) ? JNI_TRUE : JNI_FALSE; }
void JNI_FN(nativeStop)(JNIEnv*, jclass) { g.stop(); }
void JNI_FN(nativeSetInput)(JNIEnv*, jclass, jboolean on) { g.setInputEnabled(on); }
void JNI_FN(nativeCheckInput)(JNIEnv*, jclass) { g.ensureInput(); }
jint JNI_FN(nativeXRuns)(JNIEnv*, jclass) { auto s = g.out; return s ? s->getXRunCount().value() : 0; }
jint JNI_FN(nativeScrubs)(JNIEnv*, jclass) { return g.eng.scrubCount.load(); }
void JNI_FN(buildDemo)(JNIEnv*, jclass) { g.eng.buildDemo(); }

void JNI_FN(cmd)(JNIEnv*, jclass, jint op, jint a, jint b, jint c, jfloat f1, jfloat f2) { g.eng.cmd(op, a, b, c, f1, f2); }

void JNI_FN(snapshot)(JNIEnv* env, jclass, jfloatArray arr) {
    jfloat* p = env->GetFloatArrayElements(arr, nullptr);
    if (p) { g.eng.snapshot(p); env->ReleaseFloatArrayElements(arr, p, 0); }
}

jboolean JNI_FN(setClipAudio)(JNIEnv* env, jclass, jint t, jint s, jfloatArray data, jint frames, jint ch, jint rate, jfloat bars) {
    jfloat* p = env->GetFloatArrayElements(data, nullptr);
    bool ok = p && g.eng.setClipAudio(t, s, p, frames, ch, rate, bars);
    if (p) env->ReleaseFloatArrayElements(data, p, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}

jboolean JNI_FN(setClipNotes)(JNIEnv* env, jclass, jint t, jint s, jfloatArray data, jint count, jfloat len) {
    jfloat* p = data ? env->GetFloatArrayElements(data, nullptr) : nullptr;
    bool ok = g.eng.setClipNotes(t, s, p, count, len);
    if (p) env->ReleaseFloatArrayElements(data, p, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}

jint JNI_FN(getNotes)(JNIEnv* env, jclass, jint t, jint s, jfloatArray out) {
    jsize cap = env->GetArrayLength(out);
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    int n = p ? g.eng.getNotes(t, s, p, cap) : 0;
    if (p) env->ReleaseFloatArrayElements(out, p, 0);
    return n;
}

jboolean JNI_FN(getClipInfo)(JNIEnv* env, jclass, jint t, jint s, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    bool ok = p && g.eng.getClipInfo(t, s, p);
    if (p) env->ReleaseFloatArrayElements(out, p, 0);
    return ok ? JNI_TRUE : JNI_FALSE;
}

jboolean JNI_FN(duplicateClip)(JNIEnv*, jclass, jint t, jint s, jint t2, jint s2) { return g.eng.duplicateClip(t, s, t2, s2) ? JNI_TRUE : JNI_FALSE; }
void JNI_FN(captureScene)(JNIEnv*, jclass, jint dst) { g.eng.captureScene(dst); }

jboolean JNI_FN(trackCfg)(JNIEnv* env, jclass, jint t, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    bool ok = p && g.eng.getTrackCfg(t, p);
    if (p) env->ReleaseFloatArrayElements(out, p, 0);
    return ok ? JNI_TRUE : JNI_FALSE;
}

void JNI_FN(projectCfg)(JNIEnv* env, jclass, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    if (p) { g.eng.getProjectCfg(p); env->ReleaseFloatArrayElements(out, p, 0); }
}

jboolean JNI_FN(setInstrument)(JNIEnv*, jclass, jint t, jint type) { return g.eng.setInstrument(t, type) ? JNI_TRUE : JNI_FALSE; }
jboolean JNI_FN(setEffect)(JNIEnv*, jclass, jint t, jint slot, jint type) { return g.eng.setEffect(t, slot, type) ? JNI_TRUE : JNI_FALSE; }

jboolean JNI_FN(setInstrumentSample)(JNIEnv* env, jclass, jint t, jfloatArray data, jint frames, jint ch, jint rate, jint root) {
    jfloat* p = env->GetFloatArrayElements(data, nullptr);
    bool ok = p && g.eng.setInstrumentSample(t, p, frames, ch, rate, root);
    if (p) env->ReleaseFloatArrayElements(data, p, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}

void JNI_FN(armBuffer)(JNIEnv*, jclass, jint t) { g.eng.armBuffer(t); }

jint JNI_FN(exportToFd)(JNIEnv*, jclass, jint fd, jint source, jint srcTrack, jint startScene, jdouble beats, jdouble tailSec, jboolean preFader, jboolean ignoreMute, jint bits, jboolean dither, jboolean norm) {
    RenderJob j{source, srcTrack, startScene, beats, tailSec, preFader == JNI_TRUE, ignoreMute == JNI_TRUE, bits, dither == JNI_TRUE, norm == JNI_TRUE};
    return g.eng.renderToFd(j, fd);
}

jint JNI_FN(bounce)(JNIEnv*, jclass, jint source, jint srcTrack, jint startScene, jdouble beats, jdouble tailSec, jboolean preFader, jint dstTrack, jint dstSlot) {
    RenderJob j{source, srcTrack, startScene, beats, tailSec, preFader == JNI_TRUE, false, 24, false, false};
    return g.eng.bounceToClip(j, dstTrack, dstSlot);
}

void JNI_FN(cancelRender)(JNIEnv*, jclass) { g.eng.cancel.store(true); }

jstring JNI_FN(evalStrudel)(JNIEnv* env, jclass, jstring jcode, jfloatArray meta, jfloatArray notesOut) {
    const char* c = env->GetStringUTFChars(jcode, nullptr);
    std::string code = c ? c : "";
    if (c) env->ReleaseStringUTFChars(jcode, c);
    auto R = strudel::compile(code);
    jfloat* m = env->GetFloatArrayElements(meta, nullptr);
    if (m) {
        m[0] = R.ok ? 1.f : 0.f; m[1] = R.lenBeats; m[2] = (float)R.voice; m[3] = (float)R.shape; m[4] = R.gain;
        m[5] = R.lpf; m[6] = R.hpf; m[7] = R.lpfMod ? 1.f : 0.f; m[8] = R.modLo; m[9] = R.modHi; m[10] = R.modCycles; m[11] = (float)R.modShape;
        m[12] = (float)R.notes.size();
        env->ReleaseFloatArrayElements(meta, m, 0);
    }
    jsize cap = env->GetArrayLength(notesOut) / 6;
    jfloat* np = env->GetFloatArrayElements(notesOut, nullptr);
    if (np) {
        int n = std::min<int>((int)R.notes.size(), cap);
        for (int i = 0; i < n; i++) {
            np[i * 6] = R.notes[i].start; np[i * 6 + 1] = R.notes[i].len; np[i * 6 + 2] = (float)R.notes[i].pitch;
            np[i * 6 + 3] = (float)R.notes[i].vel; np[i * 6 + 4] = (float)R.notes[i].srcS; np[i * 6 + 5] = (float)R.notes[i].srcE;
        }
        env->ReleaseFloatArrayElements(notesOut, np, 0);
    }
    return env->NewStringUTF(R.error.c_str());
}

void JNI_FN(analyzerSetEnabled)(JNIEnv*, jclass, jboolean on) { g.eng.analyzerOn.store(on == JNI_TRUE, std::memory_order_relaxed); }

void JNI_FN(analyzerStats)(JNIEnv* env, jclass, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    if (p) { g.eng.analyzerStats(p); env->ReleaseFloatArrayElements(out, p, 0); }
}
void JNI_FN(analyzerScope)(JNIEnv* env, jclass, jfloatArray l, jfloatArray r, jint n) {
    jfloat* lp = env->GetFloatArrayElements(l, nullptr); jfloat* rp = env->GetFloatArrayElements(r, nullptr);
    if (lp && rp) g.eng.analyzerScope(lp, rp, n);
    if (lp) env->ReleaseFloatArrayElements(l, lp, 0); if (rp) env->ReleaseFloatArrayElements(r, rp, 0);
}
void JNI_FN(analyzerReset)(JNIEnv*, jclass) { g.eng.analyzerReset(); }

jboolean JNI_FN(splitStems)(JNIEnv* env, jclass, jint t, jint s, jintArray dst) {
    jint* p = env->GetIntArrayElements(dst, nullptr);
    bool ok = p && g.eng.splitStems(t, s, p);
    if (p) env->ReleaseIntArrayElements(dst, p, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}
jint JNI_FN(waveform)(JNIEnv* env, jclass, jint t, jint s, jint bins, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    int n = p ? g.eng.waveform(t, s, bins, p) : 0;
    if (p) env->ReleaseFloatArrayElements(out, p, 0);
    return n;
}
jboolean JNI_FN(setArrangement)(JNIEnv* env, jclass, jfloatArray pl, jint nP, jfloatArray ln, jint lf) {
    jfloat* pp = env->GetFloatArrayElements(pl, nullptr); jfloat* lp = env->GetFloatArrayElements(ln, nullptr);
    bool ok = pp && lp && g.eng.setArrangement(pp, nP, lp, lf);
    if (pp) env->ReleaseFloatArrayElements(pl, pp, JNI_ABORT); if (lp) env->ReleaseFloatArrayElements(ln, lp, JNI_ABORT);
    return ok ? JNI_TRUE : JNI_FALSE;
}
void JNI_FN(setArrExportStart)(JNIEnv*, jclass, jdouble b) { g.eng.arrExportStart.store(b); }
jint JNI_FN(pollArrEvents)(JNIEnv* env, jclass, jfloatArray out) {
    jfloat* p = env->GetFloatArrayElements(out, nullptr);
    int n = p ? g.eng.pollArrEvents(p, env->GetArrayLength(out) / 3) : 0;
    if (p) env->ReleaseFloatArrayElements(out, p, 0);
    return n;
}

}  // extern "C"
''',
    'app/src/main/cpp/treedaw_api.h': '''// treedaw_api.h - плоский C API для внешних оболочек, тестов и CLI.
#pragma once
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct td_engine td_engine;

td_engine* td_create(int load_demo);
void td_destroy(td_engine* e);

void td_process(td_engine* e, float* out_stereo, int frames, const float* in, int in_ch);
void td_cmd(td_engine* e, int op, int a, int b, int c, float f1, float f2);
void td_snapshot(td_engine* e, float* out_snap);

int td_set_clip_audio(td_engine* e, int t, int s, const float* interleaved, int frames, int ch, int rate, float bars);
int td_set_clip_notes(td_engine* e, int t, int s, const float* data, int count, float len_beats);
int td_get_notes(td_engine* e, int t, int s, float* out, int cap_floats);
int td_get_clip_info(td_engine* e, int t, int s, float* out_24);
int td_duplicate_clip(td_engine* e, int t, int s, int t2, int s2);
void td_capture_scene(td_engine* e, int dst);

int td_track_cfg(td_engine* e, int t, float* out_176);
void td_project_cfg(td_engine* e, float* out_64);
int td_set_instrument(td_engine* e, int t, int type);
int td_set_effect(td_engine* e, int t, int slot, int type);
int td_set_instrument_sample(td_engine* e, int t, const float* interleaved, int frames, int ch, int rate, int root);
void td_arm_buffer(td_engine* e, int t);

int td_waveform(td_engine* e, int t, int s, int bins, float* out);
int td_split_stems(td_engine* e, int t, int s, const int* dst4);
int td_set_arrangement(td_engine* e, const float* places, int n_places, const float* lanes, int lane_floats);
int td_poll_arr_events(td_engine* e, float* out, int max_ev);

void td_analyzer_set_enabled(td_engine* e, int on);
void td_analyzer_stats(td_engine* e, float* out_4);
void td_analyzer_scope(td_engine* e, float* l, float* r, int n);
void td_analyzer_reset(td_engine* e);

int td_export_fd(td_engine* e, int fd, int source, int src_track, int start_scene, double beats, double tail_sec, int pre_fader, int ignore_mute, int bits, int dither, int norm);
int td_bounce(td_engine* e, int source, int src_track, int start_scene, double beats, double tail_sec, int pre_fader, int dst_track, int dst_slot);
void td_cancel_render(td_engine* e);

int td_eval_strudel(const char* code, float* meta_16, float* notes_out, int max_notes, char* err_out, int err_cap);
int td_param_count(int scope);
int td_param_format(int scope, int idx, float value, char* buf, int cap);
const char* td_param_name(int scope, int idx);
const char* td_param_hint(int scope, int idx);

#ifdef __cplusplus
}
#endif
''',

    'app/src/main/cpp/treedaw_api.cpp': '''// treedaw_api.cpp - реализация плоского C API поверх mdaw::Engine.
#include "treedaw_api.h"
#include "Engine.h"
#include "Params.h"
#include "Strudel.h"
#include <cstdio>
#include <cstring>

struct td_engine { mdaw::Engine eng; };

extern "C" {

td_engine* td_create(int load_demo) {
    auto* e = new td_engine();
    if (load_demo) e->eng.buildDemo();
    return e;
}
void td_destroy(td_engine* e) { delete e; }

void td_process(td_engine* e, float* out, int frames, const float* in, int in_ch) { if (e) e->eng.process(out, frames, in, in_ch); }
void td_cmd(td_engine* e, int op, int a, int b, int c, float f1, float f2) { if (e) e->eng.cmd(op, a, b, c, f1, f2); }
void td_snapshot(td_engine* e, float* out) { if (e) e->eng.snapshot(out); }

int td_set_clip_audio(td_engine* e, int t, int s, const float* d, int f, int ch, int r, float b) { return e && e->eng.setClipAudio(t, s, d, f, ch, r, b); }
int td_set_clip_notes(td_engine* e, int t, int s, const float* d, int c, float l) { return e && e->eng.setClipNotes(t, s, d, c, l); }
int td_get_notes(td_engine* e, int t, int s, float* o, int cap) { return e ? e->eng.getNotes(t, s, o, cap) : 0; }
int td_get_clip_info(td_engine* e, int t, int s, float* o) { return e && e->eng.getClipInfo(t, s, o); }
int td_duplicate_clip(td_engine* e, int t, int s, int t2, int s2) { return e && e->eng.duplicateClip(t, s, t2, s2); }
void td_capture_scene(td_engine* e, int dst) { if (e) e->eng.captureScene(dst); }

int td_track_cfg(td_engine* e, int t, float* o) { return e && e->eng.getTrackCfg(t, o); }
void td_project_cfg(td_engine* e, float* o) { if (e) e->eng.getProjectCfg(o); }
int td_set_instrument(td_engine* e, int t, int type) { return e && e->eng.setInstrument(t, type); }
int td_set_effect(td_engine* e, int t, int slot, int type) { return e && e->eng.setEffect(t, slot, type); }
int td_set_instrument_sample(td_engine* e, int t, const float* d, int f, int ch, int r, int root) { return e && e->eng.setInstrumentSample(t, d, f, ch, r, root); }
void td_arm_buffer(td_engine* e, int t) { if (e) e->eng.armBuffer(t); }

int td_waveform(td_engine* e, int t, int s, int bins, float* o) { return e ? e->eng.waveform(t, s, bins, o) : 0; }
int td_split_stems(td_engine* e, int t, int s, const int* dst4) { return e && e->eng.splitStems(t, s, dst4); }
int td_set_arrangement(td_engine* e, const float* pl, int nP, const float* ln, int lf) { return e && e->eng.setArrangement(pl, nP, ln, lf); }
int td_poll_arr_events(td_engine* e, float* o, int max_ev) { return e ? e->eng.pollArrEvents(o, max_ev) : 0; }

void td_analyzer_set_enabled(td_engine* e, int on) { if (e) e->eng.analyzerOn.store(on != 0); }
void td_analyzer_stats(td_engine* e, float* o) { if (e) e->eng.analyzerStats(o); }
void td_analyzer_scope(td_engine* e, float* l, float* r, int n) { if (e) e->eng.analyzerScope(l, r, n); }
void td_analyzer_reset(td_engine* e) { if (e) e->eng.analyzerReset(); }

int td_export_fd(td_engine* e, int fd, int src, int st, int ss, double b, double tail, int pre, int ign, int bits, int dith, int norm) {
    if (!e) return -1;
    mdaw::RenderJob j{src, st, ss, b, tail, pre != 0, ign != 0, bits, dith != 0, norm != 0};
    return e->eng.renderToFd(j, fd);
}
int td_bounce(td_engine* e, int src, int st, int ss, double b, double tail, int pre, int dt, int ds) {
    if (!e) return -1;
    mdaw::RenderJob j{src, st, ss, b, tail, pre != 0, false, 24, false, false};
    return e->eng.bounceToClip(j, dt, ds);
}
void td_cancel_render(td_engine* e) { if (e) e->eng.cancel.store(true); }

int td_eval_strudel(const char* code, float* m, float* notes, int max_n, char* err, int err_cap) {
    auto R = strudel::compile(code ? code : "");
    if (m) {
        m[0] = R.ok ? 1.f : 0.f; m[1] = R.lenBeats; m[2] = (float)R.voice; m[3] = (float)R.shape; m[4] = R.gain;
        m[5] = R.lpf; m[6] = R.hpf; m[7] = R.lpfMod ? 1.f : 0.f; m[8] = R.modLo; m[9] = R.modHi; m[10] = R.modCycles; m[11] = (float)R.modShape;
        m[12] = (float)R.notes.size();
    }
    if (notes && max_n > 0) {
        int n = std::min<int>((int)R.notes.size(), max_n);
        for (int i = 0; i < n; i++) {
            notes[i * 6] = R.notes[i].start; notes[i * 6 + 1] = R.notes[i].len; notes[i * 6 + 2] = (float)R.notes[i].pitch;
            notes[i * 6 + 3] = (float)R.notes[i].vel; notes[i * 6 + 4] = (float)R.notes[i].srcS; notes[i * 6 + 5] = (float)R.notes[i].srcE;
        }
    }
    if (err && err_cap > 0) std::snprintf(err, err_cap, "%s", R.error.c_str());
    return R.ok ? 1 : 0;
}

int td_param_count(int scope) { return mdaw::params::count(scope); }
int td_param_format(int scope, int idx, float v, char* buf, int cap) {
    const auto* d = mdaw::params::find(scope, idx);
    return d && buf && cap > 0 ? mdaw::params::format(*d, v, buf, cap) : 0;
}
const char* td_param_name(int scope, int idx) { const auto* d = mdaw::params::find(scope, idx); return d ? d->name : ""; }
const char* td_param_hint(int scope, int idx) { const auto* d = mdaw::params::find(scope, idx); return d ? d->hint : ""; }

}  // extern "C"
''',
    'app/src/main/java/com/minidaw/app/ArrangeUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

data class Placement(val track: Int, val scene: Int, val start: Float, val len: Float)
data class AutoPt(val beat: Float, val value: Float)

class ArrState {
    var active by mutableStateOf(false)
    var recording by mutableStateOf(false)
    var bars by mutableIntStateOf(32)
    var snap by mutableFloatStateOf(1f)
    var zoom by mutableFloatStateOf(1f)
    var autoTrack by mutableIntStateOf(-1)
    var autoParam by mutableIntStateOf(0)
    val places = mutableStateListOf<Placement>()
    val lanes = mutableStateMapOf<Pair<Int, Int>, SnapshotStateList<AutoPt>>()
    var rev by mutableIntStateOf(0)
    val openRec = HashMap<Int, Pair<Int, Float>>()
}

private val AUTO_NAMES = listOf("Volume", "Pan", "Send A", "Send B", "Cutoff")

fun UiState.pushArrangement() {
    val pl = FloatArray(arr.places.size * 4)
    arr.places.forEachIndexed { i, p -> pl[i * 4] = p.track.toFloat(); pl[i * 4 + 1] = p.scene.toFloat(); pl[i * 4 + 2] = p.start; pl[i * 4 + 3] = p.len }
    val lf = ArrayList<Float>()
    for ((k, pts) in arr.lanes) if (pts.isNotEmpty()) {
        lf.add(k.first.toFloat()); lf.add(k.second.toFloat()); lf.add(pts.size.toFloat())
        for (p in pts) { lf.add(p.beat); lf.add(p.value) }
    }
    Native.setArrangement(pl, arr.places.size, lf.toFloatArray(), lf.size)
    arr.rev++
}

fun UiState.arrSetActive(on: Boolean) { arr.active = on; if (on) arr.recording = false; Native.c(Native.OP_ARR_ON, if (on) 1 else 0) }
fun UiState.arrSetRecord(on: Boolean) {
    arr.recording = on
    if (on) {
        arr.active = false; Native.c(Native.OP_ARR_REC, 1); arr.openRec.clear()
        val b = snap
        for (t in tracks) if (!t.isGroup && t.playing >= 0) arr.openRec[t.id] = t.playing to b
        if (!playing) Native.c(Native.OP_PLAY)
    } else {
        val b = snap
        for ((tid, pr) in arr.openRec) { val l = b - pr.second; if (l > 0.05f) arr.places.add(Placement(tid, pr.first, pr.second, l)) }
        arr.openRec.clear(); Native.c(Native.OP_ARR_REC, 0); pushArrangement()
    }
}
fun UiState.arrSeek(beat: Float) { Native.c(Native.OP_SEEK, f1 = max(0f, beat)) }

fun UiState.pollArrEvents() {
    val buf = FloatArray(192); val n = Native.pollArrEvents(buf)
    if (n <= 0) return
    var changed = false
    for (i in 0 until n) {
        val tid = buf[i * 3].toInt(); val slot = buf[i * 3 + 1].toInt(); val b = buf[i * 3 + 2]
        val prev = arr.openRec.remove(tid)
        if (prev != null) { val l = b - prev.second; if (l > 0.05f) { arr.places.add(Placement(tid, prev.first, prev.second, l)); changed = true } }
        if (slot >= 0) arr.openRec[tid] = slot to b
    }
    if (changed) pushArrangement()
}

fun UiState.arrRecordAuto(tid: Int, param: Int, raw: Float) {
    if (!arr.recording || param !in 0..4) return
    val v = if (param == 1) (raw + 1f) / 2f else raw
    val b = snap; val list = arr.lanes.getOrPut(tid to param) { mutableStateListOf() }
    val i = list.indexOfFirst { abs(it.beat - b) < 0.06f }
    if (i >= 0) list[i] = AutoPt(b, v) else list.add(AutoPt(b, v))
    list.sortBy { it.beat }; pushArrangement()
}

fun UiState.captureArrToScene(beat: Float) {
    val dst = sceneCount; if (dst >= Native.MAX_SCENES) return
    for (p in arr.places) if (beat >= p.start && beat < p.start + p.len) Native.duplicateClip(p.track, p.scene, p.track, dst)
    Native.c(Native.OP_SCENE_BPM, dst, f1 = bpm)
    sceneCount = dst + 1; message = "Captured to scene ${dst + 1}"
}

private fun snapB(b: Float, s: Float) = if (s <= 0f) b else (b / s).roundToInt() * s
@Composable
fun ArrangeView(ui: UiState, modifier: Modifier = Modifier) {
    val vis = ui.visible()
    val totalBeats = ui.arr.bars * 4f
    val beatDp = 18.dp * ui.arr.zoom
    val dens = LocalDensity.current
    val beatPx = with(dens) { beatDp.toPx() }
    val rowPx = with(dens) { ROW_H.toPx() }
    val hs = rememberScrollState()
    var lastPos by remember { mutableFloatStateOf(0f) }

    Column(modifier.background(Pal.bg)) {
        Row(Modifier.fillMaxWidth().height(30.dp).background(Pal.panel).horizontalScroll(rememberScrollState()).padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            Btn("BACK TO SESSION", ui.arr.active, Modifier.width(104.dp).height(22.dp), Pal.orange) { ui.arrSetActive(!ui.arr.active) }
            Btn("REC", ui.arr.recording, Modifier.width(38.dp).height(22.dp), Pal.red) { ui.arrSetRecord(!ui.arr.recording) }
            Btn("|<", false, Modifier.width(26.dp).height(22.dp)) { ui.arrSeek(0f) }
            Chooser(listOf("Free", "1/4", "1", "4"), listOf(0f, 0.25f, 1f, 4f).indexOf(ui.arr.snap).coerceAtLeast(0), { ui.arr.snap = floatArrayOf(0f, 0.25f, 1f, 4f)[it] }, Modifier.width(54.dp))
            Chooser(listOf("16 b", "32 b", "64 b", "128 b"), listOf(16, 32, 64, 128).indexOf(ui.arr.bars).coerceAtLeast(1), { ui.arr.bars = intArrayOf(16, 32, 64, 128)[it] }, Modifier.width(58.dp))
            Btn("−", false, Modifier.width(24.dp).height(22.dp)) { ui.arr.zoom = max(0.35f, ui.arr.zoom / 1.4f) }
            Btn("+", false, Modifier.width(24.dp).height(22.dp)) { ui.arr.zoom = min(4f, ui.arr.zoom * 1.4f) }
            Btn("→Scene", false, Modifier.width(52.dp).height(22.dp), Pal.green) { ui.captureArrToScene(lastPos) }
            Btn("Clear", false, Modifier.width(42.dp).height(22.dp), Pal.red) { ui.arr.places.clear(); ui.arr.lanes.clear(); ui.pushArrangement() }
        }
        Row(Modifier.fillMaxWidth().height(18.dp)) {
            Spacer(Modifier.width(COL_W))
            Box(Modifier.weight(1f).fillMaxHeight().horizontalScroll(hs)) {
                Canvas(Modifier.width(beatDp * totalBeats).fillMaxHeight().pointerInput(beatPx) {
                    detectTapGestures(onTap = { o -> lastPos = snapB(o.x / beatPx, ui.arr.snap); ui.arrSeek(lastPos) })
                }) {
                    drawRect(Pal.panel2)
                    var b = 0f; var bar = 1
                    while (b < totalBeats) {
                        val x = b * beatPx
                        drawLine(Pal.line, Offset(x, 0f), Offset(x, size.height), 1f)
                        b += 4f; bar++
                    }
                    ui.tick; val ph = ui.snap * beatPx
                    drawLine(Pal.orange, Offset(ph, 0f), Offset(ph, size.height), 2f)
                }
            }
        }
        Row(Modifier.weight(1f).fillMaxWidth()) {
            Column(Modifier.width(COL_W).fillMaxHeight().verticalScroll(ui.arrVs)) {
                for (t in vis) {
                    val auto = ui.arr.autoTrack == t.id
                    Row(Modifier.fillMaxWidth().height(ROW_H).padding(bottom = 1.dp).background(if (ui.selTrack == t.id) Pal.panel2 else Pal.panel)
                        .clickable { ui.selTrack = t.id }.padding(horizontal = 3.dp), verticalAlignment = Alignment.CenterVertically) {
                        Box(Modifier.width(4.dp).fillMaxHeight().background(t.colorC))
                        Text(t.name, color = Pal.text, fontSize = 10.sp, maxLines = 1, modifier = Modifier.weight(1f).padding(start = 3.dp))
                        Btn("A", auto, Modifier.width(18.dp).height(18.dp), Pal.yellow) { ui.arr.autoTrack = if (auto) -1 else t.id }
                    }
                    if (auto) Box(Modifier.fillMaxWidth().height(54.dp).background(Pal.panel2).padding(2.dp), contentAlignment = Alignment.Center) {
                        Chooser(AUTO_NAMES, ui.arr.autoParam, { ui.arr.autoParam = it }, Modifier.fillMaxWidth())
                    }
                }
            }
            Box(Modifier.weight(1f).fillMaxHeight().horizontalScroll(hs).verticalScroll(ui.arrVs)) {
                val h = vis.sumOf { (if (ui.arr.autoTrack == it.id) ROW_H.value + 54f else ROW_H.value).toDouble() }.dp
                var dragIdx by remember { mutableIntStateOf(-1) }; var dragResize by remember { mutableStateOf(false) }; var dragOff by remember { mutableFloatStateOf(0f) }
                fun rowTrack(y: Float): Int {
                    var yy = 0f
                    for (t in vis) { val rh = rowPx + (if (ui.arr.autoTrack == t.id) with(dens) { 54.dp.toPx() } else 0f); if (y >= yy && y < yy + rh) return t.id; yy += rh }
                    return -1
                }
                fun hitPlace(x: Float, y: Float): Int {
                    val tid = rowTrack(y); if (tid < 0) return -1; val b = x / beatPx
                    return ui.arr.places.indexOfLast { it.track == tid && b >= it.start && b <= it.start + it.len }
                }
                Canvas(Modifier.width(beatDp * totalBeats).height(max(200f, h.value).dp)
                    .pointerInput(beatPx, ui.arr.snap, ui.selScene, ui.arr.rev) {
                        detectTapGestures(onTap = { o ->
                            val idx = hitPlace(o.x, o.y)
                            if (idx >= 0) return@detectTapGestures
                            val tid = rowTrack(o.y); val t = ui.track(tid) ?: return@detectTapGestures
                            if (t.isGroup) return@detectTapGestures
                            val sc = ui.selScene.coerceIn(0, ui.sceneCount - 1)
                            val cl = t.clips[sc]; if (cl.empty) { ui.message = "Select a non-empty clip slot in SESSION first"; return@detectTapGestures }
                            val st = snapB(o.x / beatPx, ui.arr.snap).coerceIn(0f, totalBeats - 0.25f)
                            ui.arr.places.add(Placement(tid, sc, st, max(0.25f, cl.lenBeats))); ui.pushArrangement()
                        }, onLongPress = { o -> val idx = hitPlace(o.x, o.y); if (idx >= 0) { ui.arr.places.removeAt(idx); ui.pushArrangement() } })
                    }
                    .pointerInput(beatPx, ui.arr.snap, ui.arr.rev) {
                        detectDragGestures(onDragStart = { o ->
                            dragIdx = hitPlace(o.x, o.y)
                            if (dragIdx >= 0) { val p = ui.arr.places[dragIdx]; val b = o.x / beatPx; dragResize = (p.start + p.len - b) * beatPx < 14f; dragOff = b - p.start }
                        }, onDragEnd = { dragIdx = -1; ui.pushArrangement() }) { ch, _ ->
                            ch.consume()
                            if (dragIdx in ui.arr.places.indices) {
                                val p = ui.arr.places[dragIdx]; val b = ch.position.x / beatPx
                                ui.arr.places[dragIdx] = if (dragResize) p.copy(len = max(0.25f, snapB(b - p.start, ui.arr.snap)))
                                    else p.copy(start = max(0f, snapB(b - dragOff, ui.arr.snap)))
                            }
                        }
                    }) {
                    ui.tick; ui.arr.rev
                    val laneH = with(dens) { 54.dp.toPx() }
                    val rowY = HashMap<Int, Float>()
                    var yy = 0f
                    for (t in vis) {
                        rowY[t.id] = yy
                        drawRect(Pal.panel.copy(alpha = 0.6f), Offset(0f, yy), Size(size.width, rowPx - 1f))
                        yy += rowPx
                        if (ui.arr.autoTrack == t.id) {
                            drawRect(Pal.panel2, Offset(0f, yy), Size(size.width, laneH - 1f))
                            val pts = ui.arr.lanes[t.id to ui.arr.autoParam]
                            if (pts != null && pts.isNotEmpty()) {
                                val path = Path(); val defY = yy + laneH * 0.5f
                                path.moveTo(0f, yy + laneH * (1f - pts[0].value))
                                for (pt in pts) path.lineTo(pt.beat * beatPx, yy + laneH * (1f - pt.value))
                                path.lineTo(size.width, yy + laneH * (1f - pts.last().value))
                                drawPath(path, Pal.yellow, style = Stroke(2f))
                                for (pt in pts) drawCircle(Pal.yellow, 4f, Offset(pt.beat * beatPx, yy + laneH * (1f - pt.value)))
                                if (pts.isEmpty()) drawLine(Pal.dim, Offset(0f, defY), Offset(size.width, defY), 1f)
                            }
                            yy += laneH
                        }
                    }
                    var b = 0f
                    while (b <= totalBeats) {
                        drawLine(if (b % 4f == 0f) Pal.line else Pal.line.copy(alpha = 0.25f), Offset(b * beatPx, 0f), Offset(b * beatPx, size.height), 1f)
                        b += 1f
                    }
                    for (p in ui.arr.places) {
                        val y = rowY[p.track] ?: continue; val t = ui.track(p.track) ?: continue
                        val x = p.start * beatPx; val w = max(4f, p.len * beatPx)
                        drawRect(t.colorC.copy(alpha = 0.85f), Offset(x, y + 1f), Size(w, rowPx - 3f))
                        drawRect(Color.White.copy(alpha = 0.5f), Offset(x, y + 1f), Size(w, rowPx - 3f), style = Stroke(1f))
                        drawRect(Color.White, Offset(x + w - 4f, y + 3f), Size(3f, rowPx - 7f))
                    }
                    val ph = ui.snap * beatPx
                    drawLine(Pal.orange, Offset(ph, 0f), Offset(ph, size.height), 2f)
                }
            }
        }
        val aid = ui.arr.autoTrack; val at = ui.track(aid)
        if (at != null) {
            Row(Modifier.fillMaxWidth().height(26.dp).background(Pal.panel2).padding(horizontal = 6.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("${at.name} · ${AUTO_NAMES[ui.arr.autoParam]}", color = Pal.yellow, fontSize = 10.sp)
                Btn("+ Point at playhead", false, Modifier.width(120.dp).height(20.dp), Pal.yellow) {
                    val c = at.cfg; val raw = floatArrayOf(c[3], (c[4] + 1f) / 2f, c[5], c[6], c[13])[ui.arr.autoParam]
                    val list = ui.arr.lanes.getOrPut(aid to ui.arr.autoParam) { mutableStateListOf() }
                    list.add(AutoPt(ui.snap, raw)); list.sortBy { it.beat }; ui.pushArrangement()
                }
                Btn("Clear lane", false, Modifier.width(74.dp).height(20.dp)) { ui.arr.lanes.remove(aid to ui.arr.autoParam); ui.pushArrangement() }
            }
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/AudioDecoder.kt': '''package com.minidaw.app

import android.content.Context
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.net.Uri
import android.provider.OpenableColumns
import java.io.ByteArrayOutputStream
import java.nio.ByteOrder

object AudioDecoder {
    data class Result(val data: FloatArray, val frames: Int, val channels: Int, val rate: Int, val name: String)

    fun fileName(ctx: Context, uri: Uri): String {
        ctx.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
            if (c.moveToFirst()) return c.getString(0) ?: "sample"
        }
        return uri.lastPathSegment?.substringAfterLast('/') ?: "sample"
    }

    fun decode(ctx: Context, uri: Uri, maxSeconds: Int = 90): Result? {
        val ex = MediaExtractor()
        try {
            ex.setDataSource(ctx, uri, null)
            var track = -1; var fmt: MediaFormat? = null
            for (i in 0 until ex.trackCount) {
                val f = ex.getTrackFormat(i)
                if (f.getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true) { track = i; fmt = f; break }
            }
            if (track < 0 || fmt == null) return null
            ex.selectTrack(track)
            val mime = fmt.getString(MediaFormat.KEY_MIME)!!
            val codec = MediaCodec.createDecoderByType(mime)
            codec.configure(fmt, null, null, 0)
            codec.start()
            val out = ByteArrayOutputStream(1 shl 20)
            val info = MediaCodec.BufferInfo()
            var rate = fmt.getInteger(MediaFormat.KEY_SAMPLE_RATE)
            var ch = fmt.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
            var inDone = false; var outDone = false
            val maxBytes = maxSeconds * rate * ch * 2
            while (!outDone && out.size() < maxBytes) {
                if (!inDone) {
                    val idx = codec.dequeueInputBuffer(10_000)
                    if (idx >= 0) {
                        val buf = codec.getInputBuffer(idx)!!
                        val sz = ex.readSampleData(buf, 0)
                        if (sz < 0) { codec.queueInputBuffer(idx, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM); inDone = true }
                        else { codec.queueInputBuffer(idx, 0, sz, ex.sampleTime, 0); ex.advance() }
                    }
                }
                val idx = codec.dequeueOutputBuffer(info, 10_000)
                if (idx >= 0) {
                    val buf = codec.getOutputBuffer(idx)!!
                    val arr = ByteArray(info.size); buf.position(info.offset); buf.get(arr); out.write(arr)
                    codec.releaseOutputBuffer(idx, false)
                    if ((info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0) outDone = true
                } else if (idx == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                    val of = codec.outputFormat
                    rate = of.getInteger(MediaFormat.KEY_SAMPLE_RATE); ch = of.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
                }
            }
            codec.stop(); codec.release()
            val raw = out.toByteArray()
            val sb = java.nio.ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer()
            val n = sb.remaining()
            val fl = FloatArray(n) { sb.get(it) / 32768f }
            val frames = if (ch > 0) n / ch else 0
            if (frames < 4) return null
            return Result(fl, frames, ch, rate, fileName(ctx, uri))
        } catch (_: Throwable) {
            return null
        } finally {
            try { ex.release() } catch (_: Throwable) {}
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/BrowserUi.kt': '''package com.minidaw.app

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.DocumentsContract
import android.provider.MediaStore
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

data class LibItem(val name: String, val uri: Uri, val cat: String, val ms: Long = 0)

class BrowserState {
    var cat by mutableIntStateOf(0)
    var query by mutableStateOf("")
    var tree by mutableStateOf<Uri?>(null)
    val items = mutableStateListOf<LibItem>()
    var scanning by mutableStateOf(false)
}

private val CATS = listOf("Sounds", "Drums", "Samples", "All")
private val AUDIO_EXT = setOf("wav", "mp3", "ogg", "flac", "m4a", "aac", "aif", "aiff", "opus")

fun UiState.initBrowser() {
    val p = ctx.getSharedPreferences("treedaw", Context.MODE_PRIVATE).getString("tree_uri", null)
    if (p != null) {
        val u = Uri.parse(p)
        if (ctx.contentResolver.persistedUriPermissions.any { it.uri == u && it.isReadPermission }) browser.tree = u
    }
    rescanBrowser()
}

fun UiState.setBrowserTree(uri: Uri) {
    try { ctx.contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) } catch (_: Throwable) {}
    ctx.getSharedPreferences("treedaw", Context.MODE_PRIVATE).edit().putString("tree_uri", uri.toString()).apply()
    browser.tree = uri
    rescanBrowser()
}

fun UiState.rescanBrowser() {
    if (browser.scanning) return
    browser.scanning = true
    scope.launch {
        val list = withContext(Dispatchers.IO) { scanAudio(ctx, browser.tree) }
        browser.items.clear(); browser.items.addAll(list)
        browser.scanning = false
    }
}

private fun classify(name: String, rel: String): String {
    val s = (name + " " + rel).lowercase()
    return when {
        listOf("kick", "snare", "hat", "clap", "drum", "perc", "tom", "cym", "808", "909").any { it in s } -> "Drums"
        listOf("loop", "stem", "vocal", "vox", "break", "sample", "fx", "riser", "atmos", "field").any { it in s } -> "Samples"
        else -> "Sounds"
    }
}

private fun scanAudio(ctx: Context, tree: Uri?): List<LibItem> {
    val out = ArrayList<LibItem>()
    val r = ctx.contentResolver
    if (tree != null) {
        fun walk(docId: String, rel: String, depth: Int) {
            if (depth > 4 || out.size > 600) return
            val u = DocumentsContract.buildChildDocumentsUriUsingTree(tree, docId)
            r.query(u, arrayOf(DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME, DocumentsContract.Document.COLUMN_MIME_TYPE), null, null, null)?.use { c ->
                while (c.moveToNext() && out.size <= 600) {
                    val id = c.getString(0) ?: continue
                    val nm = c.getString(1) ?: continue
                    val mime = c.getString(2) ?: ""
                    if (mime == DocumentsContract.Document.MIME_TYPE_DIR) walk(id, "$rel/$nm", depth + 1)
                    else if (mime.startsWith("audio/") || nm.substringAfterLast('.', "").lowercase() in AUDIO_EXT)
                        out.add(LibItem(nm, DocumentsContract.buildDocumentUriUsingTree(tree, id), classify(nm, rel)))
                }
            }
        }
        try { walk(DocumentsContract.getTreeDocumentId(tree), "", 0) } catch (_: Throwable) {}
    }
    if (out.isEmpty()) {
        val col = if (Build.VERSION.SDK_INT >= 29) MediaStore.Audio.Media.getContentUri(MediaStore.VOLUME_EXTERNAL) else MediaStore.Audio.Media.EXTERNAL_CONTENT_URI
        val relCol = if (Build.VERSION.SDK_INT >= 29) MediaStore.Audio.Media.RELATIVE_PATH else MediaStore.Audio.Media.DATA
        try {
            r.query(col, arrayOf(MediaStore.Audio.Media._ID, MediaStore.Audio.Media.DISPLAY_NAME, MediaStore.Audio.Media.DURATION, relCol), null, null, "${MediaStore.Audio.Media.DISPLAY_NAME} ASC")?.use { c ->
                while (c.moveToNext() && out.size <= 600) {
                    val id = c.getLong(0); val nm = c.getString(1) ?: continue; val ms = c.getLong(2); val rel = c.getString(3) ?: ""
                    out.add(LibItem(nm, Uri.withAppendedPath(col, id.toString()), classify(nm, rel), ms))
                }
            }
        } catch (_: Throwable) {}
    }
    return out
}

fun UiState.loadFromBrowser(item: LibItem) {
    val t = selectedTrack
    val s = selScene.coerceIn(0, sceneCount - 1)
    if (t == null) { message = "Select a track first"; return }
    when (t.type) {
        0 -> loadAudio(t.id, s, item.uri)
        1 -> { setInstType(t, 5); loadInstSample(t.id, item.uri); message = "Loaded into Sampler on ${t.name}" }
        else -> message = "Select an audio or MIDI track"
    }
}

@Composable
fun BrowserPane(ui: UiState, modifier: Modifier = Modifier) {
    val b = ui.browser
    val q = b.query.trim().lowercase()
    val list = b.items.filter { (b.cat == 3 || it.cat == CATS[b.cat]) && (q.isEmpty() || q in it.name.lowercase()) }
    Column(modifier.fillMaxHeight().background(Pal.panel).padding(4.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("BROWSER", color = Pal.text, fontSize = 10.sp, modifier = Modifier.weight(1f))
            Btn("Files…", false, Modifier.width(44.dp).height(20.dp)) { ui.dialog = "openFiles" }
            Btn("Folder…", false, Modifier.width(48.dp).height(20.dp)) { ui.dialog = "tree" }
            Btn("↻", false, Modifier.width(22.dp).height(20.dp)) { ui.rescanBrowser() }
        }
        Row(Modifier.fillMaxWidth().height(24.dp).background(Pal.field, RoundedCornerShape(2.dp)).padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.weight(1f)) {
                BasicTextField(value = b.query, onValueChange = { b.query = it }, singleLine = true, textStyle = TextStyle(color = Pal.text, fontSize = 11.sp), cursorBrush = SolidColor(Pal.text), modifier = Modifier.fillMaxWidth())
                if (b.query.isEmpty()) Text("Search…", color = Pal.dim, fontSize = 11.sp)
            }
            if (b.query.isNotEmpty()) Text("×", color = Pal.dim, fontSize = 13.sp, modifier = Modifier.clickable { b.query = "" }.padding(horizontal = 3.dp))
        }
        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
            CATS.forEachIndexed { i, n ->
                val cnt = if (i == 3) b.items.size else b.items.count { it.cat == n }
                Row(Modifier.fillMaxWidth().height(22.dp).background(if (b.cat == i) Pal.orange else Pal.panel2, RoundedCornerShape(2.dp))
                    .clickable { b.cat = i }.padding(horizontal = 5.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text(n, color = Pal.text, fontSize = 11.sp, modifier = Modifier.weight(1f))
                    Text("$cnt", color = Pal.dim, fontSize = 9.sp)
                }
            }
        }
        Box(Modifier.fillMaxWidth().height(1.dp).background(Pal.line))
        when {
            b.scanning -> Text("Scanning…", color = Pal.dim, fontSize = 10.sp)
            list.isEmpty() -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("No audio files found", color = Pal.dim, fontSize = 10.sp)
                Text("Tap Files… to pick audio from anywhere on the phone, or Folder… to index a folder.", color = Pal.dim, fontSize = 9.sp)
            }
            else -> Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                for (it in list) {
                    Row(Modifier.fillMaxWidth().background(Pal.panel2, RoundedCornerShape(2.dp)).clickable { ui.loadFromBrowser(it) }.padding(horizontal = 5.dp, vertical = 4.dp),
                        verticalAlignment = Alignment.CenterVertically) {
                        Text(it.name, color = Pal.text, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
                        if (it.ms > 0) Text("${it.ms / 1000}s", color = Pal.dim, fontSize = 9.sp)
                    }
                }
            }
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/ClipWarpUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

fun warpMap(markers: List<Pair<Float, Float>>, start: Float, cb: Float): Float {
    var pa = 0f; var pb = start
    for (m in markers.sortedBy { it.first }) {
        if (cb < m.first) { val d = m.first - pa; return if (d > 1e-6f) pb + (m.second - pb) * (cb - pa) / d else m.second }
        pa = m.first; pb = m.second
    }
    return pb + (cb - pa)
}

@Composable
fun ClipWarpView(ui: UiState) {
    val t = ui.selectedTrack; val s = ui.selScene
    Column(Modifier.fillMaxSize().background(Pal.bg).verticalScroll(rememberScrollState()).padding(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        if (t == null || s < 0 || s >= ui.sceneCount) {
            Text("Select a clip in SESSION", color = Pal.dim, fontSize = 12.sp)
            ScaleFooterBar()
            return@Column
        }
        val clip = t.clips[s]
        Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("${t.name}  ›  ${if (clip.empty) "empty" else clip.name}", color = Pal.orange, fontSize = 13.sp, modifier = Modifier.weight(1f))
            if (clip.type == 1) Btn("SPLIT STEMS", false, Modifier.width(86.dp).height(26.dp), Pal.orange) { ui.splitStems(t, s) }
            if (!clip.empty) {
                Btn("Bounce", false, Modifier.width(52.dp).height(26.dp)) { ui.bounceToNewTrack(t, s) }
                Btn("Dup", false, Modifier.width(34.dp).height(26.dp)) { ui.duplicateClip(t, s) }
                Btn("Delete", false, Modifier.width(46.dp).height(26.dp), Pal.red) { ui.deleteClip(t, s) }
            } else Btn("Load audio…", false, Modifier.width(90.dp).height(26.dp)) { ui.requestLoad(t, s) }
        }
        if (clip.type == 1) WaveEditor(ui, t, s, clip)
        else if (clip.type == 2) Text("MIDI / Strudel clip — edit in SYNTH / CODE", color = Pal.dim, fontSize = 11.sp)
        if (!clip.empty) ClipParams(ui, t, s, clip)
        SceneParams(ui, s)
        ScaleFooterBar()
    }
}

@Composable
private fun ScaleFooterBar() {
    Row(
        Modifier.fillMaxWidth().background(Pal.panel).padding(horizontal = 6.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        Btn("Scale", ScaleState.enabled, Modifier.width(48.dp).height(24.dp), Pal.orange) {
            ScaleState.enabled = !ScaleState.enabled
        }
        Chooser(ScaleState.noteNames, ScaleState.root, { ScaleState.root = it }, Modifier.width(46.dp))
        Chooser(ScaleState.scaleNames, ScaleState.scaleIdx, { ScaleState.scaleIdx = it }, Modifier.width(140.dp))
        Text("Key: ${ScaleState.noteNames[ScaleState.root]} ${ScaleState.scales[ScaleState.scaleIdx].first}", color = Pal.dim, fontSize = 10.sp)
    }
}

@Composable
private fun WaveEditor(ui: UiState, t: TrackUi, s: Int, clip: ClipUi) {
    val bins = 3000
    val wave = remember(t.id, s, clip.info, clip.src, clip.name) { FloatArray(bins * 2).also { Native.waveform(t.id, s, bins, it) } }
    var zoom by remember { mutableFloatStateOf(1f) }
    val len = max(0.25f, clip.lenBeats); val start = clip.info[4]; val srcBpm = max(20f, clip.info[2]); val frames = max(1, clip.frames)
    val srcFpb = 60f * 48000f / srcBpm

    Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
        Text("WAVEFORM & SLICER", color = Pal.dim, fontSize = 10.sp)
        Btn("−", false, Modifier.width(26.dp).height(22.dp)) { zoom = max(1f, zoom / 1.5f) }
        Btn("+", false, Modifier.width(26.dp).height(22.dp)) { zoom = min(16f, zoom * 1.5f) }
        Chooser(Names.sliceModes, clip.sliceMode, { clip.sliceMode = it }, Modifier.width(96.dp))
        if (clip.sliceMode > 0) {
            Btn("Slice → MIDI", false, Modifier.width(76.dp).height(22.dp), Pal.green) {
                val slices = when (clip.sliceMode) { 1 -> 4; 2 -> 8; 3 -> 16; else -> 12 }
                val step = len / slices
                val midiTrack = ui.addTrack(1, -1)
                if (midiTrack != null) {
                    midiTrack.name = "${clip.name} Slices"
                    ui.setInstType(midiTrack, 5)
                    val buf = FloatArray(slices * 4)
                    for (k in 0 until slices) {
                        buf[k * 4] = k * step
                        buf[k * 4 + 1] = step * 0.9f
                        buf[k * 4 + 2] = (36 + k).toFloat()
                        buf[k * 4 + 3] = 110f
                    }
                    Native.setClipNotes(midiTrack.id, s, buf, slices, len)
                    ui.message = "Sliced into ${midiTrack.name} ($slices pads)"
                }
            }
        }
    }

    BoxWithConstraints(Modifier.fillMaxWidth().height(145.dp).background(Pal.panel)) {
        val viewW = maxWidth
        Box(Modifier.fillMaxSize().horizontalScroll(rememberScrollState())) {
            val w = viewW * zoom
            var drag by remember { mutableIntStateOf(-1) }
            Canvas(Modifier.width(w).fillMaxHeight()
                .pointerInput(t.id, s, zoom) {
                    detectTapGestures(onDoubleTap = { o ->
                        var cb = o.x / size.width * len; cb = (cb * 4f).roundToInt() / 4f
                        if (clip.markers.size < 16 && cb > 0.01f && cb < len - 0.01f) { clip.markers.add(cb to warpMap(clip.markers, start, cb)); ui.pushMarkers(t, s) }
                    }, onLongPress = { o ->
                        val cb = o.x / size.width * len; val i = clip.markers.indices.minByOrNull { abs(clip.markers[it].first - cb) }
                        if (i != null && abs(clip.markers[i].first - cb) < len * 0.03f) { clip.markers.removeAt(i); ui.pushMarkers(t, s) }
                    })
                }
                .pointerInput(t.id, s, zoom) {
                    detectDragGestures(onDragStart = { o -> val cb = o.x / size.width * len
                        drag = clip.markers.indices.minByOrNull { abs(clip.markers[it].first - cb) }?.takeIf { abs(clip.markers[it].first - cb) < len * 0.03f } ?: -1 },
                        onDragEnd = { drag = -1; ui.pushMarkers(t, s) }) { ch, _ ->
                        ch.consume()
                        if (drag in clip.markers.indices) {
                            val prev = clip.markers.getOrNull(drag - 1)?.first ?: 0f; val next = clip.markers.getOrNull(drag + 1)?.first ?: len
                            val cb = ((ch.position.x / size.width * len) * 4f).roundToInt() / 4f
                            clip.markers[drag] = cb.coerceIn(prev + 0.25f, next - 0.25f) to clip.markers[drag].second
                        }
                    }
                }) {
                ui.tick
                val W = size.width; val H = size.height; val mid = H / 2
                val ms = clip.markers.toList()
                val ib = max(1, (len).toInt())
                for (b in 0..ib) { val x = b / len * W; drawLine(if (b % 4 == 0) Pal.orange.copy(alpha = 0.55f) else Pal.line.copy(alpha = 0.5f), Offset(x, 0f), Offset(x, H), 1f) }
                var x = 0
                while (x < W.toInt()) {
                    val s0 = warpMap(ms, start, x / W * len) * srcFpb / frames; val s1 = warpMap(ms, start, (x + 1) / W * len) * srcFpb / frames
                    val b0 = (min(s0, s1) * bins).toInt().coerceIn(0, bins - 1); val b1 = (max(s0, s1) * bins).toInt().coerceIn(b0, bins - 1)
                    var mn = 1f; var mx = -1f; for (b in b0..min(b1, b0 + 8)) { mn = min(mn, wave[b * 2]); mx = max(mx, wave[b * 2 + 1]) }
                    if (mx >= mn) drawLine(Pal.orange, Offset(x.toFloat(), mid - mx * mid * 0.95f), Offset(x.toFloat(), mid - mn * mid * 0.95f - 1f), 1f)
                    x++
                }
                if (clip.sliceMode > 0) {
                    val slices = when (clip.sliceMode) { 1 -> 4; 2 -> 8; 3 -> 16; else -> 12 }
                    for (k in 1 until slices) {
                        val sx = W * k / slices
                        drawLine(Pal.blue, Offset(sx, 0f), Offset(sx, H), 1.5f)
                    }
                }
                for (m in ms) { val xx = m.first / len * W; drawLine(Pal.yellow, Offset(xx, 0f), Offset(xx, H), 2f); drawCircle(Pal.yellow, 6f, Offset(xx, 8f)) }
                val pr = if (t.playing == s) ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK + 4] else -1f
                if (pr >= 0f) drawLine(Pal.red, Offset(pr * W, 0f), Offset(pr * W, H), 2f)
            }
        }
    }
}
@Composable
private fun ClipParams(ui: UiState, t: TrackUi, s: Int, clip: ClipUi) {
    val i = clip.info
    fun g(p: Int) = i[CLIP_IDX[p] ?: 0]
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            if (clip.type == 1) {
                Text("SAMPLER / WARP / ENVELOPE", color = Pal.orange, fontSize = 10.sp)
                Chooser(Names.warp.mapIndexed { k, n -> if (k == 2) "Beats (WSOLA)" else if (k == 3) "Tones (WSOLA)" else n }, g(Native.C_WARP).toInt(), { ui.setClip(t, s, Native.C_WARP, it.toFloat()) })
                ParamRow("Source BPM", ((g(Native.C_BPM) - 40f) / 200f).coerceIn(0f, 1f), String.format("%.1f", g(Native.C_BPM)), { ui.setClip(t, s, Native.C_BPM, 40f + it * 200f) }, Pal.orange)
                ParamRow("Start", (g(Native.C_START) / 16f).coerceIn(0f, 1f), String.format("%.2f", g(Native.C_START)), { ui.setClip(t, s, Native.C_START, (it * 16f * 4).roundToInt() / 4f) })
                Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                    Btn("Reverse", g(Native.C_REVERSE) > 0.5f, Modifier.weight(1f).height(22.dp)) { ui.setClip(t, s, Native.C_REVERSE, if (g(Native.C_REVERSE) > 0.5f) 0f else 1f) }
                    for (b in intArrayOf(1, 2, 4, 8, 16)) Btn("$b", abs(g(Native.C_LEN) - b * 4f) < 0.01f, Modifier.width(26.dp).height(22.dp)) { ui.setClip(t, s, Native.C_LEN, b * 4f) }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("Clip Env", color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(46.dp))
                    Chooser(Names.clipEnvs, clip.envType, { clip.envType = it; Native.clip(t.id, s, 18, it.toFloat()) }, Modifier.weight(1f))
                }
                if (clip.envType > 0) {
                    ParamRow("Env Depth", clip.envDepth, "${(clip.envDepth * 100).toInt()}%", { clip.envDepth = it; Native.clip(t.id, s, 19, it) }, Pal.green)
                }
            } else {
                Text("LENGTH", color = Pal.orange, fontSize = 10.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) { for (b in intArrayOf(1, 2, 4, 8, 16)) Btn("$b bar", abs(g(Native.C_LEN) - b * 4f) < 0.01f, Modifier.width(44.dp).height(22.dp)) { ui.setClip(t, s, Native.C_LEN, b * 4f) } }
            }
            ParamRow("Transpose", (g(Native.C_TRANSPOSE) + 12f) / 24f, String.format("%+.0f st", g(Native.C_TRANSPOSE)), { ui.setClip(t, s, Native.C_TRANSPOSE, (it * 24f - 12f).roundToInt().toFloat()) }, Pal.orange, 0.5f, true)
            if (clip.type == 1) ParamRow("Detune", (g(Native.C_DETUNE) + 50f) / 100f, String.format("%+.0f ct", g(Native.C_DETUNE)), { ui.setClip(t, s, Native.C_DETUNE, (it * 100f - 50f).roundToInt().toFloat()) }, Pal.orange, 0.5f, true)
            ParamRow("Gain", ((g(Native.C_GAIN) + 24f) / 36f).coerceIn(0f, 1f), String.format("%+.1f dB", g(Native.C_GAIN)), { ui.setClip(t, s, Native.C_GAIN, it * 36f - 24f) }, Pal.orange, 24f / 36f)
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text("LAUNCH  •  NEXT ACTIONS", color = Pal.green, fontSize = 10.sp)
            Chooser(Names.launchMode, g(Native.C_LMODE).toInt(), { ui.setClip(t, s, Native.C_LMODE, it.toFloat()) })
            Chooser(Names.legato, g(Native.C_LEGATO).toInt(), { ui.setClip(t, s, Native.C_LEGATO, it.toFloat()) })
            Chooser(listOf("Global quant") + Names.quant, if (g(Native.C_LQ) >= 255f) 0 else g(Native.C_LQ).toInt() + 1, { ui.setClip(t, s, Native.C_LQ, if (it == 0) 255f else (it - 1).toFloat()) })
            Chooser(Names.release.map { "Release: $it" }, g(Native.C_RELEASE).toInt(), { ui.setClip(t, s, Native.C_RELEASE, it.toFloat()) })
            Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                Chooser(Names.actions.map { "A: $it" }, g(Native.C_ACTA).toInt(), { ui.setClip(t, s, Native.C_ACTA, it.toFloat()) }, Modifier.weight(1f), Pal.panel2)
                Chooser(Names.actions.map { "B: $it" }, g(Native.C_ACTB).toInt(), { ui.setClip(t, s, Native.C_ACTB, it.toFloat()) }, Modifier.weight(1f), Pal.panel2)
            }
            ParamRow("Chance A", g(Native.C_CHANCE) / 100f, "${g(Native.C_CHANCE).toInt()}%", { ui.setClip(t, s, Native.C_CHANCE, (it * 100f).roundToInt().toFloat()) }, Pal.green)
            ParamRow("Repeats", (g(Native.C_REPEATS) - 1f) / 15f, "${g(Native.C_REPEATS).toInt()}x", { ui.setClip(t, s, Native.C_REPEATS, 1f + (it * 15f).roundToInt()) }, Pal.green)
        }
    }
}

@Composable
private fun SceneParams(ui: UiState, s: Int) {
    if (s >= 32) return
    val v = ui.project[20 + s]
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("SCENE ${s + 1} tempo", color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(100.dp))
        Btn("Off", v <= 20f, Modifier.width(36.dp).height(22.dp)) { ui.setSceneBpm(s, 0f) }
        HSlider(((if (v > 20f) v else ui.bpm) - 60f) / 140f, { ui.setSceneBpm(s, 60f + it * 140f) }, Modifier.weight(1f).height(14.dp), Pal.yellow)
        Text(if (v > 20f) String.format("%.1f", v) else "—", color = Pal.text, fontSize = 10.sp, modifier = Modifier.width(44.dp))
    }
}
''',
    'app/src/main/java/com/minidaw/app/CodeUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

private val presets = listOf(
    "DnB Beat" to "s(\\"bd ~ [~ bd] ~, ~ sn ~ sn, hh*8\\").s(\\"drums\\")",
    "F Minor Reese" to "note(\\"f1 ~ ab1 f1, f1 [c2 db2] eb2 f1\\").s(\\"sawtooth\\").lpf(sine.range(180, 1400).slow(2))",
    "Arp F Min" to "note(\\"f3 ab3 c4 eb4 f4 eb4 c4 ab3\\").s(\\"fm\\").fast(2)",
    "Euclid 5/8" to "note(\\"f2(5,8) c3(3,8)\\").s(\\"pluck\\").every(4, \\"rev\\")",
    "Dark Chords" to "note(\\"<f2 db2 ab1 eb2>\\").s(\\"wavetable\\").lpf(900)")

private data class Span(val s: Int, val e: Int, val start: Float, val end: Float)

@Composable
fun CodeView(ui: UiState) {
    val t = ui.selectedTrack; val s = ui.selScene
    Column(Modifier.fillMaxSize().background(Pal.bg).padding(6.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
        if (t == null || s < 0 || s >= ui.sceneCount) { Text("Select a clip in SESSION", color = Pal.dim, fontSize = 12.sp); return@Column }
        if (!t.isInst) { Text("Select a MIDI track in SESSION (tap +MIDI)", color = Pal.dim, fontSize = 12.sp); return@Column }
        val clip = t.clips[s]
        var code by remember(t.id, s) { mutableStateOf(clip.code.ifEmpty { presets[0].second }) }
        var err by remember(t.id, s) { mutableStateOf("") }
        var spans by remember(t.id, s) { mutableStateOf(emptyList<Span>()) }
        var lenBeats by remember(t.id, s) { mutableFloatStateOf(4f) }

        fun apply(run: Boolean) {
            clip.code = code
            val meta = FloatArray(16); val raw = FloatArray(512 * 6)
            val msg = Native.evalStrudel(code, meta, raw)
            err = msg
            if (meta[0] < 0.5f) return
            lenBeats = meta[1]; val cnt = meta[12].toInt()
            val notes = FloatArray(cnt * 4); val sp = ArrayList<Span>(cnt)
            for (i in 0 until cnt) {
                notes[i * 4] = raw[i * 6]; notes[i * 4 + 1] = raw[i * 6 + 1]; notes[i * 4 + 2] = raw[i * 6 + 2]; notes[i * 4 + 3] = raw[i * 6 + 3]
                sp.add(Span(raw[i * 6 + 4].toInt(), raw[i * 6 + 5].toInt(), raw[i * 6], raw[i * 6] + raw[i * 6 + 1]))
            }
            spans = sp
            if (clip.name.isEmpty()) clip.name = "Strudel ${s + 1}"
            Native.setClipNotes(t.id, s, notes, cnt, lenBeats)
            ui.setClip(t, s, Native.C_LEGATO, 2f)
            val voice = meta[2].toInt()
            if (voice >= 0 && t.instType != voice) ui.setInstType(t, voice)
            ui.scope.launch {
                if (voice >= 0) delay(50)
                if (voice == 0) ui.setInst(t, 0, meta / 13.99f + 0.01f)
                ui.setInst(t, 15, (meta * 0.7f).coerceIn(0f, 1f))
                if (meta > 0f) { ui.setTrack(t, Native.T_STRIP, 1f); ui.setTrack(t, Native.T_CUT, (kotlin.math.ln(meta / 20f) / kotlin.math.ln(1000f)).toFloat().coerceIn(0f, 1f)) }
                else if (meta > 0f) { ui.setTrack(t, Native.T_STRIP, 2f); ui.setTrack(t, Native.T_CUT, (kotlin.math.ln(meta / 20f) / kotlin.math.ln(1000f)).toFloat().coerceIn(0f, 1f)) }
                if (meta > 0.5f) {
                    val div = floatArrayOf(16f, 8f, 4f, 2f, 1f, 0.5f, 0.25f, 0.125f)
                    val target = meta * 4f
                    val di = div.indices.minByOrNull { kotlin.math.abs(div[it] - target) } ?: 4
                    ui.setTrack(t, Native.T_STRIP, 1f); ui.setTrack(t, Native.T_CUT, 0.1f)
                    ui.setMod(t, 0, 0, 1f); ui.setMod(t, 0, 1, (di + 0.5f) / 8f); ui.setMod(t, 0, 2, meta); ui.setMod(t, 0, 3, 1f)
                    val amt = ((kotlin.math.ln(meta.coerceAtLeast(25f) / 20f) / kotlin.math.ln(1000f)) - 0.1f).toFloat().coerceIn(0.05f, 0.9f)
                    ui.setRoute(t, 0, 0, 5, 0, 0, amt)
                }
            }
            if (run && t.playing != s) ui.press(t, s)
        }

        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("${t.name} › slot ${s + 1}", color = Pal.orange, fontSize = 12.sp, modifier = Modifier.weight(1f))
            Btn("EVAL", false, Modifier.width(50.dp).height(26.dp)) { apply(false) }
            Btn("▶ RUN", t.playing == s, Modifier.width(62.dp).height(26.dp), Pal.green) { apply(true) }
            Btn("■", false, Modifier.width(28.dp).height(26.dp)) { ui.stopTrack(t) }
        }
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            for ((name, src) in presets) Btn(name, false, Modifier.width(74.dp).height(22.dp)) { code = src; apply(false) }
        }
        ui.tick
        val cb = if (t.playing == s) (ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK + 4] * lenBeats) else -1f
        val hl = spans.filter { cb >= 0f && cb >= it.start && cb < it.end }
        val vt = remember(hl) {
            VisualTransformation { text ->
                TransformedText(buildAnnotatedString {
                    append(text)
                    for (sp in hl) if (sp.s >= 0 && sp.e <= text.length && sp.s < sp.e) addStyle(SpanStyle(color = Color.Black, background = Pal.orange), sp.s, sp.e)
                }, OffsetMapping.Identity)
            }
        }
        Box(Modifier.fillMaxWidth().height(110.dp).background(Pal.panel, RoundedCornerShape(3.dp)).padding(8.dp)) {
            BasicTextField(value = code, onValueChange = { code = it }, textStyle = TextStyle(color = Pal.text, fontSize = 13.sp, fontFamily = FontFamily.Monospace),
                cursorBrush = SolidColor(Pal.orange), visualTransformation = vt, modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()))
        }
        Text(if (err.isEmpty()) "notes: ${spans.size} · ${lenBeats / 4f} bars" else err, color = if (err.isEmpty()) Pal.green else Pal.red, fontSize = 11.sp)
        PianoRoll(ui, t, s, true, Modifier.weight(1f).fillMaxWidth())
    }
}
''',
    'app/src/main/java/com/minidaw/app/Dialogs.kt': '''package com.minidaw.app

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import kotlinx.coroutines.launch
import java.io.File
import kotlin.math.roundToInt

@Composable
fun BpmDialog(ui: UiState, onDismiss: () -> Unit) {
    var txt by remember { mutableStateOf(String.format("%.2f", ui.bpm)) }
    Dialog(onDismissRequest = onDismiss) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("TEMPO (BPM)", color = Pal.orange, fontSize = 13.sp)
            OutlinedTextField(value = txt, onValueChange = { txt = it }, singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                colors = OutlinedTextFieldDefaults.colors(focusedTextColor = Pal.text, unfocusedTextColor = Pal.text))
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                for (v in listOf(90, 120, 140, 175)) Btn("$v", false, Modifier.weight(1f).height(26.dp)) { txt = "$v" }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Btn("Cancel", false, Modifier.weight(1f).height(30.dp)) { onDismiss() }
                Btn("OK", true, Modifier.weight(1f).height(30.dp), Pal.orange) { txt.replace(',', '.').toFloatOrNull()?.let { ui.setBpm(it) }; onDismiss() }
            }
        }
    }
}

@Composable
fun RenameDialog(ui: UiState, onDismiss: () -> Unit) {
    val t = ui.selectedTrack ?: run { onDismiss(); return }
    var txt by remember { mutableStateOf(t.name) }
    Dialog(onDismissRequest = onDismiss) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("RENAME TRACK", color = Pal.orange, fontSize = 13.sp)
            OutlinedTextField(value = txt, onValueChange = { txt = it }, singleLine = true,
                colors = OutlinedTextFieldDefaults.colors(focusedTextColor = Pal.text, unfocusedTextColor = Pal.text))
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Btn("Cancel", false, Modifier.weight(1f).height(30.dp)) { onDismiss() }
                Btn("OK", true, Modifier.weight(1f).height(30.dp), Pal.orange) { if (txt.isNotBlank()) t.name = txt.trim(); onDismiss() }
            }
        }
    }
}
@Composable
fun ExportDialog(ui: UiState, onDismiss: () -> Unit) {
    var name by remember { mutableStateOf("TreeDAW_export") }
    var source by remember { mutableIntStateOf(0) }
    var trkIdx by remember { mutableIntStateOf(ui.tracks.indexOfFirst { it.id == ui.selTrack }.coerceAtLeast(0)) }
    var mode by remember { mutableIntStateOf(0) }
    var sceneIdx by remember { mutableIntStateOf(ui.selScene.coerceAtLeast(0)) }
    var bars by remember { mutableIntStateOf(8) }
    var tail by remember { mutableFloatStateOf(2f) }
    var bits by remember { mutableIntStateOf(1) }
    var pre by remember { mutableStateOf(false) }
    var ign by remember { mutableStateOf(false) }
    var dither by remember { mutableStateOf(true) }
    var norm by remember { mutableStateOf(false) }
    var running by remember { mutableStateOf(false) }

    Dialog(onDismissRequest = { if (!running) onDismiss() }) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(12.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("EXPORT WAV (48 kHz STEREO)", color = Pal.orange, fontSize = 13.sp)
            OutlinedTextField(value = name, onValueChange = { name = it }, singleLine = true, label = { Text("File name", fontSize = 10.sp) },
                colors = OutlinedTextFieldDefaults.colors(focusedTextColor = Pal.text, unfocusedTextColor = Pal.text))
            Chooser(listOf("Master", "Selected track / group"), source, { source = it })
            if (source == 1 && ui.tracks.isNotEmpty()) Chooser(ui.tracks.map { it.name }, trkIdx.coerceIn(0, ui.tracks.lastIndex), { trkIdx = it })
            Chooser(listOf("From current position", "From scene", "Arrangement"), mode, { mode = it })
            if (mode == 1) Chooser((1..ui.sceneCount).map { "Scene $it" }, sceneIdx.coerceIn(0, ui.sceneCount - 1), { sceneIdx = it })
            if (mode == 2) {
                val end = ui.arr.places.maxOfOrNull { it.start + it.len } ?: 16f
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Btn("All (${(end / 4f).toInt()} bars)", true, Modifier.weight(1f).height(24.dp)) { bars = (end / 4f).toInt().coerceAtLeast(1) }
                    Btn("From playhead", false, Modifier.weight(1f).height(24.dp)) {
                        val s = ui.snap; Native.setArrExportStart(s.toDouble()); bars = ((end - s) / 4f).toInt().coerceAtLeast(1)
                    }
                }
            } else Native.setArrExportStart(0.0)
            Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                Text("Length", color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(44.dp))
                for (b in intArrayOf(1, 2, 4, 8, 16, 32, 64)) Btn("$b", bars == b, Modifier.weight(1f).height(24.dp)) { bars = b }
            }
            ParamRow("Tail", tail / 8f, String.format("%.1f s", tail), { tail = (it * 8f * 2).roundToInt() / 2f }, Pal.orange)
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                Btn("16 bit", bits == 0, Modifier.weight(1f).height(24.dp)) { bits = 0 }
                Btn("24 bit", bits == 1, Modifier.weight(1f).height(24.dp)) { bits = 1 }
                Btn("32f", bits == 2, Modifier.weight(1f).height(24.dp)) { bits = 2 }
            }
            if (source == 1) Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                Btn("Pre-fader", pre, Modifier.weight(1f).height(24.dp)) { pre = !pre }
                Btn("Ignore mute", ign, Modifier.weight(1f).height(24.dp)) { ign = !ign }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                if (bits == 0) Btn("TPDF Dither", dither, Modifier.weight(1f).height(24.dp)) { dither = !dither }
                Btn("Normalize", norm, Modifier.weight(1f).height(24.dp)) { norm = !norm }
            }
            if (running) {
                ui.tick
                Text("Rendering… ${(ui.progress * 100).toInt()}%", color = Pal.green, fontSize = 11.sp)
                Btn("Cancel", false, Modifier.fillMaxWidth().height(28.dp), Pal.red) { Native.cancelRender() }
            } else Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Btn("Close", false, Modifier.weight(1f).height(30.dp)) { onDismiss() }
                Btn("Export to Music/MiniDAW", true, Modifier.weight(2f).height(30.dp), Pal.green) {
                    running = true
                    val tid = if (source == 1 && ui.tracks.isNotEmpty()) ui.tracks[trkIdx.coerceIn(0, ui.tracks.lastIndex)].id else -1
                    val ss = when (mode) { 1 -> sceneIdx; 2 -> -2; else -> -1 }
                    ui.scope.launch {
                        val res = ui.exportFile(name, intArrayOf(16, 24, 32)[bits], source, tid, ss, bars * 4.0, tail.toDouble(), pre, ign, dither, norm)
                        running = false
                        ui.message = if (res > 0) "Saved to Music/MiniDAW/${name}.wav" else "Export cancelled or failed"
                        if (res > 0) onDismiss()
                    }
                }
            }
        }
    }
}

@Composable
fun SessionDialog(ui: UiState, save: Boolean, onDismiss: () -> Unit) {
    var name by remember { mutableStateOf("session_1") }
    var files by remember { mutableStateOf(listOf<File>()) }
    LaunchedEffect(Unit) { files = ui.sessionList() }
    Dialog(onDismissRequest = onDismiss) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(if (save) "SAVE SESSION" else "OPEN SESSION", color = Pal.orange, fontSize = 13.sp)
            if (save) {
                OutlinedTextField(value = name, onValueChange = { name = it }, singleLine = true, colors = OutlinedTextFieldDefaults.colors(focusedTextColor = Pal.text, unfocusedTextColor = Pal.text))
                Btn("Save", true, Modifier.fillMaxWidth().height(30.dp), Pal.green) { ui.saveSession(name); onDismiss() }
            }
            Column(Modifier.heightIn(max = 220.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                if (files.isEmpty()) Text("No saved sessions yet", color = Pal.dim, fontSize = 11.sp)
                for (f in files) Row(Modifier.fillMaxWidth().background(Pal.panel2, RoundedCornerShape(3.dp)).padding(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text(f.nameWithoutExtension, color = Pal.text, fontSize = 12.sp, modifier = Modifier.weight(1f).clickable {
                        if (save) name = f.nameWithoutExtension else { ui.loadSession(f); onDismiss() }
                    })
                    Text("×", color = Pal.red, fontSize = 14.sp, modifier = Modifier.clickable { f.delete(); files = ui.sessionList() }.padding(horizontal = 6.dp))
                }
            }
            Btn("Close", false, Modifier.fillMaxWidth().height(28.dp)) { onDismiss() }
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/Extra.kt': '''package com.minidaw.app

import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.setValue
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder

val CLIP_IDX = mapOf(
    Native.C_GAIN to 6, Native.C_TRANSPOSE to 7, Native.C_LOOP to 17, Native.C_WARP to 8,
    Native.C_LEN to 1, Native.C_LMODE to 9, Native.C_LEGATO to 10, Native.C_LQ to 11,
    Native.C_ACTA to 12, Native.C_ACTB to 13, Native.C_CHANCE to 14, Native.C_REPEATS to 15,
    Native.C_RELEASE to 16, Native.C_START to 4, Native.C_REVERSE to 18, Native.C_BPM to 2, Native.C_DETUNE to 19
)

fun UiState.setClip(t: TrackUi, s: Int, p: Int, v: Float) {
    Native.clip(t.id, s, p, v)
    val c = t.clips[s]; val idx = CLIP_IDX[p]
    if (idx != null) { val a = c.info.copyOf(); a[idx] = v; c.info = a }
    if (p == Native.C_LEN && c.type == 2) {
        val f = FloatArray(512 * 4); val n = Native.getNotes(t.id, s, f)
        Native.setClipNotes(t.id, s, f, n, v)
    }
    if (p == Native.C_LEN && c.type == 1) {
        val b = c.info[2]; if (b > 20f && c.frames > 0) {
            val nb = 60f * v * 48000f / c.frames
            Native.clip(t.id, s, Native.C_BPM, nb)
            val a = c.info.copyOf(); a[2] = nb; c.info = a
        }
    }
}

fun UiState.bounceToNewTrack(t: TrackUi, s: Int) {
    val cl = t.clips[s]; if (cl.empty) return
    val nt = addTrack(0, -1) ?: return
    nt.name = "${t.name} bounce"
    scope.launch {
        delay(60)
        val ok = withContext(Dispatchers.IO) { Native.bounce(1, t.id, s, cl.lenBeats.toDouble(), 1.5, false, nt.id, s) > 0 }
        if (ok) { nt.clips[s].name = cl.name; nt.clips[s].src = cl.src; syncClips() }
        message = if (ok) "Bounced to ${nt.name}" else "Bounce failed"
    }
}

fun UiState.bounceInPlace(t: TrackUi, s: Int) {
    val cl = t.clips[s]; if (cl.empty || t.type != 0) return
    scope.launch {
        val ok = withContext(Dispatchers.IO) { Native.bounce(1, t.id, s, cl.lenBeats.toDouble(), 0.0, false, t.id, s) > 0 }
        if (ok) { for (k in 0..3) setFxBypass(t, k, true); syncClips(); message = "Bounced in place (FX bypassed)" }
    }
}

fun UiState.loadInstSample(tid: Int, uri: Uri) {
    scope.launch {
        val r = withContext(Dispatchers.IO) { AudioDecoder.decode(ctx, uri, 30) }
        if (r == null) { message = "Could not decode sample"; return@launch }
        Native.setInstrumentSample(tid, r.data, r.frames, r.channels, r.rate, 60)
        message = "Sample: ${r.name}"
    }
}

fun UiState.splitStems(t: TrackUi, s: Int) {
    val cl = t.clips[s]; if (cl.type != 1 || cl.empty) { message = "Select an audio clip first"; return }
    val g = addTrack(2, -1) ?: return
    g.name = "${cl.name} Stems"
    val names = arrayOf("Drums", "Bass", "Vocals", "Other")
    val dst = IntArray(4) { i -> (addTrack(0, g.id)?.also { it.name = names[i]; it.color = t.color + i + 1 })?.id ?: -1 }
    if (dst.any { it < 0 }) { message = "Track limit reached"; return }
    message = "Splitting stems…"
    scope.launch {
        delay(60)
        val ok = withContext(Dispatchers.IO) { Native.splitStems(t.id, s, dst) }
        if (ok) { for (i in 0..3) track(dst[i])?.clips?.get(s)?.name = "${cl.name} [${names[i]}]"; syncClips() }
        message = if (ok) "Split into 4 stems" else "Stem split failed (clip too short)"
    }
}

fun UiState.pushMarkers(t: TrackUi, s: Int) {
    val ms = t.clips[s].markers
    ms.forEachIndexed { i, m -> Native.warpMk(t.id, s, i, m.first, m.second) }
    Native.warpMk(t.id, s, 255, ms.size.toFloat(), 0f)
}

suspend fun UiState.exportFile(name: String, bits: Int, source: Int, trackId: Int, startScene: Int,
                               beats: Double, tail: Double, pre: Boolean, ign: Boolean, dither: Boolean, norm: Boolean): Int =
    withContext(Dispatchers.IO) {
        val fn = (name.trim().ifEmpty { "MiniDAW" }).replace(Regex("[^a-zA-Z0-9_\\-.]"), "_") + ".wav"
        val r = ctx.contentResolver
        if (Build.VERSION.SDK_INT >= 29) {
            val cv = ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, fn)
                put(MediaStore.MediaColumns.MIME_TYPE, "audio/wav")
                put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_MUSIC + "/MiniDAW")
                put(MediaStore.MediaColumns.IS_PENDING, 1)
            }
            val uri = r.insert(MediaStore.Audio.Media.EXTERNAL_CONTENT_URI, cv) ?: return@withContext -1
            val res = r.openFileDescriptor(uri, "w")?.use { pfd ->
                Native.exportToFd(pfd.fd, source, trackId, startScene, beats, tail, pre, ign, bits, dither, norm)
            } ?: -1
            cv.clear(); cv.put(MediaStore.MediaColumns.IS_PENDING, 0); r.update(uri, cv, null, null)
            if (res <= 0) r.delete(uri, null, null)
            res
        } else {
            val dir = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_MUSIC), "MiniDAW").apply { mkdirs() }
            val f = File(dir, fn)
            android.os.ParcelFileDescriptor.open(f, android.os.ParcelFileDescriptor.MODE_CREATE or android.os.ParcelFileDescriptor.MODE_TRUNCATE or android.os.ParcelFileDescriptor.MODE_WRITE_ONLY).use { pfd ->
                Native.exportToFd(pfd.fd, source, trackId, startScene, beats, tail, pre, ign, bits, dither, norm)
            }
        }
    }
// ---------------- Сохранение / загрузка проекта ----------------
private fun sessionDir(ctx: Context) = File(ctx.filesDir, "sessions").apply { mkdirs() }
fun UiState.sessionList(): List<File> = sessionDir(ctx).listFiles { f -> f.extension == "json" }?.sortedByDescending { it.lastModified() } ?: emptyList()

fun UiState.saveSession(rawName: String) {
    val safe = rawName.trim().ifEmpty { "session" }.replace(Regex("[^a-zA-Z0-9_\\-.]"), "_")
    val dir = sessionDir(ctx)
    val media = File(dir, "${safe}_media").apply { mkdirs() }
    val root = JSONObject()
    root.put("bpm", bpm.toDouble()); root.put("scenes", sceneCount)
    val proj = JSONArray(); project.forEach { proj.put(it.toDouble()) }; root.put("project", proj)
    val ta = JSONArray()
    for (t in tracks) {
        val o = JSONObject().put("id", t.id).put("name", t.name).put("type", t.type).put("parent", t.parent).put("color", t.color).put("folded", t.folded)
        val cfg = JSONArray(); t.cfg.forEach { cfg.put(it.toDouble()) }; o.put("cfg", cfg)
        val ca = JSONArray()
        for (s in 0 until sceneCount) {
            val c = t.clips[s]; if (c.empty) continue
            val co = JSONObject().put("s", s).put("type", c.type).put("name", c.name).put("code", c.code)
            val inf = JSONArray(); c.info.forEach { inf.put(it.toDouble()) }; co.put("info", inf)
            if (c.type == 2) {
                val f = FloatArray(512 * 4); val n = Native.getNotes(t.id, s, f)
                val na = JSONArray(); for (i in 0 until n * 4) na.put(f[i].toDouble()); co.put("notes", na)
            } else if (c.type == 1) {
                val wf = File(media, "t${t.id}_s${s}.wav")
                if (Native.bounce(1, t.id, s, c.lenBeats.toDouble(), 0.0, true, t.id, s) > 0) {
                    android.os.ParcelFileDescriptor.open(wf, android.os.ParcelFileDescriptor.MODE_CREATE or android.os.ParcelFileDescriptor.MODE_TRUNCATE or android.os.ParcelFileDescriptor.MODE_WRITE_ONLY).use {
                        Native.exportToFd(it.fd, 1, t.id, s, c.lenBeats.toDouble(), 0.0, true, true, 16, false, false)
                    }
                    co.put("wav", wf.name)
                }
            }
            ca.put(co)
        }
        o.put("clips", ca); ta.put(o)
    }
    root.put("tracks", ta)
    val aa = JSONArray(); arr.places.forEach { aa.put(JSONArray().put(it.track).put(it.scene).put(it.start.toDouble()).put(it.len.toDouble())) }; root.put("arr", aa)
    val la = JSONArray(); arr.lanes.forEach { (k, pts) ->
        val pa = JSONArray(); pts.forEach { pa.put(it.beat.toDouble()); pa.put(it.value.toDouble()) }
        la.put(JSONObject().put("t", k.first).put("p", k.second).put("pts", pa))
    }; root.put("lanes", la)
    File(dir, "$safe.json").writeText(root.toString())
    message = "Saved: $safe"
}

private fun readWav16(f: File): Triple<FloatArray, Int, Int>? {
    if (!f.exists()) return null
    val bytes = FileInputStream(f).use { it.readBytes() }
    if (bytes.size < 44) return null
    val bb = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
    val ch = bb.getShort(22).toInt(); val rate = bb.getInt(24)
    val sb = ByteBuffer.wrap(bytes, 44, bytes.size - 44).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer()
    val n = sb.remaining(); val fl = FloatArray(n) { sb.get(it) / 32768f }
    return Triple(fl, if (ch > 0) n / ch else 0, rate)
}

fun UiState.loadSession(file: File) {
    try {
        val root = JSONObject(file.readText())
        val media = File(file.parentFile, "${file.nameWithoutExtension}_media")
        Native.c(Native.OP_STOP, 1)
        for (t in tracks.toList()) Native.c(Native.OP_TRK_DELETE, t.id)
        tracks.clear()
        val sc = root.optInt("scenes", 8); sceneCount = sc
        val ta = root.getJSONArray("tracks")
        for (i in 0 until ta.length()) {
            val o = ta.getJSONObject(i); val id = o.getInt("id")
            Native.c(Native.OP_TRK_CREATE, id, o.getInt("type"), o.getInt("parent"))
            val t = TrackUi(id, o.getString("name"), o.getInt("type"), o.getInt("parent"), o.getInt("color")).apply { folded = o.optBoolean("folded") }
            val cfg = o.getJSONArray("cfg"); t.cfg = FloatArray(176) { if (it < cfg.length()) cfg.getDouble(it).toFloat() else 0f }
            tracks.add(t)
        }
        val proj = root.optJSONArray("project")
        setBpm(root.optDouble("bpm", 175.0).toFloat())
        if (proj != null && proj.length() > 1) setQuant(proj.getDouble(1).toInt())
        for (i in 0 until ta.length()) {
            val o = ta.getJSONObject(i); val id = o.getInt("id"); val t = track(id) ?: continue; val c = t.cfg
            for (k in 0..12) Native.c(Native.OP_TRK_SET, id, k, f1 = c[3 + k])
            if (c[16].toInt() >= 0) { Native.setInstrument(id, c[16].toInt()); for (k in 0..15) Native.c(Native.OP_INST_SET, id, k, f1 = c[25 + k]) }
            for (sl in 0..3) if (c[17 + sl].toInt() >= 0) { Native.setEffect(id, sl, c[17 + sl].toInt()); for (k in 0..7) Native.c(Native.OP_FX_SET, id, sl, k, c[41 + sl * 8 + k]) }
            val ca = o.getJSONArray("clips")
            for (j in 0 until ca.length()) {
                val co = ca.getJSONObject(j); val s = co.getInt("s"); val ty = co.getInt("type")
                val inf = co.getJSONArray("info"); val arrI = FloatArray(24) { if (it < inf.length()) inf.getDouble(it).toFloat() else 0f }
                if (ty == 2) {
                    val na = co.getJSONArray("notes"); val fl = FloatArray(na.length()) { na.getDouble(it).toFloat() }
                    Native.setClipNotes(id, s, fl, fl.size / 4, arrI[1])
                } else if (ty == 1 && co.has("wav")) {
                    readWav16(File(media, co.getString("wav")))?.let { (fl, fr, rt) -> Native.setClipAudio(id, s, fl, fr, 2, rt, arrI[1] / 4f) }
                }
                CLIP_IDX.forEach { (p, idx) -> Native.clip(id, s, p, arrI[idx]) }
                t.clips[s].name = co.optString("name"); t.clips[s].code = co.optString("code")
            }
        }
        arr.places.clear(); arr.lanes.clear()
        val aa = root.optJSONArray("arr") ?: JSONArray()
        for (i in 0 until aa.length()) { val p = aa.getJSONArray(i); arr.places.add(Placement(p.getInt(0), p.getInt(1), p.getDouble(2).toFloat(), p.getDouble(3).toFloat())) }
        val la = root.optJSONArray("lanes") ?: JSONArray()
        for (i in 0 until la.length()) {
            val lo = la.getJSONObject(i); val pa = lo.getJSONArray("pts")
            val pts = androidx.compose.runtime.mutableStateListOf<AutoPt>()
            var k = 0; while (k + 1 < pa.length()) { pts.add(AutoPt(pa.getDouble(k).toFloat(), pa.getDouble(k + 1).toFloat())); k += 2 }
            arr.lanes[lo.getInt("t") to lo.getInt("p")] = pts
        }
        pushArrangement()
        selTrack = tracks.firstOrNull()?.id ?: -1
        scope.launch { delay(80); syncClips() }
        message = "Opened: ${file.nameWithoutExtension}"
    } catch (e: Throwable) { message = "Open failed: ${e.message}" }
}

private const val MAX_HISTORY = 10
private fun historyDir(ctx: Context) = File(ctx.filesDir, "history").apply { mkdirs() }

fun UiState.historyList(): List<Pair<String, File>> {
    val fmt = java.text.SimpleDateFormat("dd.MM HH:mm:ss", java.util.Locale.getDefault())
    return (historyDir(ctx).listFiles { f -> f.extension == "json" }?.sortedByDescending { it.lastModified() } ?: emptyList())
        .map { fmt.format(java.util.Date(it.lastModified())) to it }
}

fun UiState.autoSaveHistory() {
    if (tracks.isEmpty()) return
    val hd = historyDir(ctx)
    val stamp = System.currentTimeMillis().toString()
    val sd = sessionDir(ctx)
    saveSession("_tmp_$stamp")
    message = null
    val jf = File(sd, "_tmp_$stamp.json"); val mf = File(sd, "_tmp_${stamp}_media")
    if (jf.exists()) jf.renameTo(File(hd, "$stamp.json"))
    if (mf.exists()) mf.renameTo(File(hd, "${stamp}_media"))
    val all = hd.listFiles { f -> f.extension == "json" }?.sortedByDescending { it.lastModified() } ?: return
    all.drop(MAX_HISTORY).forEach { old -> old.delete(); File(hd, "${old.nameWithoutExtension}_media").deleteRecursively() }
}

fun UiState.restoreVersion(file: File) {
    loadSession(file)
    message = "Восстановлено из истории"
}
''',
    'app/src/main/java/com/minidaw/app/Help.kt': '''package com.minidaw.app

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

object Help {
    var on by mutableStateOf(false)
    var card by mutableStateOf<String?>(null)
    var tip by mutableStateOf<String?>(null)
    var tipSeq by mutableStateOf(0)

    fun show(text: String) { card = text }
    fun knob(text: String) { tip = text; tipSeq++ }
}

@Composable
fun HelpCard() {
    val text = Help.card ?: return
    Box(
        Modifier.fillMaxWidth().background(Pal.panel2, RoundedCornerShape(4.dp)).border(1.dp, Pal.orange, RoundedCornerShape(4.dp))
            .clickable { Help.card = null }.padding(horizontal = 8.dp, vertical = 6.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(text, color = Pal.text, fontSize = 11.sp, modifier = Modifier.weight(1f))
            Text(" ×", color = Pal.dim, fontSize = 14.sp)
        }
    }
}

@Composable
fun KnobTip() {
    val text = Help.tip ?: return
    androidx.compose.runtime.LaunchedEffect(Help.tipSeq) {
        kotlinx.coroutines.delay(1400)
        Help.tip = null
    }
    Box(
        Modifier.background(Pal.panel2.copy(alpha = 0.95f), RoundedCornerShape(4.dp))
            .border(1.dp, Pal.orange, RoundedCornerShape(4.dp)).padding(horizontal = 10.dp, vertical = 4.dp)
    ) { Text(text, color = Pal.text, fontSize = 12.sp) }
}
''',
    'app/src/main/java/com/minidaw/app/Hud.kt': '''package com.minidaw.app

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.*

private val HUD_BG = Color(0xFF070C14)
private val HUD_FRAME = Color(0xFF0A101B)
private val HUD_LINE = Color(0xFF193244)
private val HUD_DIM = Color(0xFF6B8EA3)

@Composable
fun TelemetryDrawer(ui: UiState) {
    DisposableEffect(Unit) {
        Native.analyzerSetEnabled(true)
        onDispose { Native.analyzerSetEnabled(false) }
    }
    val l = remember { FloatArray(2048) }
    val r = remember { FloatArray(2048) }
    val stats = remember { FloatArray(4) }
    val fft = remember { FloatArray(96) }
    var corr by remember { mutableFloatStateOf(1f) }
    ui.tick
    Native.analyzerStats(stats)
    Native.analyzerScope(l, r, 2048)
    corr = computeFftAndCorr(l, r, fft)

    Row(
        Modifier.fillMaxWidth().height(152.dp).background(HUD_FRAME).padding(4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        HudBox("OSCILLOSCOPE", Modifier.weight(1.1f).fillMaxHeight()) {
            Canvas(Modifier.fillMaxSize()) {
                val mid = size.height / 2f
                drawLine(HUD_LINE, Offset(0f, mid), Offset(size.width, mid), 1f)
                var trig = 0
                for (i in 256 until 1024) if (l[i - 1] <= 0f && l[i] > 0f) { trig = i; break }
                val span = 768
                val pl = Path(); val pr = Path()
                for (i in 0 until span) {
                    val x = i.toFloat() / span * size.width
                    val yl = mid - l[trig + i].coerceIn(-1f, 1f) * mid * 0.9f
                    val yr = mid - r[trig + i].coerceIn(-1f, 1f) * mid * 0.9f
                    if (i == 0) { pl.moveTo(x, yl); pr.moveTo(x, yr) } else { pl.lineTo(x, yl); pr.lineTo(x, yr) }
                }
                drawPath(pr, Pal.orange.copy(alpha = 0.6f), style = Stroke(1.2f))
                drawPath(pl, Pal.cyan, style = Stroke(1.6f))
            }
        }

        HudBox("GONIOMETER", Modifier.width(126.dp).fillMaxHeight()) {
            Column(Modifier.fillMaxSize()) {
                Canvas(Modifier.weight(1f).fillMaxWidth()) {
                    val cx = size.width / 2f; val cy = size.height / 2f; val rad = min(cx, cy) * 0.92f
                    drawCircle(HUD_LINE, rad, Offset(cx, cy), style = Stroke(1f))
                    drawLine(HUD_LINE, Offset(cx - rad * 0.7f, cy - rad * 0.7f), Offset(cx + rad * 0.7f, cy + rad * 0.7f), 1f)
                    drawLine(HUD_LINE, Offset(cx - rad * 0.7f, cy + rad * 0.7f), Offset(cx + rad * 0.7f, cy - rad * 0.7f), 1f)
                    var i = 1536
                    while (i < 2048) {
                        val m = (l[i] + r[i]) * 0.707f
                        val s = (l[i] - r[i]) * 0.707f
                        val x = cx + s.coerceIn(-1f, 1f) * rad
                        val y = cy - m.coerceIn(-1f, 1f) * rad
                        drawCircle(Pal.cyan.copy(alpha = 0.55f), 1.5f, Offset(x, y))
                        i += 2
                    }
                }
                Row(Modifier.fillMaxWidth().height(12.dp).padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("-1", color = HUD_DIM, fontSize = 8.sp)
                    Box(Modifier.weight(1f).height(4.dp).padding(horizontal = 3.dp).background(HUD_BG)) {
                        val p = ((corr + 1f) * 0.5f).coerceIn(0f, 1f)
                        Canvas(Modifier.fillMaxSize()) {
                            drawCircle(if (corr < 0f) Pal.red else Pal.green, 3.5f, Offset(p * size.width, size.height / 2f))
                        }
                    }
                    Text("+1", color = HUD_DIM, fontSize = 8.sp)
                }
            }
        }

        HudBox("SPECTRUM", Modifier.weight(1.3f).fillMaxHeight()) {
            Canvas(Modifier.fillMaxSize()) {
                val n = fft.size; val bw = size.width / n
                for (db in listOf(-60f, -40f, -20f, -6f)) {
                    val y = size.height * (1f - (db + 72f) / 72f)
                    drawLine(HUD_LINE, Offset(0f, y), Offset(size.width, y), 1f)
                }
                val path = Path()
                for (i in 0 until n) {
                    val v = ((fft[i] + 72f) / 72f).coerceIn(0f, 1f)
                    val x = (i + 0.5f) * bw; val y = size.height * (1f - v)
                    if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
                }
                drawPath(path, Pal.cyan, style = Stroke(1.8f))
            }
        }

        HudBox("LOUDNESS", Modifier.width(124.dp).fillMaxHeight(), right = {
            Text("RST", color = Pal.cyan, fontSize = 9.sp, modifier = Modifier.noRippleClick { Native.analyzerReset() })
        }) {
            Column(Modifier.fillMaxSize().padding(4.dp), verticalArrangement = Arrangement.SpaceBetween) {
                LufsRow("M", stats[0])
                LufsRow("S", stats[1])
                LufsRow("I", stats[2])
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("TRUE PEAK", color = HUD_DIM, fontSize = 8.sp)
                    Text(
                        if (stats[3] < -90f) "—" else String.format("%+.1f dBTP", stats[3]),
                        color = if (stats[3] > -1f) Pal.red else Pal.green, fontSize = 10.sp
                    )
                }
            }
        }
    }
}

@Composable
private fun LufsRow(tag: String, v: Float) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(tag, color = HUD_DIM, fontSize = 9.sp, modifier = Modifier.width(12.dp))
        val norm = ((v + 48f) / 48f).coerceIn(0f, 1f)
        Box(Modifier.weight(1f).height(7.dp).background(HUD_BG)) {
            Box(Modifier.fillMaxWidth(norm).fillMaxHeight().background(if (v > -9f) Pal.orange else Pal.cyan))
        }
        Text(if (v < -90f) "—" else String.format("%.1f", v), color = Pal.cyan, fontSize = 10.sp, modifier = Modifier.width(34.dp))
    }
}

@Composable
private fun HudBox(title: String, modifier: Modifier = Modifier, right: (@Composable () -> Unit)? = null, content: @Composable BoxScope.() -> Unit) {
    Column(modifier.background(HUD_BG, RoundedCornerShape(3.dp)).border(1.dp, HUD_LINE, RoundedCornerShape(3.dp))) {
        Row(Modifier.fillMaxWidth().height(16.dp).background(HUD_FRAME).padding(horizontal = 5.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(title, color = Pal.cyan, fontSize = 8.sp, letterSpacing = 1.2.sp, modifier = Modifier.weight(1f))
            right?.invoke()
        }
        Box(Modifier.weight(1f).fillMaxWidth(), content = content)
    }
}

private val hann = FloatArray(1024) { i -> (0.5 - 0.5 * cos(2.0 * PI * i / 1024.0)).toFloat() }

private fun computeFftAndCorr(l: FloatArray, r: FloatArray, out: FloatArray): Float {
    val N = 1024
    val re = FloatArray(N); val im = FloatArray(N)
    var slr = 0.0; var sll = 0.0; var srr = 0.0
    for (i in 0 until N) {
        val a = l[1024 + i]; val b = r[1024 + i]
        slr += a * b; sll += a * a; srr += b * b
        re[i] = 0.5f * (a + b) * hann[i]
    }
    var j = 0
    for (i in 1 until N) {
        var bit = N shr 1
        while (j and bit != 0) { j = j xor bit; bit = bit shr 1 }
        j = j xor bit
        if (i < j) { val tr = re[i]; re[i] = re[j]; re[j] = tr; val ti = im[i]; im[i] = im[j]; im[j] = ti }
    }
    var len = 2
    while (len <= N) {
        val ang = (-2.0 * PI / len).toFloat()
        val wlr = cos(ang); val wli = sin(ang)
        var i = 0
        while (i < N) {
            var wr = 1f; var wi = 0f
            for (k in 0 until len / 2) {
                val u = i + k; val v = u + len / 2
                val tr = re[v] * wr - im[v] * wi; val ti = re[v] * wi + im[v] * wr
                re[v] = re[u] - tr; im[v] = im[u] - ti; re[u] += tr; im[u] += ti
                val nw = wr * wlr - wi * wli; wi = wr * wli + wi * wlr; wr = nw
            }
            i += len
        }
        len = len shl 1
    }
    val bins = out.size
    for (b in 0 until bins) {
        val f0 = 25.0 * (20000.0 / 25.0).pow(b.toDouble() / bins)
        val f1 = 25.0 * (20000.0 / 25.0).pow((b + 1).toDouble() / bins)
        val k0 = (f0 * N / 48000.0).toInt().coerceIn(1, N / 2 - 1)
        val k1 = max(k0 + 1, (f1 * N / 48000.0).toInt().coerceIn(2, N / 2))
        var mx = 1e-12f
        for (k in k0 until k1) mx = max(mx, hypot(re[k], im[k]) / (N / 2f))
        out[b] = 20f * log10(mx)
    }
    val d = sqrt(sll * srr)
    return if (d > 1e-12) (slr / d).toFloat().coerceIn(-1f, 1f) else 1f
}
''',
    'app/src/main/java/com/minidaw/app/LiveLayout.kt': '''package com.minidaw.app

import android.content.res.Configuration
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun LiveScreen(ui: UiState) {
    val cfg = LocalConfiguration.current
    val isPortrait = cfg.orientation == Configuration.ORIENTATION_PORTRAIT

    Column(Modifier.fillMaxSize().background(Pal.bg)) {
        LiveControlBar(ui)
        HelpCard()
        if (ui.telemetry) TelemetryDrawer(ui)
        Row(Modifier.weight(1f).fillMaxWidth()) {
            if (ui.browserOpen && !isPortrait) {
                BrowserPane(ui, Modifier.width(172.dp).fillMaxHeight())
                Box(Modifier.width(1.dp).fillMaxHeight().background(Pal.line))
            }
            Box(Modifier.weight(1f).fillMaxHeight()) {
                if (ui.arrange) ArrangeView(ui, Modifier.fillMaxSize())
                else SessionView(ui, isPortrait = isPortrait, modifier = Modifier.fillMaxSize())
            }
        }
        if (ui.detailOpen) {
            Box(Modifier.fillMaxWidth().height(1.dp).background(Pal.line))
            DetailDeck(ui, Modifier.fillMaxWidth().height(if (isPortrait) 270.dp else 224.dp))
        }
        LiveStatusBar(ui)
    }
    if (ui.dialog == "bpm") BpmDialog(ui) { ui.dialog = null }
    if (ui.dialog == "rename") RenameDialog(ui) { ui.dialog = null }
    if (ui.dialog == "export") ExportDialog(ui) { ui.dialog = null }
    if (ui.dialog == "save") SessionDialog(ui, true) { ui.dialog = null }
    if (ui.dialog == "open") SessionDialog(ui, false) { ui.dialog = null }
    if (ui.dialog == "history") HistoryDialog(ui) { ui.dialog = null }
    if (ui.dialog == "menu") MenuDialog(ui) { ui.dialog = null }
}

@Composable
private fun LiveControlBar(ui: UiState) {
    ui.tick
    Row(Modifier.fillMaxWidth().height(34.dp).background(Pal.panel).horizontalScroll(rememberScrollState()).padding(horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        Btn("☰", false, Modifier.width(26.dp).height(26.dp), hint = "Меню проекта: сохранение, экспорт, история версий, тема оформления.") { ui.dialog = "menu" }
        Btn("BRW", ui.browserOpen, Modifier.width(34.dp).height(26.dp), Pal.orange, hint = "Браузер аудиофайлов: импорт с телефона и поиск по папкам.") { ui.browserOpen = !ui.browserOpen }
        Btn("TAP", false, Modifier.width(32.dp).height(26.dp), hint = "Настучать темп вручную: нажимайте в ритм.") { ui.tapTempo() }
        Btn(String.format("%.1f", ui.bpm), false, Modifier.width(46.dp).height(26.dp), hint = "Темп проекта в ударах в минуту (BPM). Нажмите, чтобы ввести число.") { ui.dialog = "bpm" }
        Btn("●", ui.metroOn, Modifier.width(24.dp).height(26.dp), Pal.orange, hint = "Метроном: отбивает доли такта.") { ui.toggleMetro() }
        Chooser(Names.quant, ui.globalQ, { ui.setQuant(it) }, Modifier.width(56.dp), hint = "Квантование запуска: клипы стартуют ровно в выбранную долю.")
        Btn("▶", ui.playing, Modifier.width(30.dp).height(26.dp), Pal.green, hint = "Пуск транспорта.") { Native.c(Native.OP_PLAY) }
        Btn("■", false, Modifier.width(28.dp).height(26.dp), hint = "Стоп. Повторное нажатие возвращает в начало.") { Native.c(Native.OP_STOP, if (ui.playing) 0 else 1) }
        Btn("●", ui.arr.recording, Modifier.width(26.dp).height(26.dp), Pal.red, hint = "Запись живого выступления в аранжировку (Arrangement).") { ui.arrSetRecord(!ui.arr.recording) }
        val bi = ui.beat.toInt(); val bar = bi / 4 + 1; val bt = bi % 4 + 1; val sx = ((ui.beat - bi) * 4).toInt() + 1
        Text("$bar.$bt.$sx", color = Pal.text, fontSize = 11.sp, modifier = Modifier.padding(horizontal = 4.dp))
        Btn("TEL", ui.telemetry, Modifier.width(32.dp).height(26.dp), Pal.orange, hint = "Анализаторы мастера: осциллограф, гониометр, спектр и громкость LUFS.") { ui.telemetry = !ui.telemetry }
        Btn("?", Help.on, Modifier.width(24.dp).height(26.dp), Pal.yellow, hint = "Режим подсказок: включите и нажмите на любую кнопку.") { Help.on = !Help.on; if (!Help.on) Help.card = null }
        Btn(if (ui.arrange) "ARR" else "SES", ui.arrange, Modifier.width(34.dp).height(26.dp), Pal.orange, hint = "Переключение экрана: Session (сетка клипов) / Arrangement (таймлайн).") { ui.arrange = !ui.arrange }
    }
}

@Composable
private fun DetailDeck(ui: UiState, modifier: Modifier = Modifier) {
    Column(modifier.background(Pal.panel2)) {
        Row(Modifier.fillMaxWidth().height(26.dp).background(Pal.panel).padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            val t = ui.selectedTrack
            Text(t?.name ?: "No track", color = t?.colorC ?: Pal.dim, fontSize = 11.sp, modifier = Modifier.padding(end = 6.dp))
            listOf("Clip", "Device", "Code").forEachIndexed { i, n ->
                Btn(n, ui.detailTab == i, Modifier.width(54.dp).height(20.dp), Pal.orange) { ui.detailTab = i }
            }
            Spacer(Modifier.weight(1f))
            Btn("×", false, Modifier.width(24.dp).height(20.dp)) { ui.detailOpen = false }
        }
        Box(Modifier.weight(1f).fillMaxWidth()) {
            when (ui.detailTab) {
                0 -> ClipWarpView(ui)
                1 -> SynthView(ui)
                else -> CodeView(ui)
            }
        }
    }
}

@Composable
private fun LiveStatusBar(ui: UiState) {
    ui.tick
    Row(Modifier.fillMaxWidth().height(20.dp).background(Pal.panel).padding(horizontal = 6.dp), verticalAlignment = Alignment.CenterVertically) {
        Text(ui.message ?: "48 kHz  •  TreeDAW 0.3.2", color = if (ui.message != null) Pal.orange else Pal.dim, fontSize = 10.sp, modifier = Modifier.weight(1f))
        Text("DSP ${(ui.cpu * 100).toInt()}%", color = if (ui.cpu > 0.7f) Pal.red else Pal.dim, fontSize = 10.sp, modifier = Modifier.padding(end = 8.dp))
        Text(if (ui.detailOpen) "▼" else "▲", color = Pal.text, fontSize = 11.sp, modifier = Modifier.clickable { ui.detailOpen = !ui.detailOpen }.padding(horizontal = 4.dp))
    }
}

@Composable
private fun MenuDialog(ui: UiState, onDismiss: () -> Unit) {
    androidx.compose.ui.window.Dialog(onDismissRequest = onDismiss) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("TREEDAW", color = Pal.orange, fontSize = 13.sp)
            Btn("New empty project", false, Modifier.fillMaxWidth().height(30.dp)) { ui.newEmpty(); onDismiss() }
            Btn("Reload demo project", false, Modifier.fillMaxWidth().height(30.dp)) { ui.resetDemo(); onDismiss() }
            Btn("Save session…", false, Modifier.fillMaxWidth().height(30.dp)) { ui.dialog = "save" }
            Btn("Open session…", false, Modifier.fillMaxWidth().height(30.dp)) { ui.dialog = "open" }
            Btn("Version history…", false, Modifier.fillMaxWidth().height(30.dp)) { ui.dialog = "history" }
            Btn("Export WAV…", false, Modifier.fillMaxWidth().height(30.dp), Pal.green) { ui.dialog = "export" }
            Btn("Theme: ${if (Pal.darkHud) "Sci-Fi HUD" else "Live 11 Grey"}", false, Modifier.fillMaxWidth().height(30.dp)) {
                Pal.darkHud = !Pal.darkHud; ui.themeDark = Pal.darkHud; onDismiss()
            }
            Btn("Close", false, Modifier.fillMaxWidth().height(28.dp)) { onDismiss() }
        }
    }
}

@Composable
private fun HistoryDialog(ui: UiState, onDismiss: () -> Unit) {
    val list = remember { ui.historyList() }
    androidx.compose.ui.window.Dialog(onDismissRequest = onDismiss) {
        Column(Modifier.background(Pal.panel, RoundedCornerShape(6.dp)).border(1.dp, Pal.line, RoundedCornerShape(6.dp)).padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text("VERSION HISTORY", color = Pal.orange, fontSize = 13.sp)
            if (list.isEmpty()) Text("Автосохранения появятся при сворачивании приложения.", color = Pal.dim, fontSize = 11.sp)
            else Column(Modifier.heightIn(max = 260.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                for ((label, file) in list) {
                    Row(Modifier.fillMaxWidth().background(Pal.panel2, RoundedCornerShape(4.dp)).clickable { ui.restoreVersion(file); onDismiss() }.padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text(label, color = Pal.text, fontSize = 12.sp, modifier = Modifier.weight(1f))
                        Text("Restore", color = Pal.green, fontSize = 11.sp)
                    }
                }
            }
            Btn("Close", false, Modifier.fillMaxWidth().height(28.dp)) { onDismiss() }
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/MixerUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.roundToInt

@Composable
fun MixerView(ui: UiState) {
    val vis = ui.visible()
    Row(Modifier.fillMaxSize().background(Pal.bg)) {
        Row(Modifier.weight(1f).fillMaxHeight().horizontalScroll(rememberScrollState()).padding(4.dp), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            for (t in vis) TrackStrip(ui, t)
        }
        Column(Modifier.width(126.dp).fillMaxHeight().background(Pal.panel).verticalScroll(rememberScrollState()).padding(5.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("RETURN A • REVERB", color = Pal.orange, fontSize = 9.sp)
            ReturnBlock(ui, 0, listOf("Size", "Damp"))
            Text("RETURN B • DELAY", color = Pal.orange, fontSize = 9.sp)
            ReturnBlock(ui, 1, listOf("Time", "Feedback", "Tone"))
            Box(Modifier.fillMaxWidth().height(1.dp).background(Pal.line))
            Text("MASTER", color = Pal.green, fontSize = 10.sp)
            val p = ui.project
            Row(Modifier.height(90.dp), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                VSlider(p, { ui.setMaster(0, it) }, Modifier.width(34.dp).fillMaxHeight(), Pal.green)
                Meter(ui.masterL, ui.masterR, Modifier.width(14.dp).fillMaxHeight())
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    Text(faderDb(p), color = Pal.text, fontSize = 10.sp)
                    Btn("Lim", p > 0.5f, Modifier.fillMaxWidth().height(22.dp), Pal.orange) { ui.setMaster(3, if (p > 0.5f) 0f else 1f) }
                    Btn("EmptyStop", p > 0.5f, Modifier.fillMaxWidth().height(22.dp)) { ui.setMaster(5, if (p > 0.5f) 0f else 1f) }
                    Btn("RecQ", p > 0.5f, Modifier.fillMaxWidth().height(22.dp)) { ui.setMaster(6, if (p > 0.5f) 0f else 1f) }
                }
            }
            Text("Crossfader A ↔ B", color = Pal.dim, fontSize = 9.sp)
            HSlider(p, { ui.setMaster(1, it) }, Modifier.fillMaxWidth().height(14.dp), Pal.orange, 0.5f)
            Text("Ceiling ${String.format("%.1f", p)} dB", color = Pal.dim, fontSize = 9.sp)
            HSlider((p + 12f) / 12f, { ui.setMaster(2, -12f + it * 12f) }, Modifier.fillMaxWidth().height(14.dp), Pal.red)
            Text("Click ${(p * 100).roundToInt()}%", color = Pal.dim, fontSize = 9.sp)
            HSlider(p, { ui.setMaster(4, it) }, Modifier.fillMaxWidth().height(14.dp))
        }
    }
}

@Composable
private fun TrackStrip(ui: UiState, t: TrackUi) {
    val c = t.cfg
    val sel = ui.selTrack == t.id
    Column(Modifier.width(96.dp).fillMaxHeight().background(if (sel) Pal.panel2 else Pal.panel).padding(4.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row(Modifier.fillMaxWidth().background(t.colorC).clickable { ui.selTrack = t.id }.padding(horizontal = 4.dp, vertical = 2.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(t.name, color = Color.White, fontSize = 10.sp, maxLines = 1, modifier = Modifier.weight(1f))
            if (t.isGroup) Text(if (t.folded) "▸" else "▾", color = Color.White, fontSize = 11.sp, modifier = Modifier.clickable { t.folded = !t.folded })
        }
        Chooser(Names.stripType, c.toInt(), { ui.setTrack(t, Native.T_STRIP, it.toFloat()) }, Modifier.fillMaxWidth())
        ParamRow("Cut", c, "", { ui.setTrack(t, Native.T_CUT, it) }, Pal.orange)
        ParamRow("Res", c, "", { ui.setTrack(t, Native.T_RES, it) })
        ParamRow("Drv", c, "", { ui.setTrack(t, Native.T_DRIVE, it) }, Pal.red)
        ParamRow("SndA", c, "", { ui.setTrack(t, Native.T_SENDA, it) }, Pal.blue)
        ParamRow("SndB", c, "", { ui.setTrack(t, Native.T_SENDB, it) }, Pal.blue)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("Pan", color = Pal.dim, fontSize = 9.sp)
            HSlider((c + 1f) / 2f, { ui.setTrack(t, Native.T_PAN, it * 2f - 1f) }, Modifier.weight(1f).height(12.dp), Pal.orange, 0.5f)
        }
        Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            VSlider(c, { ui.setTrack(t, Native.T_VOL, it) }, Modifier.width(34.dp).fillMaxHeight(), t.colorC, 0.85f)
            val l = ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK]; val r = ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK + 1]
            Meter(l, r, Modifier.width(12.dp).fillMaxHeight())
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(faderDb(c), color = Pal.text, fontSize = 9.sp)
                Btn("M", c < 0.5f, Modifier.fillMaxWidth().height(22.dp), Pal.yellow) { ui.setTrack(t, Native.T_ACTIVE, if (c > 0.5f) 0f else 1f) }
                Btn("S", c > 0.5f, Modifier.fillMaxWidth().height(22.dp), Pal.blue) { ui.setTrack(t, Native.T_SOLO, if (c > 0.5f) 0f else 1f) }
                if (!t.isGroup) Btn("R", c > 0.5f, Modifier.fillMaxWidth().height(22.dp), Pal.red) { ui.toggleArm(t) }
                Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                    listOf("A", "·", "B").forEachIndexed { idx, lb ->
                        Btn(lb, c.toInt() == idx, Modifier.weight(1f).height(20.dp), Pal.orange) { ui.setTrack(t, Native.T_XF, idx.toFloat()) }
                    }
                }
            }
        }
        if (t.type == 0) Chooser(Names.monitor, c.toInt(), { ui.setTrack(t, Native.T_MON, it.toFloat()) })
        Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            Btn("Ren", false, Modifier.weight(1f).height(20.dp)) { ui.selTrack = t.id; ui.dialog = "rename" }
            if (ui.tracks.size > 1) Btn("Del", false, Modifier.weight(1f).height(20.dp), Pal.red) { ui.deleteTrack(t) }
        }
    }
}

@Composable
private fun ReturnBlock(ui: UiState, r: Int, names: List<String>) {
    val p = ui.project
    val off = if (r == 0) 4 else 7
    ParamRow("Vol", p[2 + r], faderDb(p[2 + r]), { ui.setReturn(r, 0, it) }, Pal.orange, 0.85f)
    names.forEachIndexed { i, n -> ParamRow(n, p[off + i], "${(p[off + i] * 100).roundToInt()}%", { ui.setReturn(r, i + 1, it) }) }
}
''',
    'app/src/main/java/com/minidaw/app/MainActivity.kt': '''package com.minidaw.app

import android.Manifest
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import kotlinx.coroutines.delay
import java.io.File

class MainActivity : ComponentActivity() {
    private var uiRef: UiState? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prevHandler = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, throwable ->
            try {
                File(filesDir, "last_crash.txt").writeText("${thread.name}: ${throwable.stackTraceToString()}")
            } catch (_: Throwable) {}
            prevHandler?.uncaughtException(thread, throwable)
        }
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowInsetsControllerCompat(window, window.decorView).apply {
            hide(WindowInsetsCompat.Type.statusBars() or WindowInsetsCompat.Type.navigationBars())
            systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        }
        val canRec = ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        Native.nativeStart(canRec)
        setContent {
            val ctx = LocalContext.current
            val scope = rememberCoroutineScope()
            val ui = remember { UiState(ctx, scope).also { it.boot(); it.initBrowser(); uiRef = it } }
            val pickAudio = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
                if (uri != null) {
                    val t = ui.pendingLoadTrack
                    val s = ui.pendingLoadSlot
                    if (s == -2) ui.loadInstSample(t, uri) else if (t >= 0 && s >= 0) ui.loadAudio(t, s, uri)
                }
                ui.pendingLoadTrack = -1; ui.pendingLoadSlot = -1
            }
            val pickFiles = rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris: List<Uri> ->
                if (uris.isNotEmpty()) ui.importMultiple(uris)
            }
            val pickTree = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri: Uri? ->
                if (uri != null) ui.setBrowserTree(uri)
            }
            val reqMic = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
                if (ok) {
                    Native.nativeStart(true)
                    ui.updateInputNeed()
                    ui.message = "Microphone ready"
                } else ui.message = "Microphone permission denied"
            }

            LaunchedEffect(ui.dialog) {
                when (ui.dialog) {
                    "openAudio" -> { ui.dialog = null; pickAudio.launch(arrayOf("audio/*")) }
                    "openFiles" -> { ui.dialog = null; pickFiles.launch(arrayOf("audio/*")) }
                    "tree" -> { ui.dialog = null; pickTree.launch(null) }
                    "mic" -> { ui.dialog = null; reqMic.launch(Manifest.permission.RECORD_AUDIO) }
                }
            }
            LaunchedEffect(Unit) {
                val crashFile = File(ctx.filesDir, "last_crash.txt")
                if (crashFile.exists()) {
                    val txt = crashFile.readText()
                    crashFile.delete()
                    val cm = ctx.getSystemService(Context.CLIPBOARD_SERVICE) as? ClipboardManager
                    cm?.setPrimaryClip(ClipData.newPlainText("TreeDAW crash", txt))
                    ui.message = "Лог прошлого падения скопирован в буфер"
                }
                var n = 0
                while (true) {
                    ui.poll()
                    if (n % 30 == 0) Native.nativeCheckInput()
                    if (n % 20 == 0 && ui.message != null) ui.message = null
                    n++
                    delay(33)
                }
            }
            Box(Modifier.fillMaxSize()) {
                LiveScreen(ui)
                Box(Modifier.align(Alignment.BottomCenter).padding(bottom = 26.dp)) { KnobTip() }
            }
        }
    }

    override fun onPause() {
        super.onPause()
        try { uiRef?.autoSaveHistory() } catch (_: Throwable) {}
    }

    override fun onDestroy() {
        if (isFinishing) Native.nativeStop()
        super.onDestroy()
    }
}
''',
    'app/src/main/java/com/minidaw/app/Model.kt': '''package com.minidaw.app

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.net.Uri
import android.os.SystemClock
import androidx.compose.foundation.ScrollState
import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.core.content.ContextCompat
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlin.math.abs
import kotlin.math.ln
import kotlin.math.roundToInt

// ---------------- Тема оформления (по умолчанию Live 11 Grey; переключение в ☰) ----------------
object Pal {
    var darkHud by mutableStateOf(false)

    val bg get() = if (darkHud) Color(0xFF0A0F18) else Color(0xFF3E3E42)
    val panel get() = if (darkHud) Color(0xFF101826) else Color(0xFF47474B)
    val panel2 get() = if (darkHud) Color(0xFF152033) else Color(0xFF535358)
    val field get() = if (darkHud) Color(0xFF1B293E) else Color(0xFF2D2D30)
    val line get() = if (darkHud) Color(0xFF22374E) else Color(0xFF2B2B2E)
    val text get() = if (darkHud) Color(0xFFE6F6FF) else Color(0xFFF3F3F5)
    val dim get() = if (darkHud) Color(0xFF7CA4BA) else Color(0xFFB8B8BE)

    val orange get() = if (darkHud) Color(0xFFFF8822) else Color(0xFFFF8A1E)
    val green get() = if (darkHud) Color(0xFF2EE68A) else Color(0xFF39D977)
    val red get() = if (darkHud) Color(0xFFFF4060) else Color(0xFFEF4D4D)
    val blue get() = if (darkHud) Color(0xFF45A8FF) else Color(0xFF4DA3FF)
    val yellow get() = if (darkHud) Color(0xFFFFCA3A) else Color(0xFFF3C63B)
    val cyan = Color(0xFF3CE8FF)

    val trackColors = listOf(
        Color(0xFFEB5757), Color(0xFFF2994A), Color(0xFFF2C94C), Color(0xFF27AE60),
        Color(0xFF219653), Color(0xFF2D9CDB), Color(0xFF56CCF2), Color(0xFF2F80ED),
        Color(0xFF9B51E0), Color(0xFFBB6BD9), Color(0xFFE84393), Color(0xFF00B894),
    )
}

// ---------------- Тональность и гармония (Ableton Live 32 лада + М. Хьюитт) ----------------
object ScaleState {
    var enabled by mutableStateOf(true)
    var root by mutableIntStateOf(5) // 5 = F (по умолчанию F Minor)
    var scaleIdx by mutableIntStateOf(1) // 1 = Minor
    var foldToScale by mutableStateOf(false)

    val noteNames = listOf("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

    // Полный список из 32 ладов Ableton Live + гармония по М. Хьюитту
    val scales: List<Pair<String, Set<Int>>> = listOf(
        "Major" to setOf(0, 2, 4, 5, 7, 9, 11),
        "Minor" to setOf(0, 2, 3, 5, 7, 8, 10),
        "Dorian" to setOf(0, 2, 3, 5, 7, 9, 10),
        "Mixolydian" to setOf(0, 2, 4, 5, 7, 9, 10),
        "Lydian" to setOf(0, 2, 4, 6, 7, 9, 11),
        "Phrygian" to setOf(0, 1, 3, 5, 7, 8, 10),
        "Locrian" to setOf(0, 1, 3, 5, 6, 8, 10),
        "Harmonic Minor" to setOf(0, 2, 3, 5, 7, 8, 11),
        "Melodic Minor" to setOf(0, 2, 3, 5, 7, 9, 11),
        "Major Pentatonic" to setOf(0, 2, 4, 7, 9),
        "Minor Pentatonic" to setOf(0, 3, 5, 7, 10),
        "Blues" to setOf(0, 3, 5, 6, 7, 10),
        "Whole Tone" to setOf(0, 2, 4, 6, 8, 10),
        "Half-Whole Dim" to setOf(0, 1, 3, 4, 6, 7, 9, 10),
        "Whole-Half Dim" to setOf(0, 2, 3, 5, 6, 8, 9, 11),
        "Chromatic" to setOf(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11),
        "Phrygian Dominant" to setOf(0, 1, 4, 5, 7, 8, 10),
        "Double Harmonic" to setOf(0, 1, 4, 5, 7, 8, 11),
        "Hungarian Minor" to setOf(0, 2, 3, 6, 7, 8, 11),
        "Super Locrian" to setOf(0, 1, 3, 4, 6, 8, 10),
        "Lydian Dominant" to setOf(0, 2, 4, 6, 7, 9, 10),
        "Lydian Augmented" to setOf(0, 2, 4, 6, 8, 9, 11),
        "Dorian #4" to setOf(0, 2, 3, 6, 7, 9, 10),
        "Mixolydian b6" to setOf(0, 2, 4, 5, 7, 8, 10),
        "Locrian #2" to setOf(0, 2, 3, 5, 6, 8, 10),
        "Insen" to setOf(0, 1, 5, 7, 10),
        "Hirajoshi" to setOf(0, 2, 3, 7, 8),
        "Iwato" to setOf(0, 1, 5, 6, 10),
        "Pelog" to setOf(0, 1, 3, 7, 8),
        "Kumoi" to setOf(0, 2, 3, 7, 9),
        "Bhairav" to setOf(0, 1, 4, 5, 7, 8, 11),
        "Spanish 8-Tone" to setOf(0, 1, 3, 4, 5, 6, 8, 10)
    )

    val scaleNames: List<String> get() = scales.map { it.first }

    fun activeDegrees(): Set<Int> = scales[scaleIdx.coerceIn(0, scales.lastIndex)].second

    fun isInScale(midiPitch: Int): Boolean {
        if (!enabled) return true
        val rel = ((midiPitch - root) % 12 + 12) % 12
        return rel in activeDegrees()
    }

    fun snapToScale(midiPitch: Int): Int {
        if (!enabled) return midiPitch.coerceIn(0, 127)
        val degs = activeDegrees()
        if (degs.isEmpty()) return midiPitch
        for (d in 0..6) {
            if (isInScale(midiPitch + d) && midiPitch + d <= 127) return midiPitch + d
            if (isInScale(midiPitch - d) && midiPitch - d >= 0) return midiPitch - d
        }
        return midiPitch.coerceIn(0, 127)
    }

    fun stepInScale(midiPitch: Int, steps: Int): Int {
        if (!enabled) return (midiPitch + steps).coerceIn(0, 127)
        val dir = if (steps >= 0) 1 else -1
        var p = snapToScale(midiPitch)
        var rem = abs(steps)
        while (rem > 0 && p in 1..126) {
            p += dir
            if (isInScale(p)) rem--
        }
        return p.coerceIn(0, 127)
    }

    fun degreeName(midiPitch: Int): String {
        val rel = ((midiPitch - root) % 12 + 12) % 12
        val names = listOf("I (Тоника)", "bII", "II (Супертон.)", "bIII (Медианта)", "III (Медианта)", "IV (Субдом.)", "#IV/bV", "V (Доминанта)", "bVI (Субмед.)", "VI (Субмед.)", "bVII (Вводн.)", "VII (Вводн.)")
        return "${noteNames[midiPitch % 12]}${midiPitch / 12 - 1} · ${names[rel]}"
    }
}
object Names {
    val quant = listOf("Off", "1/16", "1/8", "1/4", "1/2", "1 Bar", "2 Bar", "4 Bar", "8 Bar")
    val launchMode = listOf("Trigger", "Gate", "Toggle", "Repeat")
    val legato = listOf("Off", "Continue", "Synced")
    val warp = listOf("Off", "Re-Pitch", "Beats", "Tones", "Texture", "Complex")
    val actions = listOf("None", "Stop", "Again", "Prev", "Next", "First", "Last", "Any", "Other")
    val release = listOf("None", "Stop", "Return", "Next", "Prev")
    val inst = listOf("Analog", "Hybrid", "Wavetable", "FM Four", "Drum Kit", "Sampler", "Pluck")
    val waves = listOf("Saw", "Pulse", "Tri", "Sine", "SuperSaw", "FM", "Noise",
        "WT Organ", "WT Bell", "WT Glass", "WT Hollow", "WT Reed", "WT Fifth", "WT Chaos")
    val instParams: List<List<String>> = listOf(
        listOf("Osc1", "Osc2", "Mix", "Detune", "Sub", "Unison", "Spread", "Cutoff", "Reso", "EnvAmt", "Attack", "Decay", "Sustain", "Release", "PulseW", "Volume"),
        listOf("Wave1", "Wave2", "Mix", "Detune", "Sub", "Unison", "Spread", "Cutoff", "Reso", "EnvAmt", "Attack", "Decay", "Sustain", "Release", "Morph", "Volume"),
        listOf("Table1", "Table2", "Mix", "Detune", "Sub", "Unison", "Spread", "Cutoff", "Reso", "EnvAmt", "Attack", "Decay", "Sustain", "Release", "Pos", "Volume"),
        listOf("Algo", "Ratio1", "Ratio2", "Ratio3", "Ratio4", "Level2", "Level3", "Level4", "Feedback", "Attack", "Decay", "Sustain", "Release", "ModEnv", "Detune", "Volume"),
        listOf("KickTune", "KickDec", "SnrTone", "SnrDec", "HatDec", "TomTune", "PercTune", "Drive", "Volume"),
        listOf("Start", "Loop", "Tune", "Cutoff", "Reso", "EnvAmt", "Attack", "Decay", "Sustain", "Release", "Volume"),
        listOf("Bright", "Decay", "Damp", "Width", "Volume")
    )
    val fx = listOf("Filter", "Compressor", "EQ Three", "Saturator", "Bitcrush", "Chorus", "Phaser", "Flanger",
        "Delay", "Reverb", "Tremolo", "Gate", "Pump", "Utility", "Stutter", "RingMod", "Limiter")
    val fxParams: List<List<String>> = listOf(
        listOf("Cutoff", "Reso", "Mode", "LFO", "Rate", "Drive", "Mix"),
        listOf("Thresh", "Ratio", "Attack", "Release", "Makeup", "Mix"),
        listOf("Low", "Mid", "MidFreq", "MidQ", "High", "LowCut"),
        listOf("Drive", "Curve", "Tone", "Output", "Mix"),
        listOf("Bits", "Down", "Mix"),
        listOf("Rate", "Depth", "Delay", "Mix"),
        listOf("Rate", "Depth", "Fdbk", "Center", "Mix"),
        listOf("Rate", "Depth", "Fdbk", "Mix"),
        listOf("Time", "Fdbk", "Tone", "PingPong", "Mix"),
        listOf("Size", "Damp", "Width", "Mix"),
        listOf("Rate", "Depth", "AutoPan", "Shape"),
        listOf("Thresh", "Release", "Floor"),
        listOf("Rate", "Depth", "Curve", "Offset"),
        listOf("Gain", "Width", "Pan", "Mono"),
        listOf("Grid", "Chance", "Interval", "Mix"),
        listOf("Freq", "Mix"),
        listOf("Gain", "Ceiling", "Release")
    )
    val modTypes = listOf("Off", "LFO", "StepSeq", "EnvFollow", "Macro", "Velocity", "ClipPos")
    val modShapes = listOf("Sine", "Tri", "Saw", "Square", "S&H", "SmoothRnd")
    val modTargets = listOf("Off", "Volume", "Pan", "Send A", "Send B", "Strip Cut", "FX Param", "Inst Param")
    val stripType = listOf("Off", "LP", "HP")
    val monitor = listOf("In", "Auto", "Off")
    val pads = listOf("Kick", "Sub", "Snare", "Rim", "Clap", "CHat", "OHat", "Open2", "Shaker", "Crash", "TomL", "TomM", "TomH", "Cowbell", "Perc", "Zap")
    val sliceModes = listOf("Off", "4 Slices", "8 Slices", "16 Slices", "Transients")
    val clipEnvs = listOf("Off", "Fade In", "Fade Out", "Duck (SC)", "Tremolo 1/8", "Gate 1/16")
}

fun faderDb(v: Float): String {
    if (v <= 0.002f) return "-inf"
    val db = if (v >= 0.85f) (v - 0.85f) / 0.15f * 6f else 60f * (v / 0.85f - 1f)
    return String.format("%+.1f dB", db)
}
fun cutHz(v: Float): String {
    val hz = 20.0 * Math.pow(1000.0, v.toDouble())
    return if (hz >= 1000.0) String.format("%.1fk", hz / 1000.0) else "${hz.roundToInt()}"
}

class ClipUi {
    var type by mutableIntStateOf(0)
    var lenBeats by mutableFloatStateOf(4f)
    var name by mutableStateOf("")
    var src by mutableStateOf("")
    var code by mutableStateOf("")
    var info by mutableStateOf(FloatArray(24))
    val markers = mutableStateListOf<Pair<Float, Float>>()
    var sliceMode by mutableIntStateOf(0)
    var envType by mutableIntStateOf(0)
    var envDepth by mutableFloatStateOf(0.5f)
    val empty get() = type == 0
    val frames get() = info[3].toInt()
}

class TrackUi(val id: Int, name0: String, val type: Int, parent0: Int, color0: Int) {
    var name by mutableStateOf(name0)
    var parent by mutableIntStateOf(parent0)
    var color by mutableIntStateOf(color0)
    var folded by mutableStateOf(false)
    var cfg by mutableStateOf(FloatArray(176))
    val clips = Array(Native.MAX_SCENES) { ClipUi() }
    var playing by mutableIntStateOf(-1)
    var queued by mutableIntStateOf(-1)
    var progress by mutableFloatStateOf(0f)
    var recState by mutableIntStateOf(0)
    var hasBuffer by mutableStateOf(false)
    var midiRec by mutableStateOf(false)
    var recSlot by mutableIntStateOf(-1)
    var modOut by mutableFloatStateOf(0f)

    val isGroup get() = type == 2
    val isInst get() = type == 1
    val colorC get() = Pal.trackColors[(color % Pal.trackColors.size + Pal.trackColors.size) % Pal.trackColors.size]
    val instType get() = cfg[16].toInt()
    fun fxType(s: Int) = cfg[17 + s].toInt()
    fun fxOn(s: Int) = cfg[21 + s] > 0.5f
    fun fxParam(s: Int, p: Int) = cfg[41 + s * 8 + p]
    fun instParam(p: Int) = cfg[25 + p]
    fun modCfg(s: Int) = FloatArray(13) { cfg[80 + s * 13 + it] }
    fun routeCfg(r: Int) = FloatArray(5) { cfg[132 + r * 5 + it] }
}
class UiState(val ctx: Context, val scope: CoroutineScope) {
    val tracks = mutableStateListOf<TrackUi>()
    var selTrack by mutableIntStateOf(0)
    var selScene by mutableIntStateOf(0)
    var detailTab by mutableIntStateOf(0)
    var detailOpen by mutableStateOf(true)
    var browserOpen by mutableStateOf(false)
    var arrange by mutableStateOf(false)
    var telemetry by mutableStateOf(false)
    var themeDark by mutableStateOf(false)
    val browser = BrowserState()
    val arr = ArrState()
    val sessVs = ScrollState(0)
    val arrVs = ScrollState(0)
    var sceneCount by mutableIntStateOf(8)
    var bpm by mutableFloatStateOf(175f)
    var beat by mutableFloatStateOf(0f)
    var playing by mutableStateOf(false)
    var metroOn by mutableStateOf(false)
    var globalQ by mutableIntStateOf(5)
    var masterL by mutableFloatStateOf(0f)
    var masterR by mutableFloatStateOf(0f)
    var progress by mutableFloatStateOf(0f)
    var cpu by mutableFloatStateOf(0f)
    var project by mutableStateOf(FloatArray(64))
    val snap = FloatArray(Native.SNAP_SIZE)
    var tick by mutableIntStateOf(0)
    var dialog by mutableStateOf<String?>(null)
    var message by mutableStateOf<String?>(null)
    var pendingLoadTrack = -1
    var pendingLoadSlot = -1
    private var lastClipRev = -1
    private var tapTimes = ArrayList<Long>()
    private var inputOn = false

    val selectedTrack get() = tracks.firstOrNull { it.id == selTrack }
    fun track(id: Int) = tracks.firstOrNull { it.id == id }

    fun boot() {
        Native.buildDemo()
        tracks.clear()
        val demo = listOf(
            TrackUi(7, "1 Drums", 2, -1, 0),
            TrackUi(0, "2 Kick & Snare", 0, 7, 1),
            TrackUi(1, "3 Breaks & Hats", 0, 7, 2),
            TrackUi(2, "4 Reese Bass", 0, -1, 5),
            TrackUi(3, "5 Dark Pad", 0, -1, 8),
            TrackUi(4, "6 Sub / Neuro", 1, -1, 6),
            TrackUi(5, "7 DnB Kit", 1, -1, 3),
            TrackUi(6, "8 FM Arp", 1, -1, 10)
        )
        tracks.addAll(demo)
        val names = arrayOf(
            arrayOf("Metallic Intro", "Break Build", "Neuro Drop"),
            arrayOf("Minimal Hats", "16th Shuffle", "Full Roll"),
            arrayOf("Deep Reese", "Wobble Rise", "Neuro Tear"),
            arrayOf("Dark Fm7", "Tension Pad", "High Atmos"),
            arrayOf("Sub Drone", "Pulse F1", "Neuro Bassline"),
            arrayOf("Minimal Kick", "Breakbeat", "Full DnB"),
            arrayOf("Arp Low", "Arp Motion", "Arp Octave")
        )
        for (i in 0..6) for (s in 0..2) track(i)?.clips?.get(s)?.name = names[i][s]
        selTrack = 0
        scope.launch { delay(120); refreshAll() }
    }

    fun resetDemo() {
        Native.c(Native.OP_STOP, 1)
        for (t in tracks.toList()) Native.c(Native.OP_TRK_DELETE, t.id)
        boot()
        message = "Demo reloaded (175 BPM · F minor)"
    }

    fun newEmpty() {
        Native.c(Native.OP_STOP, 1)
        for (t in tracks.toList()) Native.c(Native.OP_TRK_DELETE, t.id)
        tracks.clear()
        sceneCount = 8; Native.c(Native.OP_BPM, f1 = 175f)
        addTrack(0, -1)?.name = "1 Audio"
        addTrack(1, -1)?.apply { name = "2 Synth"; setInstType(this, 0) }
        selTrack = tracks.first().id; selScene = 0
        message = "New empty project"
    }

    fun visible(): List<TrackUi> {
        val foldedGroups = tracks.filter { it.isGroup && it.folded }.map { it.id }.toSet()
        return tracks.filter { t ->
            var p = t.parent; var hide = false; var g = 0
            while (p >= 0 && g++ < 16) {
                if (p in foldedGroups) { hide = true; break }
                p = track(p)?.parent ?: -1
            }
            !hide
        }
    }

    fun depth(t: TrackUi): Int {
        var d = 0; var p = t.parent
        while (p >= 0 && d < 16) { d++; p = track(p)?.parent ?: -1 }
        return d
    }

    fun refreshAll() {
        Native.projectCfg(project); project = project.copyOf()
        for (t in tracks) { Native.trackCfg(t.id, t.cfg); t.cfg = t.cfg.copyOf() }
        syncClips()
    }

    fun syncClips() {
        val info = FloatArray(24)
        for (t in tracks) {
            for (s in 0 until sceneCount) {
                if (Native.getClipInfo(t.id, s, info)) {
                    val c = t.clips[s]; c.type = info[0].toInt(); c.lenBeats = info[1]; c.info = info.copyOf()
                    c.envType = info[20].toInt(); c.envDepth = info[21]
                    if (c.type == 0) { c.name = ""; c.src = "" }
                    else if (c.name.isEmpty()) c.name = if (c.type == 1) "Audio ${s + 1}" else "Clip ${s + 1}"
                }
            }
        }
    }

    fun poll() {
        Native.snapshot(snap)
        beat = snap[0]; bpm = snap[1]; playing = snap[2] > 0.5f; metroOn = snap[3] > 0.5f
        masterL = snap[4]; masterR = snap[5]; progress = snap[11]; cpu = snap[12]; globalQ = snap[14].toInt()
        val rev = snap[10].toInt()
        if (rev != lastClipRev) { lastClipRev = rev; syncClips() }
        for (t in tracks) {
            val o = Native.SNAP_HDR + t.id * Native.SNAP_TRK
            t.playing = snap[o + 2].toInt(); t.queued = snap[o + 3].toInt(); t.progress = snap[o + 4]
            val rs = snap[o + 5].toInt()
            t.midiRec = rs >= 20; val r2 = rs % 20
            t.hasBuffer = r2 >= 10; t.recState = r2 % 10; t.recSlot = snap[o + 6].toInt(); t.modOut = snap[o + 7]
        }
        pollArrEvents()
        tick++
    }

    fun press(t: TrackUi, s: Int, alt: Boolean = false) {
        selTrack = t.id; selScene = s
        if (t.isGroup) { Native.c(Native.OP_LAUNCH_SCENE, s); return }
        val c = t.clips[s]
        val rec = c.empty && (t.arm || t.isInst)
        if (rec && t.isInst) {
            val len = 8f
            Native.setClipNotes(t.id, s, FloatArray(0), 0, len)
            c.name = "MIDI ${s + 1}"
            scope.launch { delay(40); Native.c(Native.OP_LAUNCH, t.id, s, 2) }
            return
        }
        if (rec && t.type == 0) {
            if (!hasMic()) { dialog = "mic"; return }
            if (!t.hasBuffer) Native.armBuffer(t.id)
            updateInputNeed()
        }
        Native.c(Native.OP_LAUNCH, t.id, s, (if (alt) 1 else 0) or (if (rec) 2 else 0))
    }
    fun release(t: TrackUi, s: Int) = Native.c(Native.OP_RELEASE, t.id, s)
    fun launchScene(s: Int) { selScene = s; Native.c(Native.OP_LAUNCH_SCENE, s) }
    fun stopTrack(t: TrackUi) = Native.c(Native.OP_STOP_TRACK, t.id)
    fun stopAll() = Native.c(Native.OP_STOP_ALL)
    fun setBpm(v: Float) { val b = v.coerceIn(20f, 300f); Native.c(Native.OP_BPM, f1 = b); bpm = b }
    fun setQuant(q: Int) { Native.c(Native.OP_GLOBALQ, q); globalQ = q }
    fun toggleMetro() = Native.c(Native.OP_METRO, if (metroOn) 0 else 1)

    fun tapTempo() {
        val now = SystemClock.elapsedRealtime()
        if (tapTimes.isNotEmpty() && now - tapTimes.last() > 2200) tapTimes.clear()
        tapTimes.add(now)
        if (tapTimes.size > 6) tapTimes.removeAt(0)
        if (tapTimes.size >= 2) {
            val avg = (tapTimes.last() - tapTimes.first()).toFloat() / (tapTimes.size - 1)
            if (avg > 150f) setBpm(60000f / avg)
        }
    }

    fun setTrack(t: TrackUi, p: Int, v: Float) {
        Native.c(Native.OP_TRK_SET, t.id, p, f1 = v)
        val a = t.cfg.copyOf(); a[3 + p] = v; t.cfg = a
        arrRecordAuto(t.id, p, v)
        if (p == Native.T_ARM || p == Native.T_MON) updateInputNeed()
    }
    fun setReturn(r: Int, p: Int, v: Float) {
        Native.c(Native.OP_RET_SET, r, p, f1 = v)
        val a = project.copyOf(); a[if (p == 0) 2 + r else (if (r == 0) 4 else 7) + p - 1] = v; project = a
    }
    fun setMaster(p: Int, v: Float) {
        Native.c(Native.OP_MASTER_SET, 0, p, f1 = v)
        val a = project.copyOf(); val idx = intArrayOf(10, 11, 13, 14, 12, 15, 16)[p]; a[idx] = v; project = a
    }
    fun setSceneBpm(s: Int, v: Float) {
        Native.c(Native.OP_SCENE_BPM, s, f1 = v)
        if (s < 32) { val a = project.copyOf(); a[20 + s] = v; project = a }
    }
    fun setInstType(t: TrackUi, type: Int) {
        Native.setInstrument(t.id, type)
        scope.launch { delay(50); Native.trackCfg(t.id, t.cfg); t.cfg = t.cfg.copyOf() }
    }
    fun setInst(t: TrackUi, p: Int, v: Float) { Native.c(Native.OP_INST_SET, t.id, p, f1 = v); val a = t.cfg.copyOf(); a[25 + p] = v; t.cfg = a }
    fun setFxType(t: TrackUi, slot: Int, type: Int) {
        Native.setEffect(t.id, slot, type)
        scope.launch { delay(50); Native.trackCfg(t.id, t.cfg); t.cfg = t.cfg.copyOf() }
    }
    fun setFx(t: TrackUi, slot: Int, p: Int, v: Float) { Native.c(Native.OP_FX_SET, t.id, slot, p, f1 = v); val a = t.cfg.copyOf(); a[41 + slot * 8 + p] = v; t.cfg = a }
    fun setFxBypass(t: TrackUi, slot: Int, byp: Boolean) { Native.c(Native.OP_FX_BYPASS, t.id, slot, if (byp) 1 else 0); val a = t.cfg.copyOf(); a[21 + slot] = if (byp) 0f else 1f; t.cfg = a }
    fun setMod(t: TrackUi, s: Int, p: Int, v: Float) {
        Native.c(Native.OP_MOD_SET, t.id, s, p, f1 = v)
        val a = t.cfg.copyOf(); val o = 80 + s * 13
        if (p in 0..4) a[o + p] = v else if (p in 10..17) a[o + 5 + p - 10] = v
        t.cfg = a
    }
    fun setRoute(t: TrackUi, r: Int, src: Int, tgt: Int, slot: Int, param: Int, amt: Float) {
        val pk = (src and 3) or ((tgt and 7) shl 2) or ((slot and 3) shl 5) or ((param and 15) shl 7)
        Native.c(Native.OP_ROUTE_SET, t.id, r, pk, amt)
        val a = t.cfg.copyOf(); val o = 132 + r * 5; a[o] = src.toFloat(); a[o + 1] = tgt.toFloat(); a[o + 2] = slot.toFloat(); a[o + 3] = param.toFloat(); a[o + 4] = amt; t.cfg = a
    }
    fun clearRoute(t: TrackUi, r: Int) { Native.c(Native.OP_ROUTE_CLEAR, t.id, r); val a = t.cfg.copyOf(); for (i in 0..4) a[132 + r * 5 + i] = 0f; t.cfg = a }

    fun addTrack(type: Int, parent: Int = -1): TrackUi? {
        val used = tracks.map { it.id }.toSet()
        val id = (0 until Native.MAX_TRACKS).firstOrNull { it !in used } ?: return null
        Native.c(Native.OP_TRK_CREATE, id, type, parent)
        val label = when (type) { 0 -> "Audio"; 1 -> "MIDI"; else -> "Group" }
        val t = TrackUi(id, "${tracks.size + 1} $label", type, parent, tracks.size)
        if (parent >= 0) {
            val idx = tracks.indexOfLast { it.id == parent || it.parent == parent }
            tracks.add(if (idx >= 0) idx + 1 else tracks.size, t)
        } else tracks.add(t)
        if (type == 1) setInstType(t, 0)
        selTrack = id
        scope.launch { delay(50); Native.trackCfg(id, t.cfg); t.cfg = t.cfg.copyOf() }
        return t
    }

    fun deleteTrack(t: TrackUi) {
        if (tracks.size <= 1) return
        for (c in tracks) if (c.parent == t.id) { c.parent = -1; Native.c(Native.OP_TRK_SET, c.id, Native.T_PARENT, f1 = -1f) }
        Native.c(Native.OP_TRK_DELETE, t.id); tracks.remove(t)
        if (selTrack == t.id) selTrack = tracks.first().id
        updateInputNeed()
    }

    fun duplicateClip(t: TrackUi, s: Int) {
        val dst = (s + 1 until sceneCount).firstOrNull { t.clips[it].empty } ?: (if (sceneCount < Native.MAX_SCENES) sceneCount++ else return)
        if (Native.duplicateClip(t.id, s, t.id, dst)) { t.clips[dst].name = t.clips[s].name; t.clips[dst].code = t.clips[s].code; selScene = dst; syncClips() }
    }
    fun deleteClip(t: TrackUi, s: Int) { Native.c(Native.OP_CLIP_CLEAR, t.id, s); t.clips[s].type = 0; t.clips[s].name = ""; t.clips[s].code = "" }
    fun captureScene() {
        if (sceneCount >= Native.MAX_SCENES) return
        val dst = sceneCount; Native.captureScene(dst); sceneCount++
        for (t in tracks) if (t.playing >= 0) t.clips[dst].name = t.clips[t.playing].name
        selScene = dst; syncClips(); message = "Captured to scene ${dst + 1}"
    }

    fun hasMic() = ContextCompat.checkSelfPermission(ctx, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
    fun toggleArm(t: TrackUi) {
        val next = t.cfg[10] < 0.5f
        if (next && !hasMic()) { dialog = "mic"; return }
        if (next && !t.hasBuffer) Native.armBuffer(t.id)
        setTrack(t, Native.T_ARM, if (next) 1f else 0f)
    }
    fun updateInputNeed() {
        val need = hasMic() && tracks.any { it.type == 0 && (it.cfg[10] > 0.5f || it.cfg[11].toInt() == 0) }
        if (need != inputOn) { inputOn = need; Native.nativeSetInput(need) }
    }

    fun requestLoad(t: TrackUi, s: Int) { pendingLoadTrack = t.id; pendingLoadSlot = s; dialog = "openAudio" }
    fun loadAudio(tid: Int, slot: Int, uri: Uri) {
        message = "Decoding audio…"
        scope.launch {
            val r = withContext(Dispatchers.IO) { AudioDecoder.decode(ctx, uri) }
            if (r == null) { message = "Could not decode file"; return@launch }
            if (Native.setClipAudio(tid, slot, r.data, r.frames, r.channels, r.rate, 0f)) {
                val nm = r.name.substringBeforeLast('.')
                track(tid)?.clips?.get(slot)?.apply { name = nm; src = uri.toString() }
                syncClips(); message = "Loaded: $nm"
            } else message = "Load failed"
        }
    }

    fun importMultiple(uris: List<Uri>) {
        val t = selectedTrack
        val targetTrack = if (t != null && t.type == 0) t else addTrack(0, -1) ?: return
        var slot = selScene.coerceIn(0, Native.MAX_SCENES - 1)
        scope.launch {
            var ok = 0
            for (u in uris) {
                while (slot < Native.MAX_SCENES && !targetTrack.clips[slot].empty) slot++
                if (slot >= Native.MAX_SCENES) break
                if (slot >= sceneCount) sceneCount = slot + 1
                val r = withContext(Dispatchers.IO) { AudioDecoder.decode(ctx, u) } ?: continue
                if (Native.setClipAudio(targetTrack.id, slot, r.data, r.frames, r.channels, r.rate, 0f)) {
                    targetTrack.clips[slot].apply { name = r.name.substringBeforeLast('.'); src = u.toString() }
                    ok++; slot++
                }
            }
            syncClips()
            message = if (ok > 0) "Imported $ok sample(s) to ${targetTrack.name}" else "Could not decode files"
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/Native.kt': '''package com.minidaw.app

object Native {
    init { System.loadLibrary("minidaw") }

    const val MAX_TRACKS = 128
    const val MAX_SCENES = 128
    const val SNAP_HDR = 16
    const val SNAP_TRK = 8
    const val SNAP_SIZE = SNAP_HDR + MAX_TRACKS * SNAP_TRK

    const val OP_PLAY = 1
    const val OP_STOP = 2
    const val OP_BPM = 3
    const val OP_GLOBALQ = 4
    const val OP_METRO = 5
    const val OP_LAUNCH = 10
    const val OP_RELEASE = 11
    const val OP_STOP_TRACK = 12
    const val OP_STOP_ALL = 13
    const val OP_LAUNCH_SCENE = 14
    const val OP_TRK_SET = 20
    const val OP_RET_SET = 21
    const val OP_MASTER_SET = 22
    const val OP_SCENE_BPM = 23
    const val OP_TRK_CREATE = 25
    const val OP_TRK_DELETE = 26
    const val OP_CLIP_SET = 30
    const val OP_CLIP_CLEAR = 31
    const val OP_INST_SET = 40
    const val OP_NOTE_ON = 42
    const val OP_NOTE_OFF = 43
    const val OP_ALL_OFF = 44
    const val OP_MIDI_REC = 46
    const val OP_FX_SET = 51
    const val OP_FX_BYPASS = 52
    const val OP_MOD_SET = 60
    const val OP_ROUTE_SET = 61
    const val OP_ROUTE_CLEAR = 62
    const val OP_ARR_ON = 81
    const val OP_ARR_REC = 82
    const val OP_SEEK = 83
    const val OP_WARP_MK = 84

    const val T_VOL = 0
    const val T_PAN = 1
    const val T_SENDA = 2
    const val T_SENDB = 3
    const val T_ACTIVE = 4
    const val T_SOLO = 5
    const val T_XF = 6
    const val T_ARM = 7
    const val T_MON = 8
    const val T_STRIP = 9
    const val T_CUT = 10
    const val T_RES = 11
    const val T_DRIVE = 12
    const val T_PARENT = 13

    const val C_GAIN = 0
    const val C_TRANSPOSE = 1
    const val C_LOOP = 2
    const val C_WARP = 4
    const val C_LEN = 5
    const val C_LMODE = 6
    const val C_LEGATO = 7
    const val C_LQ = 8
    const val C_ACTA = 9
    const val C_ACTB = 10
    const val C_CHANCE = 11
    const val C_REPEATS = 12
    const val C_RELEASE = 13
    const val C_START = 14
    const val C_REVERSE = 15
    const val C_BPM = 16
    const val C_DETUNE = 17
    const val C_ENV_TYPE = 18
    const val C_ENV_DEPTH = 19

    external fun nativeStart(canRecord: Boolean): Boolean
    external fun nativeStop()
    external fun nativeSetInput(on: Boolean)
    external fun nativeCheckInput()
    external fun nativeXRuns(): Int
    external fun nativeScrubs(): Int
    external fun buildDemo()

    external fun cmd(op: Int, a: Int, b: Int, c: Int, f1: Float, f2: Float)
    external fun snapshot(out: FloatArray)

    external fun setClipAudio(t: Int, s: Int, data: FloatArray, frames: Int, ch: Int, rate: Int, bars: Float): Boolean
    external fun setClipNotes(t: Int, s: Int, data: FloatArray?, count: Int, lenBeats: Float): Boolean
    external fun getNotes(t: Int, s: Int, out: FloatArray): Int
    external fun getClipInfo(t: Int, s: Int, out: FloatArray): Boolean
    external fun duplicateClip(t: Int, s: Int, t2: Int, s2: Int): Boolean
    external fun captureScene(dst: Int)

    external fun trackCfg(t: Int, out: FloatArray): Boolean
    external fun projectCfg(out: FloatArray)
    external fun setInstrument(t: Int, type: Int): Boolean
    external fun setEffect(t: Int, slot: Int, type: Int): Boolean
    external fun setInstrumentSample(t: Int, data: FloatArray, frames: Int, ch: Int, rate: Int, root: Int): Boolean
    external fun armBuffer(t: Int)

    external fun exportToFd(fd: Int, source: Int, srcTrack: Int, startScene: Int, beats: Double, tailSec: Double,
                            preFader: Boolean, ignoreMute: Boolean, bits: Int, dither: Boolean, normalize: Boolean): Int
    external fun bounce(source: Int, srcTrack: Int, startScene: Int, beats: Double, tailSec: Double,
                        preFader: Boolean, dstTrack: Int, dstSlot: Int): Int
    external fun cancelRender()

    external fun evalStrudel(code: String, meta: FloatArray, notesOut: FloatArray): String
    external fun analyzerSetEnabled(on: Boolean)
    external fun analyzerStats(out: FloatArray)
    external fun analyzerScope(l: FloatArray, r: FloatArray, n: Int)
    external fun analyzerReset()
    external fun splitStems(t: Int, s: Int, dst: IntArray): Boolean
    external fun waveform(t: Int, s: Int, bins: Int, out: FloatArray): Int
    external fun setArrangement(places: FloatArray, nPlaces: Int, lanes: FloatArray, laneFloats: Int): Boolean
    external fun setArrExportStart(beat: Double)
    external fun pollArrEvents(out: FloatArray): Int

    fun c(op: Int, a: Int = 0, b: Int = 0, c: Int = 0, f1: Float = 0f, f2: Float = 0f) = cmd(op, a, b, c, f1, f2)
    fun clip(t: Int, s: Int, p: Int, v: Float) = cmd(OP_CLIP_SET, t, s, p, v, 0f)
    fun warpMk(t: Int, s: Int, idx: Int, beat: Float, src: Float) = cmd(OP_WARP_MK, t, s, idx, beat, src)
}
''',
    'app/src/main/java/com/minidaw/app/NoteEditor.kt': '''package com.minidaw.app

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

data class NoteItem(val start: Float, val len: Float, val pitch: Int, val vel: Int)

private val NOTE_NAMES = arrayOf("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
private val FLAT_NAMES = arrayOf("C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B")
private val BLACK = booleanArrayOf(false, true, false, true, false, false, true, false, true, false, true, false)

@Composable
fun PianoRoll(ui: UiState, t: TrackUi, s: Int, readOnly: Boolean = false, modifier: Modifier = Modifier) {
    val isDrum = t.instType == 4
    val clip = t.clips[s]
    val notes = remember(t.id, s) { mutableStateListOf<NoteItem>() }
    var lenBeats by remember(t.id, s) { mutableFloatStateOf(max(1f, clip.lenBeats)) }
    var grid by remember { mutableFloatStateOf(0.25f) }
    var oct by remember { mutableIntStateOf(3) }
    var snapScale by remember { mutableStateOf(true) }
    val measurer = rememberTextMeasurer()

    fun reload() {
        val raw = FloatArray(512 * 4); val n = Native.getNotes(t.id, s, raw)
        notes.clear(); for (i in 0 until n) notes.add(NoteItem(raw[i * 4], raw[i * 4 + 1], raw[i * 4 + 2].toInt(), raw[i * 4 + 3].toInt()))
        lenBeats = max(1f, clip.lenBeats)
    }
    fun push() {
        val f = FloatArray(notes.size * 4)
        notes.forEachIndexed { i, n -> f[i * 4] = n.start; f[i * 4 + 1] = n.len; f[i * 4 + 2] = n.pitch.toFloat(); f[i * 4 + 3] = n.vel.toFloat() }
        Native.setClipNotes(t.id, s, f, notes.size, lenBeats)
        if (clip.name.isEmpty()) clip.name = "MIDI ${s + 1}"
    }
    LaunchedEffect(t.id, s, clip.type, clip.lenBeats) { reload() }
    ui.tick
    LaunchedEffect(ui.tick) { if (t.midiRec && t.playing == s) reload() }

    val base = if (isDrum) 36 else oct * 12
    val rows = if (isDrum) 16 else 24

    Column(modifier) {
        if (!readOnly) Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            Text("GRID", color = Pal.dim, fontSize = 9.sp)
            for (g in floatArrayOf(1f, 0.5f, 0.25f, 0.125f)) Btn("1/${(4 / g).toInt()}", grid == g, Modifier.width(34.dp).height(22.dp)) { grid = g }
            Text("BARS", color = Pal.dim, fontSize = 9.sp, modifier = Modifier.padding(start = 4.dp))
            for (b in intArrayOf(1, 2, 4, 8)) Btn("$b", abs(lenBeats - b * 4f) < 0.01f, Modifier.width(26.dp).height(22.dp)) { lenBeats = b * 4f; push() }
            if (!isDrum) {
                Btn("Oct−", false, Modifier.width(36.dp).height(22.dp)) { oct = max(1, oct - 1) }
                Text("C$oct", color = Pal.text, fontSize = 10.sp)
                Btn("Oct+", false, Modifier.width(36.dp).height(22.dp)) { oct = min(6, oct + 1) }
                Btn("InScale", snapScale && ScaleState.enabled, Modifier.width(50.dp).height(22.dp), Pal.orange) { snapScale = !snapScale }
            }
            Btn("Clear", false, Modifier.width(40.dp).height(22.dp), Pal.red) { notes.clear(); push() }
        }
        var dragIdx by remember { mutableIntStateOf(-1) }
        var dragResize by remember { mutableStateOf(false) }
        var dragOff by remember { mutableFloatStateOf(0f) }
        var dragOrigPitch by remember { mutableIntStateOf(60) }
        Canvas(Modifier.fillMaxWidth().height(if (readOnly) 120.dp else 185.dp).background(Pal.panel)
            .pointerInput(t.id, s, base, rows, grid, lenBeats, readOnly, snapScale, ScaleState.root, ScaleState.scaleIdx, ScaleState.enabled) {
                if (readOnly) return@pointerInput
                awaitPointerEventScope {
                    while (true) {
                        val ev = awaitPointerEvent()
                        val ch = ev.changes.firstOrNull() ?: continue
                        val lw = 38f; val gw = size.width - lw; val rh = size.height / rows
                        val x = ch.position.x - lw; val y = ch.position.y
                        val row = (rows - 1 - floor(y / rh).toInt()).coerceIn(0, rows - 1)
                        val rawPitch = base + row
                        val pitch = if (!isDrum && snapScale && ScaleState.enabled) ScaleState.snapToScale(rawPitch) else rawPitch
                        val beat = (x / gw * lenBeats).coerceIn(0f, lenBeats - 0.05f)
                        if (ch.pressed && !ch.previousPressed) {
                            if (x < 0f) { Native.c(Native.OP_NOTE_ON, t.id, pitch, 110); dragIdx = -2; dragOrigPitch = pitch }
                            else {
                                val hit = notes.indexOfLast { it.pitch == rawPitch && beat >= it.start && beat <= it.start + it.len }
                                if (hit >= 0) {
                                    dragIdx = hit; val n = notes[hit]
                                    dragResize = beat >= n.start + n.len - max(grid * 0.6f, lenBeats * 0.03f)
                                    dragOff = beat - n.start
                                } else {
                                    val st = floor(beat / grid) * grid
                                    notes.add(NoteItem(st, grid, pitch, 105)); dragIdx = notes.lastIndex; dragResize = true; dragOff = 0f
                                    Native.c(Native.OP_NOTE_ON, t.id, pitch, 105); push()
                                }
                            }
                        } else if (ch.pressed && dragIdx >= 0) {
                            val n = notes[dragIdx]
                            if (dragResize) {
                                val nl = max(grid, ((beat - n.start) / grid).roundToInt() * grid)
                                notes[dragIdx] = n.copy(len = min(lenBeats - n.start, nl))
                            } else {
                                val ns = (floor((beat - dragOff) / grid) * grid).coerceIn(0f, lenBeats - n.len)
                                val np = if (!isDrum && snapScale && ScaleState.enabled) ScaleState.snapToScale(rawPitch) else rawPitch
                                notes[dragIdx] = n.copy(start = ns, pitch = np)
                            }
                        } else if (!ch.pressed && ch.previousPressed) {
                            if (dragIdx == -2) Native.c(Native.OP_NOTE_OFF, t.id, dragOrigPitch)
                            else if (dragIdx >= 0) { Native.c(Native.OP_ALL_OFF, t.id); push() }
                            dragIdx = -1
                        }
                        ch.consume()
                    }
                }
            }) {
            ui.tick
            val lw = 38f; val gw = size.width - lw; val rh = size.height / rows
            val useFlats = ScaleState.root in setOf(1, 3, 5, 8, 10)
            for (r in 0 until rows) {
                val p = base + r; val y = (rows - 1 - r) * rh
                val inSc = isDrum || ScaleState.isInScale(p)
                val bg = when {
                    isDrum -> if (r % 2 == 0) Pal.panel else Pal.panel2
                    !ScaleState.enabled -> if (BLACK[p % 12]) Pal.field else Pal.panel
                    inSc && ((p - ScaleState.root) % 12 + 12) % 12 == 0 -> Pal.orange.copy(alpha = 0.22f)
                    inSc -> if (BLACK[p % 12]) Pal.panel2 else Pal.panel
                    else -> Pal.field.copy(alpha = 0.72f)
                }
                drawRect(bg, Offset(lw, y), Size(gw, rh))
                drawRect(if (isDrum) Pal.panel2 else if (BLACK[p % 12]) Color.Black else Color(0xFFD8D8DC), Offset(0f, y), Size(lw - 1f, rh - 0.5f))
                if (rh >= 7f) {
                    val nm = if (isDrum) Names.pads[r] else "${if (useFlats) FLAT_NAMES[p % 12] else NOTE_NAMES[p % 12]}${p / 12 - 1}"
                    val col = if (isDrum) Pal.text else if (BLACK[p % 12]) (if (inSc) Pal.orange else Color.White) else Color.Black
                    val lay = measurer.measure(nm, TextStyle(color = col, fontSize = 8.sp))
                    drawText(lay, topLeft = Offset(3f, y + (rh - lay.size.height) / 2f))
                }
                drawLine(Pal.line, Offset(0f, y), Offset(size.width, y), 0.5f)
            }
            val steps = (lenBeats / grid).toInt()
            for (k in 0..steps) {
                val b = k * grid; val x = lw + b / lenBeats * gw
                val col = when { abs(b % 4f) < 1e-4f -> Pal.orange.copy(alpha = 0.6f); abs(b % 1f) < 1e-4f -> Pal.line; else -> Pal.line.copy(alpha = 0.35f) }
                drawLine(col, Offset(x, 0f), Offset(x, size.height), 1f)
            }
            for (n in notes) {
                val r = n.pitch - base; if (r !in 0 until rows) continue
                val x = lw + n.start / lenBeats * gw; val w = max(4f, n.len / lenBeats * gw); val y = (rows - 1 - r) * rh
                val inSc = isDrum || ScaleState.isInScale(n.pitch)
                drawRect(if (inSc) t.colorC else Pal.dim, Offset(x + 0.5f, y + 0.5f), Size(w - 1f, rh - 1f))
                drawRect(Color.White.copy(alpha = 0.4f), Offset(x + 0.5f, y + 0.5f), Size(w - 1f, rh - 1f), style = Stroke(1f))
            }
            val pr = if (t.playing == s) ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK + 4] else -1f
            if (pr >= 0f) drawLine(Pal.red, Offset(lw + pr * gw, 0f), Offset(lw + pr * gw, size.height), 2f)
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/SessionUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.roundToInt

val COL_W = 86.dp
val ROW_H = 38.dp
val SCENE_W = 64.dp

@Composable
fun SessionView(ui: UiState, isPortrait: Boolean = false, modifier: Modifier = Modifier) {
    val vis = ui.visible()
    val hs = rememberScrollState()
    val vs = ui.sessVs
    var ioOpen by remember { mutableStateOf(false) }

    val colW = if (isPortrait) 68.dp else COL_W
    val rowH = if (isPortrait) 44.dp else ROW_H
    val sceneW = if (isPortrait) 50.dp else SCENE_W

    Column(modifier.background(Pal.bg)) {
        Row(Modifier.fillMaxWidth().height(26.dp).background(Pal.panel).padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
            Btn("+Audio", false, Modifier.width(48.dp).height(20.dp), Pal.orange) { ui.addTrack(0, -1) }
            Btn("+MIDI", false, Modifier.width(44.dp).height(20.dp), Pal.blue) { ui.addTrack(1, -1) }
            Btn("+Grp", false, Modifier.width(38.dp).height(20.dp), Pal.yellow) { ui.addTrack(2, -1) }
            Btn("I/O", ioOpen, Modifier.width(30.dp).height(20.dp)) { ioOpen = !ioOpen }
            Spacer(Modifier.weight(1f))
            Btn("+Scene", false, Modifier.width(48.dp).height(20.dp)) { if (ui.sceneCount < Native.MAX_SCENES) ui.sceneCount++ }
            Btn("Capt", false, Modifier.width(38.dp).height(20.dp), Pal.green) { ui.captureScene() }
            Btn("■ All", false, Modifier.width(42.dp).height(20.dp), Pal.red) { ui.stopAll() }
        }
        Row(Modifier.fillMaxWidth().background(Pal.panel2).padding(vertical = 2.dp)) {
            Row(Modifier.weight(1f).horizontalScroll(hs)) {
                for (t in vis) TrackHeader(ui, t, Modifier.width(colW).padding(end = 2.dp))
            }
            Box(Modifier.width(sceneW).height(24.dp).padding(end = 2.dp).background(Pal.panel), contentAlignment = Alignment.Center) {
                Text("SCENE", color = Pal.dim, fontSize = 9.sp)
            }
        }
        Row(Modifier.weight(1f).fillMaxWidth()) {
            Column(Modifier.weight(1f).fillMaxHeight().horizontalScroll(hs).verticalScroll(vs)) {
                for (s in 0 until ui.sceneCount) {
                    Row(Modifier.height(rowH).padding(bottom = 2.dp)) {
                        for (t in vis) ClipSlot(ui, t, s, Modifier.width(colW).fillMaxHeight().padding(end = 2.dp))
                    }
                }
            }
            Column(Modifier.width(sceneW).fillMaxHeight().verticalScroll(vs)) {
                for (s in 0 until ui.sceneCount) {
                    val sel = ui.selScene == s
                    Row(Modifier.fillMaxWidth().height(rowH).padding(bottom = 2.dp, end = 2.dp)
                        .background(if (sel) Pal.orange.copy(alpha = 0.25f) else Pal.panel, RoundedCornerShape(2.dp))
                        .border(1.dp, if (sel) Pal.orange else Pal.line, RoundedCornerShape(2.dp))
                        .clickable { ui.launchScene(s) }.padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("▶ ${s + 1}", color = Pal.text, fontSize = 10.sp, modifier = Modifier.weight(1f))
                        val sb = if (s < 32) ui.project[20 + s] else 0f
                        if (sb > 20f) Text("${sb.toInt()}", color = Pal.yellow, fontSize = 8.sp)
                    }
                }
            }
        }
        if (ioOpen) IoStrip(ui)
        LiveMixerStrip(ui, vis, hs, colW, sceneW)
    }
}

@Composable
private fun TrackHeader(ui: UiState, t: TrackUi, modifier: Modifier) {
    val sel = ui.selTrack == t.id
    val d = ui.depth(t)
    Column(modifier.background(if (sel) Pal.panel else Pal.panel2, RoundedCornerShape(topStart = 3.dp, topEnd = 3.dp))
        .border(1.dp, if (sel) Color.White else Pal.line, RoundedCornerShape(topStart = 3.dp, topEnd = 3.dp))
        .pointerInput(t.id) { detectTapGestures(onTap = { ui.selTrack = t.id }, onLongPress = { ui.selTrack = t.id; ui.dialog = "rename" }) }) {
        Box(Modifier.fillMaxWidth().height(3.dp).background(t.colorC))
        Row(Modifier.fillMaxWidth().padding(start = (3 + d * 6).dp, end = 3.dp, top = 2.dp, bottom = 2.dp), verticalAlignment = Alignment.CenterVertically) {
            if (t.isGroup) Text(if (t.folded) "▸ " else "▾ ", color = Pal.text, fontSize = 11.sp, modifier = Modifier.clickable { t.folded = !t.folded })
            Text(t.name, color = Pal.text, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
        }
    }
}
@Composable
private fun ClipSlot(ui: UiState, t: TrackUi, s: Int, modifier: Modifier) {
    ui.tick
    val clip = t.clips[s]
    val isPlay = t.playing == s
    val isQ = t.queued == s
    val isRec = t.recState == 2 && t.recSlot == s || (t.midiRec && isPlay)
    val sel = ui.selTrack == t.id && ui.selScene == s
    val blink = ((ui.beat * 4f).toInt() and 1) == 0

    val bg = when {
        isRec -> if (blink) Pal.red else Pal.red.copy(alpha = 0.45f)
        isPlay -> if (clip.empty) Pal.green.copy(alpha = 0.5f) else t.colorC
        isQ && blink -> Pal.green.copy(alpha = 0.55f)
        !clip.empty -> t.colorC.copy(alpha = 0.34f)
        else -> Pal.panel.copy(alpha = 0.75f)
    }

    Box(modifier.clip(RoundedCornerShape(2.dp)).background(bg)
        .border(if (sel) 1.5.dp else 0.5.dp, if (sel) Color.White else Pal.line, RoundedCornerShape(2.dp))
        .pointerInput(t.id, s, clip.type, t.arm) {
            detectTapGestures(
                onPress = {
                    val mode = clip.info[9].toInt()
                    ui.press(t, s)
                    tryAwaitRelease()
                    if (mode == 1) ui.release(t, s)
                },
                onLongPress = {
                    ui.selTrack = t.id; ui.selScene = s; ui.detailOpen = true
                    if (clip.empty && t.type == 0) ui.requestLoad(t, s)
                    else if (clip.empty && t.isInst) { Native.setClipNotes(t.id, s, FloatArray(0), 0, 8f); ui.detailTab = 1 }
                    else ui.detailTab = if (clip.type == 2) 1 else 0
                }
            )
        }) {
        if (isPlay && !clip.empty) {
            Box(Modifier.fillMaxWidth(t.progress.coerceIn(0f, 1f)).height(3.dp).align(Alignment.BottomStart).background(Pal.green))
        }
        Row(Modifier.fillMaxSize().padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            val icon = when {
                isRec -> "●"; isPlay -> "▶"; isQ -> "◔"
                t.isGroup -> "▶"; !clip.empty -> "▸"; t.arm && t.type == 0 -> "●"; else -> "■"
            }
            val icCol = when {
                isRec || (t.arm && t.type == 0 && clip.empty) -> Pal.red
                isPlay || isQ -> Pal.green
                !clip.empty -> t.colorC
                else -> Pal.dim.copy(alpha = 0.5f)
            }
            Text(icon, color = icCol, fontSize = 9.sp, modifier = Modifier.padding(end = 3.dp))
            Text(if (t.isGroup) "Scene ${s + 1}" else clip.name, color = Pal.text, fontSize = 9.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
        }
    }
}

@Composable
private fun IoStrip(ui: UiState) {
    val t = ui.selectedTrack ?: return
    val c = t.cfg
    val groups = ui.tracks.filter { it.isGroup && it.id != t.id }
    Row(Modifier.fillMaxWidth().height(26.dp).background(Pal.panel2).horizontalScroll(rememberScrollState()).padding(horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("${t.name}:", color = t.colorC, fontSize = 10.sp)
        if (t.type == 0) Chooser(Names.monitor.map { "Mon $it" }, c[11].toInt(), { ui.setTrack(t, Native.T_MON, it.toFloat()) }, Modifier.width(72.dp))
        Chooser(listOf("→ Master") + groups.map { "→ ${it.name}" },
            if (t.parent < 0) 0 else groups.indexOfFirst { it.id == t.parent }.let { if (it < 0) 0 else it + 1 },
            { idx -> val p = if (idx == 0) -1 else groups[idx - 1].id; t.parent = p; Native.c(Native.OP_TRK_SET, t.id, Native.T_PARENT, f1 = p.toFloat()) }, Modifier.width(96.dp))
        Btn("Rename", false, Modifier.width(48.dp).height(20.dp)) { ui.dialog = "rename" }
        if (ui.tracks.size > 1) Btn("Delete", false, Modifier.width(44.dp).height(20.dp), Pal.red) { ui.deleteTrack(t) }
    }
}

@Composable
private fun LiveMixerStrip(ui: UiState, vis: List<TrackUi>, hs: ScrollState, colW: androidx.compose.ui.unit.Dp, sceneW: androidx.compose.ui.unit.Dp) {
    ui.tick
    Box(Modifier.fillMaxWidth().height(1.dp).background(Pal.line))
    Row(Modifier.fillMaxWidth().height(104.dp).background(Pal.panel)) {
        Row(Modifier.weight(1f).fillMaxHeight().horizontalScroll(hs).padding(vertical = 3.dp)) {
            for (t in vis) {
                val c = t.cfg
                Column(Modifier.width(colW).fillMaxHeight().padding(end = 2.dp)
                    .background(if (ui.selTrack == t.id) Pal.panel2 else Pal.bg, RoundedCornerShape(2.dp)).padding(3.dp),
                    verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                        Btn("■", false, Modifier.weight(1f).height(17.dp)) { ui.stopTrack(t) }
                        Btn("${t.id + 1}", c[7] > 0.5f, Modifier.weight(1f).height(17.dp), Pal.yellow) { ui.setTrack(t, Native.T_ACTIVE, if (c[7] > 0.5f) 0f else 1f) }
                        Btn("S", c[8] > 0.5f, Modifier.weight(1f).height(17.dp), Pal.blue) { ui.setTrack(t, Native.T_SOLO, if (c[8] > 0.5f) 0f else 1f) }
                        if (!t.isGroup) Btn("●", c[10] > 0.5f, Modifier.weight(1f).height(17.dp), Pal.red) { ui.toggleArm(t) }
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(2.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("A", color = Pal.dim, fontSize = 8.sp)
                        HSlider(c[5], { ui.setTrack(t, Native.T_SENDA, it) }, Modifier.weight(1f).height(10.dp), Pal.blue)
                        Text("B", color = Pal.dim, fontSize = 8.sp)
                        HSlider(c[6], { ui.setTrack(t, Native.T_SENDB, it) }, Modifier.weight(1f).height(10.dp), Pal.blue)
                    }
                    HSlider((c[4] + 1f) / 2f, { ui.setTrack(t, Native.T_PAN, it * 2f - 1f) }, Modifier.fillMaxWidth().height(10.dp), Pal.orange, 0.5f)
                    Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                        VSlider(c[3], { ui.setTrack(t, Native.T_VOL, it) }, Modifier.weight(1f).fillMaxHeight(), t.colorC, 0.85f)
                        val l = ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK]; val r = ui.snap[Native.SNAP_HDR + t.id * Native.SNAP_TRK + 1]
                        Meter(l, r, Modifier.width(8.dp).fillMaxHeight())
                    }
                }
            }
        }
        val p = ui.project
        Column(Modifier.width(sceneW).fillMaxHeight().background(Pal.panel2).padding(3.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("MST", color = Pal.green, fontSize = 9.sp)
            Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                VSlider(p[10], { ui.setMaster(0, it) }, Modifier.weight(1f).fillMaxHeight(), Pal.green, 0.85f)
                Meter(ui.masterL, ui.masterR, Modifier.width(9.dp).fillMaxHeight())
            }
            Text(faderDb(p[10]), color = Pal.dim, fontSize = 8.sp, maxLines = 1)
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/SynthUi.kt': '''package com.minidaw.app

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.*

@Composable
fun SynthView(ui: UiState) {
    val t = ui.selectedTrack
    var sub by remember { mutableIntStateOf(0) }
    Column(Modifier.fillMaxSize().background(Pal.bg).padding(4.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        if (t == null) { Text("Select a track in SESSION", color = Pal.dim, fontSize = 12.sp); return@Column }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(t.name, color = t.colorC, fontSize = 12.sp)
            if (t.isInst) Chooser(Names.inst, t.instType.coerceIn(0, Names.inst.lastIndex), { ui.setInstType(t, it) }, Modifier.width(120.dp))
            Spacer(Modifier.weight(1f))
            val tabs = if (t.isInst) listOf("Inst", "Notes", "FX", "Mod") else listOf("FX", "Mod")
            val cur = sub.coerceIn(0, tabs.lastIndex)
            tabs.forEachIndexed { idx, lb ->
                Btn(lb, cur == idx, Modifier.width(50.dp).height(22.dp), Pal.orange) { sub = idx }
            }
        }
        val tab = if (t.isInst) sub else sub + 2
        when (tab) {
            0 -> InstrumentPage(ui, t)
            1 -> NotesPage(ui, t)
            2 -> FxPage(ui, t)
            else -> ModPage(ui, t)
        }
    }
}

@Composable
private fun InstrumentPage(ui: UiState, t: TrackUi) {
    val type = t.instType
    if (type < 0) { Text("No instrument", color = Pal.dim, fontSize = 11.sp); return }
    val names = Names.instParams[type]
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        if (type in 0..2) {
            AbletonWavetableModule(ui, t, type)
        }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            if (type == 5) {
                Btn("Load sample into Sampler…", false, Modifier.fillMaxWidth().height(26.dp), Pal.orange) { ui.requestLoad(t, -2) }
            }
            names.forEachIndexed { i, nm ->
                if (type in 0..2 && i in listOf(0, 1, 7, 8, 10, 11, 12, 13)) return@forEachIndexed
                val v = t.instParam(i)
                when {
                    type <= 2 && (i == 0 || i == 1) -> Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text(nm, color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(68.dp))
                        Chooser(Names.waves, (v * 13.99f).toInt(), { ui.setInst(t, i, it / 13.99f + 0.01f) }, Modifier.weight(1f))
                    }
                    type == 3 && i == 0 -> Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text("Algorithm", color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(68.dp))
                        Chooser(listOf("1: 2→1", "2: 2→1 + 3", "3: 4→3→2→1", "4: 2→1 + 4→3", "5: 4→(1,2,3)", "6: 1+2+3+4"), (v * 5.99f).toInt(), { ui.setInst(t, 0, it / 5.99f + 0.01f) }, Modifier.weight(1f))
                    }
                    type == 5 && i == 1 -> Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Loop", color = Pal.dim, fontSize = 10.sp, modifier = Modifier.width(68.dp))
                        Btn(if (v > 0.5f) "On" else "Off", v > 0.5f, Modifier.width(56.dp).height(22.dp)) { ui.setInst(t, 1, if (v > 0.5f) 0f else 1f) }
                    }
                    else -> {
                        val txt = when {
                            i == 7 && type <= 2 || i == 3 && type == 5 -> cutHz(v)
                            i == 3 && type <= 2 -> String.format("%+.0f ct", (v - 0.5f) * 100f)
                            i == 5 && type <= 2 -> "${1 + (v * 4.99f).toInt()}x"
                            else -> "${(v * 100).roundToInt()}%"
                        }
                        ParamRow(nm, v, txt, { ui.setInst(t, i, it) }, t.colorC)
                    }
                }
            }
        }
        if (type == 4) DrumPads(t) else ScaleKeyboardAndChords(t)
    }
}

@Composable
private fun AbletonWavetableModule(ui: UiState, t: TrackUi, type: Int) {
    val w1 = (t.instParam(0) * 13.99f).toInt()
    val w2 = (t.instParam(1) * 13.99f).toInt()
    val pos = t.instParam(14)
    val cut = t.instParam(7)
    val res = t.instParam(8)
    val atk = t.instParam(10)
    val dec = t.instParam(11)
    val sus = t.instParam(12)
    val rel = t.instParam(13)

    Row(
        Modifier.fillMaxWidth().height(92.dp).background(Pal.panel, RoundedCornerShape(4.dp)).border(1.dp, Pal.line, RoundedCornerShape(4.dp)).padding(4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Column(Modifier.weight(1.2f).fillMaxHeight().background(Pal.field, RoundedCornerShape(3.dp)).padding(4.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (type == 2) "WAVETABLE OSC" else "OSC 1 / 2", color = Pal.cyan, fontSize = 8.sp, modifier = Modifier.weight(1f))
                Text(Names.waves.getOrElse(w1) { "Saw" }, color = Pal.orange, fontSize = 8.sp, modifier = Modifier.clickable {
                    ui.setInst(t, 0, ((w1 + 1) % Names.waves.size) / 13.99f + 0.01f)
                })
            }
            Canvas(Modifier.weight(1f).fillMaxWidth()) {
                val mid = size.height / 2f
                val path = Path()
                for (i in 0..48) {
                    val x = i / 48f * size.width
                    val ph = i / 48f
                    val y1 = sin(2.0 * PI * ph + pos * PI).toFloat()
                    val y2 = (2f * ph - 1f) * (1f - pos) + sin(6.0 * PI * ph).toFloat() * pos
                    val y = mid - (y1 * 0.5f + y2 * 0.5f) * mid * 0.85f
                    if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
                }
                drawPath(path, Pal.cyan, style = Stroke(1.8f))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                Text("Pos", color = Pal.dim, fontSize = 8.sp)
                HSlider(pos, { ui.setInst(t, 14, it) }, Modifier.weight(1f).height(10.dp), Pal.cyan)
                Text("W2", color = Pal.dim, fontSize = 8.sp, modifier = Modifier.clickable {
                    ui.setInst(t, 1, ((w2 + 1) % Names.waves.size) / 13.99f + 0.01f)
                })
            }
        }

        Column(Modifier.weight(1.1f).fillMaxHeight().background(Pal.field, RoundedCornerShape(3.dp)).padding(4.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("FILTER LP24", color = Pal.orange, fontSize = 8.sp, modifier = Modifier.weight(1f))
                Text(cutHz(cut), color = Pal.text, fontSize = 8.sp)
            }
            Canvas(Modifier.weight(1f).fillMaxWidth()) {
                val path = Path()
                val cx = cut.coerceIn(0.05f, 0.95f) * size.width
                val peakY = size.height * (0.65f - res * 0.55f)
                path.moveTo(0f, size.height * 0.65f)
                path.lineTo((cx - 18f).coerceAtLeast(0f), size.height * 0.65f)
                path.quadraticTo(cx, peakY, (cx + 14f).coerceAtMost(size.width), size.height * 0.85f)
                path.lineTo(size.width, size.height)
                drawPath(path, Pal.orange, style = Stroke(1.8f))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                HSlider(cut, { ui.setInst(t, 7, it) }, Modifier.weight(1f).height(10.dp), Pal.orange)
                HSlider(res, { ui.setInst(t, 8, it) }, Modifier.weight(0.7f).height(10.dp), Pal.yellow)
            }
        }

        Column(Modifier.weight(1.1f).fillMaxHeight().background(Pal.field, RoundedCornerShape(3.dp)).padding(4.dp)) {
            Text("AMP ENV (ADSR)", color = Pal.green, fontSize = 8.sp)
            Canvas(Modifier.weight(1f).fillMaxWidth()) {
                val w = size.width; val h = size.height
                val ax = atk * w * 0.25f
                val dx = ax + dec * w * 0.25f
                val sx = w * 0.72f
                val rx = sx + rel * w * 0.28f
                val sy = h * (1f - sus * 0.85f)
                val path = Path()
                path.moveTo(0f, h)
                path.lineTo(ax, h * 0.1f)
                path.lineTo(dx, sy)
                path.lineTo(sx, sy)
                path.lineTo(rx.coerceAtMost(w), h)
                drawPath(path, Pal.green, style = Stroke(1.8f))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                HSlider(atk, { ui.setInst(t, 10, it) }, Modifier.weight(1f).height(10.dp), Pal.green)
                HSlider(dec, { ui.setInst(t, 11, it) }, Modifier.weight(1f).height(10.dp), Pal.green)
                HSlider(sus, { ui.setInst(t, 12, it) }, Modifier.weight(1f).height(10.dp), Pal.green)
                HSlider(rel, { ui.setInst(t, 13, it) }, Modifier.weight(1f).height(10.dp), Pal.green)
            }
        }
    }
}
@Composable
private fun DrumPads(t: TrackUi) {
    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
        for (row in 3 downTo 0) {
            Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                for (col in 0..3) {
                    val pad = row * 4 + col
                    val note = 36 + pad
                    Box(Modifier.weight(1f).height(26.dp).clip(RoundedCornerShape(2.dp)).background(Pal.panel2)
                        .border(1.dp, t.colorC.copy(alpha = 0.6f), RoundedCornerShape(2.dp))
                        .pointerInput(t.id, pad) {
                            detectTapGestures(onPress = {
                                Native.c(Native.OP_NOTE_ON, t.id, note, 115)
                                tryAwaitRelease()
                                Native.c(Native.OP_NOTE_OFF, t.id, note)
                            })
                        }, contentAlignment = Alignment.Center) {
                        Text(Names.pads[pad], color = Pal.text, fontSize = 9.sp)
                    }
                }
            }
        }
    }
}

@Composable
private fun ScaleKeyboardAndChords(t: TrackUi) {
    var oct by remember { mutableIntStateOf(3) }
    var chordMode by remember { mutableStateOf(true) }
    var useSeventh by remember { mutableStateOf(false) }

    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Btn("Oct−", false, Modifier.width(36.dp).height(20.dp)) { oct = max(1, oct - 1) }
            Text("C$oct", color = Pal.text, fontSize = 10.sp)
            Btn("Oct+", false, Modifier.width(36.dp).height(20.dp)) { oct = min(6, oct + 1) }
            Btn("Chords", chordMode, Modifier.width(50.dp).height(20.dp), Pal.orange) { chordMode = !chordMode }
            if (chordMode) {
                Btn(if (useSeventh) "7th" else "Triad", useSeventh, Modifier.width(42.dp).height(20.dp), Pal.blue) { useSeventh = !useSeventh }
            }
            Text("${ScaleState.noteNames[ScaleState.root]} ${ScaleState.scales[ScaleState.scaleIdx].first}", color = Pal.dim, fontSize = 9.sp, modifier = Modifier.weight(1f))
        }

        if (chordMode) {
            val baseRoot = (oct + 1) * 12 + ScaleState.root
            val roman = listOf("I", "II", "III", "IV", "V", "VI", "VII")
            Row(Modifier.fillMaxWidth().height(28.dp), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                for (deg in 0..6) {
                    val p0 = ScaleState.stepInScale(baseRoot, deg)
                    val p1 = ScaleState.stepInScale(baseRoot, deg + 2)
                    val p2 = ScaleState.stepInScale(baseRoot, deg + 4)
                    val p3 = ScaleState.stepInScale(baseRoot, deg + 6)
                    val chord = if (useSeventh) listOf(p0, p1, p2, p3) else listOf(p0, p1, p2)
                    Box(
                        Modifier.weight(1f).fillMaxHeight().clip(RoundedCornerShape(3.dp))
                            .background(if (deg == 0 || deg == 3 || deg == 4) Pal.panel2 else Pal.panel)
                            .border(1.dp, Pal.orange.copy(alpha = 0.7f), RoundedCornerShape(3.dp))
                            .pointerInput(t.id, oct, ScaleState.root, ScaleState.scaleIdx, useSeventh, deg) {
                                detectTapGestures(onPress = {
                                    chord.forEach { Native.c(Native.OP_NOTE_ON, t.id, it, 100) }
                                    tryAwaitRelease()
                                    chord.forEach { Native.c(Native.OP_NOTE_OFF, t.id, it) }
                                })
                            },
                        contentAlignment = Alignment.Center
                    ) {
                        Text("${roman[deg]}${if (useSeventh) "7" else ""}", color = Pal.text, fontSize = 10.sp)
                    }
                }
            }
        }

        val keys = (0 until 14).map { i ->
            val raw = (oct + 1) * 12 + i
            if (ScaleState.enabled) ScaleState.stepInScale((oct + 1) * 12 + ScaleState.root, i) else raw
        }
        val activeNotes = remember { mutableStateMapOf<Int, Int>() }
        Row(
            Modifier.fillMaxWidth().height(42.dp)
                .pointerInput(t.id, oct, ScaleState.root, ScaleState.scaleIdx, ScaleState.enabled) {
                    awaitPointerEventScope {
                        while (true) {
                            val ev = awaitPointerEvent()
                            val kw = size.width / keys.size
                            val nowDown = HashMap<Int, Int>()
                            for (ch in ev.changes) {
                                if (ch.pressed) {
                                    val idx = (ch.position.x / kw).toInt().coerceIn(0, keys.lastIndex)
                                    nowDown[ch.id.value.toInt()] = keys[idx]
                                }
                                ch.consume()
                            }
                            for ((pid, note) in activeNotes.toMap()) {
                                if (nowDown[pid] != note) {
                                    Native.c(Native.OP_NOTE_OFF, t.id, note)
                                    activeNotes.remove(pid)
                                }
                            }
                            for ((pid, note) in nowDown) {
                                if (activeNotes[pid] != note) {
                                    Native.c(Native.OP_NOTE_ON, t.id, note, 110)
                                    activeNotes[pid] = note
                                }
                            }
                        }
                    }
                },
            horizontalArrangement = Arrangement.spacedBy(2.dp)
        ) {
            keys.forEachIndexed { idx, p ->
                val isRoot = ((p - ScaleState.root) % 12 + 12) % 12 == 0
                val isDown = activeNotes.containsValue(p)
                val bg = when {
                    isDown -> Pal.orange
                    isRoot -> Pal.panel2
                    else -> Color(0xFFD8D8DC)
                }
                val fg = if (isDown || isRoot) Pal.text else Color.Black
                Box(
                    Modifier.weight(1f).fillMaxHeight().clip(RoundedCornerShape(2.dp)).background(bg)
                        .border(1.dp, if (isRoot) Pal.orange else Pal.line, RoundedCornerShape(2.dp)),
                    contentAlignment = Alignment.BottomCenter
                ) {
                    Text("${ScaleState.noteNames[p % 12]}${p / 12 - 1}", color = fg, fontSize = 8.sp, modifier = Modifier.padding(bottom = 2.dp))
                }
            }
        }
    }
}
@Composable
private fun NotesPage(ui: UiState, t: TrackUi) {
    val s = ui.selScene
    if (s < 0 || s >= ui.sceneCount) { Text("Select a slot in SESSION", color = Pal.dim, fontSize = 11.sp); return }
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("Slot ${s + 1}: ${t.clips[s].name.ifEmpty { "empty" }}", color = Pal.text, fontSize = 11.sp, modifier = Modifier.weight(1f))
            Btn("Rec MIDI", t.midiRec && t.playing == s, Modifier.width(66.dp).height(24.dp), Pal.red) {
                if (t.midiRec && t.playing == s) Native.c(Native.OP_MIDI_REC, t.id, 0)
                else ui.press(t, s)
            }
            Btn("Play", t.playing == s, Modifier.width(44.dp).height(24.dp), Pal.green) { Native.c(Native.OP_LAUNCH, t.id, s, 0) }
            Btn("Stop", false, Modifier.width(44.dp).height(24.dp)) { ui.stopTrack(t) }
        }
        PianoRoll(ui, t, s, false, Modifier.fillMaxWidth())
        if (t.instType == 4) DrumPads(t) else ScaleKeyboardAndChords(t)
    }
}

@Composable
private fun FxPage(ui: UiState, t: TrackUi) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(5.dp)) {
        for (slot in 0..3) {
            val type = t.fxType(slot)
            val on = t.fxOn(slot)
            Column(Modifier.fillMaxWidth().background(Pal.panel, RoundedCornerShape(3.dp)).padding(5.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("FX ${slot + 1}", color = Pal.orange, fontSize = 10.sp)
                    Chooser(listOf("Empty") + Names.fx, if (type < 0) 0 else type + 1, { ui.setFxType(t, slot, it - 1) }, Modifier.weight(1f))
                    if (type >= 0) Btn(if (on) "ON" else "BYP", on, Modifier.width(38.dp).height(22.dp), Pal.green) { ui.setFxBypass(t, slot, on) }
                }
                if (type >= 0) {
                    val ps = Names.fxParams[type]
                    ps.forEachIndexed { idx, nm ->
                        val v = t.fxParam(slot, idx)
                        val txt = if (type == 0 && idx == 0 || type == 15 && idx == 0) cutHz(v) else "${(v * 100).roundToInt()}%"
                        ParamRow(nm, v, txt, { ui.setFx(t, slot, idx, it) }, if (on) Pal.orange else Pal.dim)
                    }
                }
            }
        }
    }
}

@Composable
private fun ModPage(ui: UiState, t: TrackUi) {
    ui.tick
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(5.dp)) {
        for (s in 0..3) {
            val m = t.modCfg(s)
            val ty = m[0].toInt()
            Column(Modifier.fillMaxWidth().background(Pal.panel, RoundedCornerShape(3.dp)).padding(5.dp), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("MOD ${s + 1}", color = Pal.yellow, fontSize = 10.sp)
                    Chooser(Names.modTypes, ty, { ui.setMod(t, s, 0, it.toFloat()) }, Modifier.weight(1f))
                    if (s == 0) Text(String.format("%+.2f", t.modOut), color = Pal.green, fontSize = 10.sp)
                }
                if (ty == 1) {
                    Chooser(Names.modShapes, m.toInt(), { ui.setMod(t, s, 2, it.toFloat()) })
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Btn(if (m > 0.5f) "Sync" else "Hz", m > 0.5f, Modifier.width(46.dp).height(22.dp)) { ui.setMod(t, s, 3, if (m > 0.5f) 0f else 1f) }
                        HSlider(m, { ui.setMod(t, s, 1, it) }, Modifier.weight(1f).height(14.dp), Pal.yellow)
                    }
                } else if (ty == 2) {
                    ParamRow("Rate", m, "", { ui.setMod(t, s, 1, it) }, Pal.yellow)
                    Row(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                        for (k in 0..7) {
                            val st = (m[5 + k] + 1f) / 2f
                            VSlider(st, { ui.setMod(t, s, 10 + k, it * 2f - 1f) }, Modifier.weight(1f).height(46.dp), Pal.yellow)
                        }
                    }
                } else if (ty == 4) {
                    ParamRow("Macro", m, "${(m * 100).roundToInt()}%", { ui.setMod(t, s, 4, it) }, Pal.yellow)
                }
            }
        }
        Text("MODULATION MATRIX", color = Pal.orange, fontSize = 10.sp)
        for (r in 0..7) {
            val ro = t.routeCfg(r)
            val src = ro[0].toInt(); val tgt = ro[1].toInt(); val sl = ro[2].toInt(); val pr = ro[3].toInt(); val amt = ro[4]
            Column(Modifier.fillMaxWidth().background(Pal.panel2, RoundedCornerShape(3.dp)).padding(4.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                    Chooser(listOf("M1", "M2", "M3", "M4"), src, { ui.setRoute(t, r, it, tgt, sl, pr, amt) }, Modifier.width(48.dp))
                    Chooser(Names.modTargets, tgt, { ui.setRoute(t, r, src, it, sl, pr, amt) }, Modifier.weight(1f))
                    if (tgt != 0) Btn("×", false, Modifier.width(24.dp).height(22.dp), Pal.red) { ui.clearRoute(t, r) }
                }
                if (tgt == 6) Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                    Chooser(listOf("FX1", "FX2", "FX3", "FX4"), sl, { ui.setRoute(t, r, src, tgt, it, pr, amt) }, Modifier.width(56.dp))
                    Chooser((1..8).map { "P$it" }, pr, { ui.setRoute(t, r, src, tgt, sl, it, amt) }, Modifier.weight(1f))
                }
                if (tgt == 7) Chooser((1..16).map { "Inst P$it" }, pr, { ui.setRoute(t, r, src, tgt, sl, it, amt) })
                if (tgt != 0) ParamRow("Amt", (amt + 1f) / 2f, String.format("%+.0f%%", amt * 100f), { ui.setRoute(t, r, src, tgt, sl, pr, it * 2f - 1f) }, Pal.yellow, 0.5f)
            }
        }
    }
}
''',
    'app/src/main/java/com/minidaw/app/Widgets.kt': '''package com.minidaw.app

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.max
import kotlin.math.min

fun Modifier.noRippleClick(onClick: () -> Unit): Modifier = composed {
    clickable(indication = null, interactionSource = remember { MutableInteractionSource() }, onClick = onClick)
}

@Composable
fun Btn(text: String, on: Boolean = false, modifier: Modifier = Modifier, accent: Color = Pal.orange, hint: String? = null, onClick: () -> Unit) {
    Box(modifier.clip(RoundedCornerShape(3.dp))
        .background(if (on) accent else Pal.panel2)
        .border(1.dp, if (on) accent else Pal.line, RoundedCornerShape(3.dp))
        .noRippleClick {
            if (Help.on && hint != null) Help.show(hint) else onClick()
        }
        .padding(horizontal = 4.dp, vertical = 2.dp),
        contentAlignment = Alignment.Center) {
        Text(text, color = if (on) Color.Black else Pal.text, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

@Composable
fun HSlider(value: Float, onChange: (Float) -> Unit, modifier: Modifier = Modifier, accent: Color = Pal.orange, defaultVal: Float = 0.5f, label: String? = null, fmt: ((Float) -> String)? = null) {
    var cur by remember { mutableFloatStateOf(value) }
    SideEffect { cur = value }
    var lastTap by remember { mutableLongStateOf(0L) }
    Canvas(modifier.pointerInput(Unit) {
        awaitPointerEventScope {
            var dragging = false
            while (true) {
                val ev = awaitPointerEvent()
                val ch = ev.changes.firstOrNull() ?: continue
                if (ch.pressed && !dragging) {
                    val now = android.os.SystemClock.elapsedRealtime()
                    if (now - lastTap < 270) { cur = defaultVal; onChange(defaultVal); lastTap = 0; ch.consume(); continue }
                    lastTap = now; dragging = true
                }
                if (dragging && ch.pressed) {
                    val v = (ch.position.x / max(1f, size.width.toFloat())).coerceIn(0f, 1f)
                    cur = v; onChange(v)
                    if (label != null) Help.knob("$label: ${fmt?.invoke(v) ?: "${(v * 100).toInt()}%"}")
                }
                if (!ch.pressed) dragging = false
                ch.consume()
            }
        }
    }) {
        val h = size.height; val w = size.width
        drawRect(Pal.field, Offset.Zero, Size(w, h))
        drawRect(accent, Offset.Zero, Size(w * cur.coerceIn(0f, 1f), h))
        drawRect(Pal.line, Offset.Zero, Size(w, h), style = androidx.compose.ui.graphics.drawscope.Stroke(1f))
    }
}

@Composable
fun VSlider(value: Float, onChange: (Float) -> Unit, modifier: Modifier = Modifier, accent: Color = Pal.orange, defaultVal: Float = 0.85f, label: String? = null, fmt: ((Float) -> String)? = null) {
    var cur by remember { mutableFloatStateOf(value) }
    SideEffect { cur = value }
    var lastTap by remember { mutableLongStateOf(0L) }
    Canvas(modifier.pointerInput(Unit) {
        awaitPointerEventScope {
            var dragging = false
            while (true) {
                val ev = awaitPointerEvent()
                val ch = ev.changes.firstOrNull() ?: continue
                if (ch.pressed && !dragging) {
                    val now = android.os.SystemClock.elapsedRealtime()
                    if (now - lastTap < 270) { cur = defaultVal; onChange(defaultVal); lastTap = 0; ch.consume(); continue }
                    lastTap = now; dragging = true
                }
                if (dragging && ch.pressed) {
                    val v = (1f - ch.position.y / max(1f, size.height.toFloat())).coerceIn(0f, 1f)
                    cur = v; onChange(v)
                    if (label != null) Help.knob("$label: ${fmt?.invoke(v) ?: "${(v * 100).toInt()}%"}")
                }
                if (!ch.pressed) dragging = false
                ch.consume()
            }
        }
    }) {
        val h = size.height; val w = size.width
        drawRect(Pal.field, Offset.Zero, Size(w, h))
        val fh = h * cur.coerceIn(0f, 1f)
        drawRect(accent, Offset(0f, h - fh), Size(w, fh))
        val unityY = h * (1f - 0.85f)
        drawLine(Pal.dim, Offset(0f, unityY), Offset(w, unityY), 1f)
        drawRect(Pal.line, Offset.Zero, Size(w, h), style = androidx.compose.ui.graphics.drawscope.Stroke(1f))
    }
}

@Composable
fun Meter(l: Float, r: Float, modifier: Modifier = Modifier) {
    Canvas(modifier) {
        val w = size.width; val h = size.height; val bw = (w - 1f) / 2f
        fun bar(v: Float, x: Float) {
            drawRect(Pal.field, Offset(x, 0f), Size(bw, h))
            val lvl = min(1f, v).coerceAtLeast(0f)
            val bh = h * lvl
            val col = when { lvl > 0.96f -> Pal.red; lvl > 0.78f -> Pal.yellow; else -> Pal.green }
            drawRect(col, Offset(x, h - bh), Size(bw, bh))
        }
        bar(l, 0f); bar(r, bw + 1f)
    }
}

@Composable
fun Chooser(items: List<String>, index: Int, onPick: (Int) -> Unit, modifier: Modifier = Modifier, bg: Color = Pal.panel2, hint: String? = null) {
    var open by remember { mutableStateOf(false) }
    Box(modifier.clip(RoundedCornerShape(3.dp)).background(bg).border(1.dp, Pal.line, RoundedCornerShape(3.dp))
        .noRippleClick { if (Help.on && hint != null) Help.show(hint) else open = true }
        .padding(horizontal = 6.dp, vertical = 4.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(items.getOrElse(index) { "—" }, color = Pal.text, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            Text(" ▾", color = Pal.dim, fontSize = 10.sp)
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }, modifier = Modifier.background(Pal.panel2)) {
            items.forEachIndexed { idx, label ->
                DropdownMenuItem(text = { Text(label, color = if (idx == index) Pal.orange else Pal.text, fontSize = 12.sp) },
                    onClick = { open = false; onPick(idx) })
            }
        }
    }
}

@Composable
fun ParamRow(name: String, value: Float, text: String, onChange: (Float) -> Unit, accent: Color = Pal.orange, defaultVal: Float = 0.5f, bipolar: Boolean = false) {
    Row(Modifier.fillMaxWidth().height(26.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(name, color = Pal.dim, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.width(68.dp))
        Box(Modifier.weight(1f).height(14.dp)) {
            HSlider(value, onChange, Modifier.fillMaxSize(), accent, defaultVal, name) { text }
            if (bipolar) Canvas(Modifier.fillMaxSize()) {
                drawLine(Color.White.copy(alpha = 0.6f), Offset(size.width / 2f, 0f), Offset(size.width / 2f, size.height), 1f)
            }
        }
        Text(text, color = Pal.text, fontSize = 10.sp, maxLines = 1, modifier = Modifier.width(50.dp))
    }
}
''',
    'app/src/main/res/values/styles.xml': '''<resources>
    <style name="Theme.MiniDAW" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowBackground">#3E3E42</item>
        <item name="android:statusBarColor">#3E3E42</item>
        <item name="android:navigationBarColor">#3E3E42</item>
    </style>
</resources>
''',

    'desktop/CMakeLists.txt': '''cmake_minimum_required(VERSION 3.18)
project(treedaw_cli LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(CORE ${CMAKE_CURRENT_SOURCE_DIR}/../app/src/main/cpp)

add_library(treedaw STATIC
    ${CORE}/Engine.cpp
    ${CORE}/EngineAudio.cpp
    ${CORE}/EngineRender.cpp
    ${CORE}/treedaw_api.cpp)
target_include_directories(treedaw PUBLIC ${CORE})
target_compile_options(treedaw PRIVATE -O2 -Wall -Wextra -Wno-unused-parameter)

find_package(Threads REQUIRED)
target_link_libraries(treedaw PUBLIC Threads::Threads)
if(UNIX AND NOT APPLE)
    target_link_libraries(treedaw PUBLIC m)
endif()

add_executable(treedaw_cli cli.cpp)
target_link_libraries(treedaw_cli PRIVATE treedaw)
''',

    'desktop/cli.cpp': '''#include "treedaw_api.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <unistd.h>
#include <vector>

static int renderDemo(const char* outPath, double beats) {
    td_engine* e = td_create(1);
    int fd = ::open(outPath, O_CREAT | O_TRUNC | O_WRONLY, 0644);
    if (fd < 0) { std::perror(outPath); td_destroy(e); return 1; }
    int frames = td_export_fd(e, fd, 0, -1, 0, beats, 1.5, 0, 0, 24, 0, 0);
    ::close(fd);
    td_destroy(e);
    std::printf("rendered %d frames (%.2fs @ 48kHz) -> %s\\n", frames, frames / 48000.0, outPath);
    return frames > 0 ? 0 : 1;
}

static int runSelfTest() {
    td_engine* e = td_create(1);
    float snap[16 + 128 * 8] = {};
    td_cmd(e, 1, 0, 0, 0, 0.f, 0.f);
    std::vector<float> buf(512 * 2);
    for (int i = 0; i < 40; i++) td_process(e, buf.data(), 512, nullptr, 0);
    td_snapshot(e, snap);
    float peak = 0.f;
    for (float x : buf) if (x > peak) peak = x;
    int pc = td_param_count(0);
    char fmt[32] = {}; td_param_format(0, 0, 0.85f, fmt, sizeof(fmt));
    float meta[16] = {}, notes[64 * 6] = {}; char err[128] = {};
    int ok = td_eval_strudel("note(\\"f1 ab1 c2 eb2\\").s(\\"sawtooth\\")", meta, notes, 64, err, sizeof(err));
    td_destroy(e);
    std::printf("beat=%.3f peak=%.3f params=%d 0.85=%s strudel=%d(%d notes)\\n",
                snap[0], peak, pc, fmt, ok, (int)meta[12]);
    return (snap[0] > 0.f && peak > 0.001f && pc > 10 && ok == 1) ? 0 : 1;
}

int main(int argc, char** argv) {
    if (argc >= 2 && std::strcmp(argv[1], "--test") == 0) return runSelfTest();
    if (argc >= 2 && std::strcmp(argv[1], "--render") == 0) {
        const char* out = argc >= 3 ? argv[2] : "treedaw_demo.wav";
        double beats = argc >= 4 ? std::atof(argv[3]) : 16.0;
        return renderDemo(out, beats);
    }
    std::printf("usage: treedaw_cli --test | --render [out.wav] [beats]\\n");
    return 0;
}
''',
}


def main():
    base = Path(__file__).resolve().parent
    created = 0
    for rel_path, content in FILES.items():
        target = base / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')
        created += 1
    print(f"Готово! Создано/обновлено {created} файлов проекта TreeDAW в {base}")


if __name__ == '__main__':
    main()
