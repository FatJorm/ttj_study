# TTJ Android app

Native Android WebView app for the offline TTJ self-test. It bundles the study
UI, catalog, and question banks for all 35 modules, including **ATC** and **Situationer**; no website or network
connection is needed at runtime. Question progress is saved separately per module.

## Build

Install JDK 17 and Android SDK platform 35/build-tools 35.0.0, then run:

```powershell
.\gradlew.bat assembleDebug
```

The installable debug APK is written to
`app\build\outputs\apk\debug\app-debug.apk`.

The APK is unsigned for Play Store release, but Android debug-signs it for direct
testing and installation. Allow installation from the file manager/browser when
prompted, then open the APK on the Pixel phone.

## Study-material notice

Questions and answers come from study transcriptions of local TTJ copies with
different effective dates. Verify rules against the current TTJ edition and
your railway undertaking's safety rules.
