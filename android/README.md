# TinyTunes Android APK

Owner direction (2026-12-13): it should be an Android APK —
install on the phone, offline, one flow: pick audio/video, Run,
choose **full file** or **constructed audio made by TinyTunes**.

## What it is

- Native shell (Java, no Gradle, no dependencies): WebView over an
  embedded localhost server (`Server.java`, the Android twin of
  `app/src/server.ts`, same pipeline and JSON contract).
- The Rust core is cross-compiled for `arm64-v8a` and
  `armeabi-v7a` and packaged as `libtinytunes_core.so` so Android
  extracts it executable into the native library directory. Every
  ministry runs on the phone; owned decoders (WAV/FLAC/MP3/MP4-AAC)
  mean no FFmpeg and no network. The file never leaves the phone.
- Downloads (analysis JSON, `.ttp`, eye page, NPC rebuilt WAV,
  proof report) save to `Downloads/TinyTunes/`.
- Package `com.tinytunes.app`, minSdk 26 (Android 8), targetSdk 34.
  Debug-signed: installable directly (allow "install unknown
  apps" for your file manager/browser). Not a Play Store build.

## Build

Needs JDK 17+, Android SDK platform 34 + build-tools 34.0.0 +
NDK r26, and cargo/rustup:

```bash
export JAVA_HOME=/path/to/jdk17
export ANDROID_SDK_ROOT=/path/to/android-sdk
bash android/build-apk.sh
# -> android/build/tinytunes.apk
```

`build-apk.sh` does: rustup targets -> cargo release builds ->
javac -> d8 -> aapt2 -> zipalign -> apksigner (debug key) ->
verify. Honest bounds: unowned formats fail with the decoder
reason named, same as desktop; long files take minutes on a
phone CPU (progress by ministry is visible); emulator/device
runtime is verified only where stated in the release record.
