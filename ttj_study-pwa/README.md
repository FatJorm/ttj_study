# TTJ – Android-webbapp

This is an installable, offline-capable web app (PWA) with a searchable picker for
all 35 TTJ modules and 701 study questions, including dedicated **ATC** and **Situationer**
module. It contains no scorekeeping or
multiple-choice answers. Questions follow their original order from beginning to end,
and each module keeps its own saved position.

## Publish it

The app must be served from an HTTPS website to install on Android. Do not open
`index.html` directly from a file manager. Upload the contents of this folder,
including `modules.json`, the complete `modules/` directory,
`manifest.webmanifest`, `sw.js`, and `icons/`, to any static web host that provides HTTPS.

## Install on a Pixel 10a

1. Open the published HTTPS address in Chrome on the phone and wait for the first
   page load to finish.
2. Open Chrome's menu and choose **Install app** or **Add to Home screen**.
3. Confirm the install. Launch **TTJ** from the home screen.

After the first successful load, the app and question bank are cached for offline
use. Your current question is saved on the phone in the browser's local storage.

## Update

When publishing updated files, increase `CACHE_NAME` in `sw.js` so installed
copies replace their offline cache on the next visit.

## Study-material notice

The module question banks are study transcriptions of local TTJ copies. Their
source modules have different effective dates. The app is for study purposes
only; verify rules against the current TTJ edition and the railway undertaking's
safety rules.
