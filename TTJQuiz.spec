# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

project_dir = Path(SPECPATH)
module_dir = project_dir / "ttj_study-pwa" / "modules"
question_files = [
    (str(question_file), "modules")
    for question_file in module_dir.glob("*.txt")
]
image_dir = project_dir / "ttj_study-pwa" / "images"
image_files = [
    (str(image_file), "images")
    for image_file in image_dir.glob("*.png")
]

a = Analysis(
    [str(project_dir / "ttj_quiz.py")],
    pathex=[str(project_dir)],
    binaries=[],
    datas=[
        (str(project_dir / "ttj_study-pwa" / "modules.json"), "."),
        *question_files,
        *image_files,
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ttj_study',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
