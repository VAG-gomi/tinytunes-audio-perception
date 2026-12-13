#!/usr/bin/env bash
# Build the TinyTunes Android APK without Gradle: cargo (Rust core
# for arm64 + armv7) -> javac -> d8 -> aapt2 -> zipalign ->
# apksigner (debug key). Offline app; no cloud, no accounts.
#
# Required environment:
#   JAVA_HOME       JDK 17+
#   ANDROID_SDK_ROOT  SDK with platforms/android-34,
#                     build-tools/34.0.0, ndk/26.3.11579264
#                     (or NDK_HOME pointing at an NDK r26+)
#   cargo/rustup on PATH (or ~/.cargo/bin)
set -euo pipefail

cd "$(dirname "$0")"
ROOT="$(cd .. && pwd)"
SDK="${ANDROID_SDK_ROOT:-$HOME/toolchains/android-sdk}"
NDK="${NDK_HOME:-$SDK/ndk/26.3.11579264}"
BT="$SDK/build-tools/34.0.0"
PLATFORM="$SDK/platforms/android-34/android.jar"
export PATH="$HOME/.cargo/bin:${JAVA_HOME:-}/bin:$PATH"
OUT="$PWD/build"
mkdir -p "$OUT"

# --- 1. Rust core for Android (executable packaged as .so so
#        Android extracts it into the native library dir) ---
rustup target add aarch64-linux-android armv7-linux-androideabi
LLVM="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$LLVM/aarch64-linux-android26-clang"
export CARGO_TARGET_ARMV7_LINUX_ANDROIDEABI_LINKER="$LLVM/armv7a-linux-androideabi26-clang"
cargo build --release --manifest-path "$ROOT/rust/tinytunes-core/Cargo.toml" \
  --target aarch64-linux-android
cargo build --release --manifest-path "$ROOT/rust/tinytunes-core/Cargo.toml" \
  --target armv7-linux-androideabi

# --- 2. Java shell ---
rm -rf "$OUT/classes" "$OUT/dex" "$OUT/stage"
mkdir -p "$OUT/classes" "$OUT/dex" \
  "$OUT/stage/lib/arm64-v8a" "$OUT/stage/lib/armeabi-v7a"
javac --release 8 -cp "$PLATFORM" -d "$OUT/classes" \
  app/src/main/java/com/tinytunes/app/*.java
"$BT/d8" --lib "$PLATFORM" --min-api 26 --output "$OUT/dex" \
  $(find "$OUT/classes" -name '*.class')

# --- 3. Resources + manifest ---
"$BT/aapt2" compile --dir app/src/main/res -o "$OUT/res.zip"
"$BT/aapt2" link -o "$OUT/base.apk" -I "$PLATFORM" \
  --manifest app/src/main/AndroidManifest.xml \
  -A app/src/main/assets "$OUT/res.zip"

# --- 4. Stage dex + native core, zip, align, sign (debug) ---
cp "$OUT/dex/classes.dex" "$OUT/stage/"
cp "$ROOT/rust/tinytunes-core/target/aarch64-linux-android/release/tinytunes-core" \
  "$OUT/stage/lib/arm64-v8a/libtinytunes_core.so"
cp "$ROOT/rust/tinytunes-core/target/armv7-linux-androideabi/release/tinytunes-core" \
  "$OUT/stage/lib/armeabi-v7a/libtinytunes_core.so"
cp "$OUT/base.apk" "$OUT/unsigned.apk"
(cd "$OUT/stage" && zip -qr "$OUT/unsigned.apk" classes.dex lib)
"$BT/zipalign" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
if [ ! -f "$OUT/debug.keystore" ]; then
  keytool -genkeypair -keystore "$OUT/debug.keystore" -storepass android \
    -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 \
    -validity 10000 -dname "CN=TinyTunes Debug,O=TinyTunes,C=BD"
fi
"$BT/apksigner" sign --ks "$OUT/debug.keystore" --ks-pass pass:android \
  --key-pass pass:android --out "$OUT/tinytunes.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify --verbose "$OUT/tinytunes.apk"
"$BT/aapt2" dump badging "$OUT/tinytunes.apk" | head -5
ls -la "$OUT/tinytunes.apk"
echo "APK: $OUT/tinytunes.apk"
