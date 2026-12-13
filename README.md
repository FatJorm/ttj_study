# TTJ Study

TTJ Study is an offline study application for the Swedish railway rule modules
(TTJ). It includes 35 modules and 826 questions with answers. Train-operation
scenarios are grouped in a dedicated module named **Situationer**.

## Applications

The project contains three runnable variants:

- **Windows desktop app**: `main.py` and `ttj_quiz.py`
- **Android PWA**: `ttj-android-app/`
- **Native Android app**: `ttj-android-app-native/`

All variants use the study data in `ttj_study-pwa/modules/`.

## Windows desktop

Create the project virtual environment and install Python dependencies on
Windows, Linux, or macOS:

```text
python setup.py
```

On Windows, `py setup.py` can be used instead if `python` is not on `PATH`.
This creates `.venv` and installs the packages from `requirements.txt`.

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate it on Linux or macOS:

```sh
source .venv/bin/activate
```

## Tests and pre-push checks

Run the unit tests manually:

```text
python -m unittest discover -s tests -v
```

The repository includes a `.githooks/pre-push` hook that runs this suite before
each push. Enable it once in this clone:

```text
git config core.hooksPath .githooks
```

The hook uses `.venv` when available and otherwise finds Python on `PATH`. A
failing test stops the push.

Run directly with Python:

```powershell
py main.py
```

Use the desktop executable already built for this project:

```text
dist\ttj_study.exe
```

Python requirements are limited to the standard library. To rebuild the
executable, install PyInstaller and run:

```powershell
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean TTJQuiz.spec
```

The build creates `dist\ttj_study.exe`.

## Android PWA

The PWA is located in `ttj-android-app/`.

It must be hosted with HTTPS or tested through a local development server.
Do not open `index.html` directly through the file manager.

Start a local test server:

```powershell
py -m http.server 8765 --directory .\ttj-android-app
```

Then open `http://localhost:8765` on a browser.

To publish it, upload the complete `ttj-android-app/` directory to a static
HTTPS host. The directory must include `modules.json`, `modules/`, `icons/`,
`manifest.webmanifest`, `sw.js`, `app.js`, `index.html`, and `styles.css`.

## Native Android app

The native WebView application is in `ttj-android-app-native/`.

Build the debug APK with JDK 17 and Android SDK platform 35:

```powershell
cd ttj-android-app-native
.\gradlew.bat assembleDebug
```

The generated APK is written to:

```text
app\build\outputs\apk\debug\app-debug.apk
```

## Saved progress

Desktop progress is stored in:

```text
%LOCALAPPDATA%\TTJStudy\progress.json
```

PWA progress is stored in browser local storage. Native Android progress is
stored through the WebView browser storage.

## Project layout

```text
main.py                         Desktop entry point
ttj_quiz.py                     Desktop application
setup.py                        Cross-platform environment setup
TTJQuiz.spec                    PyInstaller build specification
ttj_study-pwa/                  Shared PWA and desktop resources
ttj-android-app/                Installable PWA
ttj-android-app-native/         Native Android WebView app
TTJ/                            Source documents and study material
trafikverket_ttj/               Downloaded source PDFs
dist/                           Built executables and distribution files
```

## Study notice

The material is provided for study purposes. Verify rules against the current
TTJ edition and the applicable railway undertaking's safety regulations.
