from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    project_root = Path(__file__).resolve().parent
    entrypoint = project_root / "run_client.py"
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--clean",
        "--name",
        "QUB-Epiphan-Shortcuts",
        "--hidden-import",
        "pynput.keyboard._win32",
        "--collect-all",
        "busylight_core",
        str(entrypoint),
    ]
    print("Running:", " ".join(command))
    subprocess.run(command, cwd=project_root, check=True)
    print("Built:", project_root / "dist" / "QUB-Epiphan-Shortcuts.exe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
