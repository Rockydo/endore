#!/usr/bin/env python3
"""Recreate the isolated Linux toolchain without changing the game or system."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    if not sys.platform.startswith('linux'):
        raise SystemExit('This bootstrap is for Linux; use the existing Windows toolchain there.')
    required = ('uv', 'make', 'magick', 'xdotool', 'tesseract', 'qdbus6')
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        raise SystemExit('Missing host tools: ' + ', '.join(missing))
    if not os.environ.get('DISPLAY'):
        raise SystemExit('A logged-in X11/Xwayland desktop is required for game testing.')
    python = ROOT / '.venv/bin/python'
    if not python.exists():
        subprocess.run(['uv', 'venv', '--python', '3.12.14', str(ROOT / '.venv')], check=True)
    subprocess.run(['uv', 'pip', 'install', '--python', str(python), '-r',
                    str(ROOT / 'requirements.txt')], check=True)
    # PyAutoGUI pulls the obsolete python3-xlib distribution into the same
    # namespace. Install the maintained implementation last, keeping both
    # distributions' dependency metadata and a predictable runtime module.
    subprocess.run(['uv', 'pip', 'install', '--python', str(python), '--reinstall',
                    'python-xlib==0.33'], check=True)
    for tool in ('find_game.py', 'link_mod.py'):
        subprocess.run([str(python), str(ROOT / 'tools' / tool)], cwd=ROOT, check=True)
    print('Linux toolchain ready. Run make validate, then make smoke.')


if __name__ == '__main__':
    main()
