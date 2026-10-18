# APK 구조와 Java/native 연결

Adapted excerpts from [NUSGreyhats/ctf-agent-workstation: skills/tools/apk-analysis/SKILL.md](https://github.com/NUSGreyhats/ctf-agent-workstation/blob/129a7902b0241c20469f21ea544b6973d995556b/skills/tools/apk-analysis/SKILL.md).
License: GPL-3.0; see ../LICENSE and ../NOTICE.txt. Read the local SKILL.md first.
Snippets require declared inputs and a suitable runtime; they were not all executed here.

## Triage with apktool (decide if native code matters)

apktool decodes resources/smali/manifest without full decompilation — fastest way to find out where the logic lives:

```bash
apktool d -o output/apk-work/apktool-output "$APK"
cat output/apk-work/apktool-output/AndroidManifest.xml

# This is the critical decision: does the APK ship native code?
find output/apk-work/apktool-output/lib -name "*.so" 2>/dev/null
```

**If `lib/` contains a `.so` that isn't a known framework** (libflutter, libreact-native, libunity, libfb, libgnustl, libcrypto, libssl, libsqlcipher) → native code is a candidate; confirm its call path and loaded library before choosing it.

Wrapper-app red flags (real logic is not in DEX):

| If you see... | Real logic is in... |
|---|---|
| `assets/index.android.bundle` | React Native — bundle the JS, not Java |
| `assets/www/` with `cordova.js` | Cordova — HTML/JS in `assets/www` |
| `assets/flutter_assets/` + `libapp.so` | Flutter — `libapp.so` (use `reFlutter` or Flutter snapshot dumper) |
| `lib/.../libcocos2dlua.so`, `libcocos2djs.so` | Cocos2d — Lua/JS asset bundle |
| Class names like `com.qihoo.util`, `com.bangcle`, `com.ijiami` | Packer — DEX is a stub loader |

## Java/Kotlin source review with jadx

```bash
jadx --deobf -d output/apk-work/jadx-output "$APK"
# For large APKs: --threads-count 4 --show-bad-code
```

`--show-bad-code` is the trip-up: methods that fail clean decompilation get omitted by default — obfuscators exploit this. Always include it on stubborn APKs.

The native-method declarations are the most useful jadx find for native-heavy APKs:

```bash
grep -rn --include="*.java" "native " output/apk-work/jadx-output/sources/
```

A native declaration may use a `Java_*` export or explicit RegisterNatives registration. Confirm the actual mapping.

## Native libraries (.so)

Select the ABI and the named library from the supplied runtime or source. Different ABI copies need not be identical:

```bash
LIB="<selected-native-library-path>"
file "$LIB"

# JNI exports — these map back to Java native methods
readelf -Ws "$LIB" | grep ' Java_' | head -40

# Quick-win strings inside the lib
strings "$LIB" | grep -iE '(flag\{|http|key|secret|password|encrypt|decrypt|verify|sign|license|cert)'
```

The JNI naming convention (the trip-up):

```
Java_com_example_app_Crypto_check
↕
package com.example.app; class Crypto { native boolean check(String s); }
```

Underscores in package/class/method names are encoded as `_1` (e.g., `my_method` → `Java_..._my_1method`).
