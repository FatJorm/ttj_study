"""Cross-platform setup for the TTJ Study project."""

from __future__ import annotations

import os
import subprocess
import sys
import venv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENV_DIR = PROJECT_ROOT / ".venv"


def run(command: list[str], *, cwd: Path | None = None) -> None:
    subprocess.run(command, cwd=cwd or PROJECT_ROOT, check=True)


def venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def activate_command() -> str:
    if os.name == "nt":
        return r".\.venv\Scripts\Activate.ps1"
    return "source .venv/bin/activate"


def main() -> int:
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")

    print(f"Setting up TTJ Study in {PROJECT_ROOT}")

    if not VENV_DIR.exists():
        print("Creating .venv...")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)
    else:
        print("Using existing .venv...")

    python = venv_python()
    if not python.exists():
        raise SystemExit(f"The virtual environment Python executable was not found: {python}")

    print("Updating pip...")
    run([str(python), "-m", "pip", "install", "--upgrade", "pip"])

    requirements = PROJECT_ROOT / "requirements.txt"
    if not requirements.exists():
        raise SystemExit("Missing requirements.txt.")

    print("Installing dependencies...")
    run([str(python), "-m", "pip", "install", "-r", str(requirements)])

    print("Checking Python source...")
    run([str(python), "-m", "py_compile", "main.py", "ttj_quiz.py"])

    pwa_dir = PROJECT_ROOT / "ttj_study-pwa"
    if not (pwa_dir / "modules.json").is_file():
        raise SystemExit("Missing ttj_study-pwa/modules.json.")
    if not (pwa_dir / "modules").is_dir():
        raise SystemExit("Missing ttj_study-pwa/modules.")

    print("\nSetup complete.")
    print("Activate the environment:")
    print(f"  {activate_command()}")
    print("Run the desktop app:")
    print("  python main.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
