# WCT 2004 on Android

## Install
1. Copy the APK to the phone and open it. Allow "install unknown apps" when asked.
2. Open **WCT 2004 Recomp** and pick your own ROM dump: Yu-Gi-Oh! World
   Championship Tournament 2004 (USA), 16 MB `.gba`,
   SHA-1 `3a7fceffa1405640fe4606e006d272d1af542f2b`. Unzip it first.
   Other regions and pre-patched ROMs are refused.
3. The BIOS is optional; the engine has its own.
4. On-screen buttons appear in game. A three-finger tap opens the menu.

Needs Android 9 or later on a 64-bit ARM phone.

## Card patches
Put `.ips` files in `payload/mods/card-patches/`, raise `payloadVersion` in
`app/build.gradle`, and rebuild. They are applied in memory at launch, in name
order; your ROM file is not changed. Two patches may not touch the same bytes.

## Build
Clone `mstan/gbarecomp` (with submodules) and `mstan/recomp-ui` beside this
repository, install NDK 27.1.12297006 and SDK 35, then in this folder:

    ANDROID_HOME=<sdk> gradle assembleRelease -PgbaAbis=arm64-v8a

Without a release keystore the APK is signed with the build machine's debug key.
Export your save from the app's start screen before installing an APK from
another machine: Android makes you uninstall first, which deletes saves.

## How it runs
The game code is interpreted by gbarecomp's runtime. The repository's
`generated/` code is not used: it is from an older engine and covers about 520
functions, and the desktop port turns it off too (`GBARECOMP_FORCE_INTERP=1`).

gbarecomp is licensed for noncommercial use (PolyForm Noncommercial 1.0.0).
