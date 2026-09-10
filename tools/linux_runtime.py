#!/usr/bin/env python3
"""Proton launch and PID-bound X11/Xwayland game window primitives.

Screenshots read the verified client drawable, so another desktop application
cannot be mistaken for the game. The existing gamedriver owns state and gates.
"""
from __future__ import annotations

import os
import io
import json
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import psutil
from PIL import Image
from Xlib import X, display, protocol


def read_text(image, box=None):
    """OCR only a captured game image; no desktop or clipboard access."""
    if box:
        w, h = image.size
        image = image.crop(tuple(round(v * (w if i % 2 == 0 else h)) for i, v in enumerate(box)))
        image = image.resize((image.width * 2, image.height * 2))
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    result = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', '6'],
                            input=buffer.getvalue(), capture_output=True, check=True, timeout=15)
    return result.stdout.decode('utf-8', errors='replace').casefold()


def menu_action(image):
    heading = read_text(image, (.285, .13, .725, .27))
    compact = ''.join(heading.split())
    if 'privacypolicy' in compact or ('reviewlegaldocument' in compact and 'useragreement' in compact):
        return 'legal', (.5, .806)
    text = read_text(image, (.28, .35, .73, .65))
    if 'automatically' in text and ('log in' in text or 'login' in text) and 'no' in text:
        return 'account', (.398, .56)
    return 'clear', None


def connection():
    return display.Display()


@dataclass
class GameWindow:
    _hWnd: int
    pid: int
    title: str
    left: int
    top: int
    width: int
    height: int
    isMinimized: bool = False


def find_window(pid: int):
    d = connection()
    root = d.screen().root
    prop = root.get_full_property(d.intern_atom('_NET_CLIENT_LIST'), X.AnyPropertyType)
    candidates = []
    for wid in prop.value if prop else []:
        w = d.create_resource_object('window', int(wid))
        p = w.get_full_property(d.intern_atom('_NET_WM_PID'), X.AnyPropertyType)
        if not p or int(p.value[0]) != pid:
            continue
        name = w.get_full_property(d.intern_atom('_NET_WM_NAME'), X.AnyPropertyType)
        title = name.value.decode('utf-8', errors='replace') if name else str(w.get_wm_name())
        if 'Europa Universalis V' not in title:
            continue
        g = w.get_geometry()
        xy = root.translate_coords(w, 0, 0)
        candidates.append(GameWindow(int(wid), pid, title, xy.x, xy.y, g.width, g.height))
    d.close()
    return max(candidates, key=lambda w: w.width * w.height) if candidates else None


def activate(pid: int, width: int, height: int, require_foreground=True):
    window = find_window(pid)
    if window is None:
        raise RuntimeError('PID-bound EU5 Xwayland window not found')
    d = connection()
    root = d.screen().root
    w = d.create_resource_object('window', window._hWnd)
    event = protocol.event.ClientMessage(window=w, client_type=d.intern_atom('_NET_ACTIVE_WINDOW'),
                                         data=(32, [2, X.CurrentTime, 0, 0, 0]))
    root.send_event(event, event_mask=X.SubstructureRedirectMask | X.SubstructureNotifyMask)
    w.configure(x=0, y=0, width=width, height=height, stack_mode=X.Above)
    d.sync()
    deadline = time.monotonic() + 3
    stable_since = time.monotonic()
    previous_geometry = None
    while time.monotonic() < deadline:
        active = root.get_full_property(d.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType)
        current = find_window(pid)
        geometry = (current.left, current.top, current.width, current.height) if current else None
        if geometry != previous_geometry:
            stable_since = time.monotonic()
            previous_geometry = geometry
        foreground = not require_foreground or (active and int(active.value[0]) == window._hWnd)
        if (foreground and current and current.width == width and current.height == height
                and time.monotonic() - stable_since >= .3):
            break
        time.sleep(.1)
    else:
        d.close()
        raise RuntimeError('EU5 window geometry or keyboard focus did not settle')
    d.close()
    return find_window(pid)


def capture(pid: int, region=None):
    window = find_window(pid)
    if window is None:
        raise RuntimeError('EU5 window absent during screenshot')
    d = connection()
    w = d.create_resource_object('window', window._hWnd)
    raw = w.get_image(0, 0, window.width, window.height, X.ZPixmap, 0xffffffff)
    image = Image.frombytes('RGB', (window.width, window.height), raw.data, 'raw', 'BGRX')
    d.close()
    if region:
        x, y, width, height = region
        x, y = x - window.left, y - window.top
        if x < 0 or y < 0 or x + width > window.width or y + height > window.height:
            raise RuntimeError('Requested screenshot extends outside the verified game window')
        image = image.crop((x, y, x + width, y + height))
    return image


def scan_key(scan: int, *, down=True, up=True):
    # Match the independently proven window-directed Space route. XTest and
    # Wine SendInput can report success while the game ignores their events.
    names = {0x01: 'Escape', 0x10: 'q', 0x1c: 'Return', 0x1d: 'Control_L',
             0x29: 'grave', 0x39: 'space'}
    if scan not in names:
        raise RuntimeError(f'Unmapped Linux game scan code: {scan:#x}')
    cfg = json.loads((Path(__file__).resolve().parents[1] / 'config/local_paths.json').read_text())
    matches = game_processes(Path(cfg['game_exe']))
    if len(matches) != 1:
        raise RuntimeError('Keyboard input requires one verified EU5 process')
    window = activate(matches[0].pid, 1920, 1080)
    def send(action):
        subprocess.run(['xdotool', action, '--window', str(window._hWnd), names[scan]],
                       check=True, capture_output=True, timeout=10)
    if down:
        send('keydown')
        time.sleep(.12)
    if up:
        send('keyup')


def type_text(text: str, pid: int):
    # Wine translates synthetic AltGr punctuation incorrectly on this AZERTY
    # desktop. The KDE clipboard bridge preserves the exact Unicode command.
    # Keep the prior clipboard in memory and restore it after the game pastes.
    window = activate(pid, 1920, 1080)
    service = ['qdbus6', 'org.kde.klipper', '/klipper']
    def clipboard():
        return subprocess.check_output([*service, 'getClipboardContents'], timeout=10).decode('utf-8').removesuffix('\n')
    def copy(value):
        subprocess.run([*service, 'setClipboardContents', value],
                       check=True, capture_output=True, timeout=10)
    previous = clipboard()
    try:
        copy(text)
        subprocess.run(['xdotool', 'key', '--window', str(window._hWnd),
                        '--clearmodifiers', '--delay', '150', 'ctrl+v'],
                       check=True, capture_output=True, timeout=10)
        time.sleep(.75)
    finally:
        if clipboard() == text:
            copy(previous)


def install_input_backend(pyautogui, current_pid):
    """Use window-directed xdotool events on Wayland (XWarpPointer is ignored)."""
    def send(action, *args):
        w = find_window(current_pid())
        if w is None:
            raise RuntimeError('EU5 input target disappeared')
        subprocess.run(['xdotool', action, '--window', str(w._hWnd), *map(str, args)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=10)

    def move(x, y):
        w = find_window(current_pid())
        send('mousemove', round(x - w.left), round(y - w.top))

    def button(action, x, y, button):
        move(x, y)
        send(action, {'left': 1, 'middle': 2, 'right': 3}[button])

    keys = {'ctrl': 'Control_L', 'shift': 'Shift_L', 'alt': 'Alt_L',
            'enter': 'Return', 'esc': 'Escape', 'escape': 'Escape',
            'space': 'space', 'backspace': 'BackSpace', 'tab': 'Tab',
            'up': 'Up', 'down': 'Down', 'left': 'Left', 'right': 'Right',
            'pageup': 'Prior', 'pagedown': 'Next', 'delete': 'Delete'}
    def key(action, name):
        send(action, keys.get(name, name.upper() if name.startswith('f') and name[1:].isdigit() else name))

    platform = pyautogui.platformModule
    platform._moveTo = move
    platform._mouseDown = lambda x, y, b: button('mousedown', x, y, b)
    platform._mouseUp = lambda x, y, b: button('mouseup', x, y, b)
    def click(x, y, b):
        button('mousedown', x, y, b)
        time.sleep(.12)
        button('mouseup', x, y, b)
    platform._click = click
    platform._keyDown = lambda name: key('keydown', name)
    platform._keyUp = lambda name: key('keyup', name)
    def scroll(clicks, x=None, y=None):
        if x is not None and y is not None:
            move(x, y)
        for _ in range(abs(int(clicks))):
            send('click', 4 if clicks > 0 else 5)
    platform._scroll = scroll
    return pyautogui


def game_processes(exe: Path):
    expected = exe.resolve()
    result = []
    for p in psutil.process_iter(['name', 'exe', 'cmdline']):
        try:
            args = p.info.get('cmdline') or []
            if p.info['exe'] and Path(p.info['exe']).resolve() == expected:
                result.append(p)
            elif args:
                arg = args[0].replace('\\', '/')
                if len(arg) > 2 and arg[1] == ':':
                    prefix = p.environ().get('WINEPREFIX')
                    if prefix:
                        mapped = Path(prefix) / 'dosdevices' / arg[:2].lower() / arg[3:]
                        if mapped.resolve() == expected:
                            result.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            continue
    return result


def launch(cfg, arguments):
    prefix = Path(cfg['proton_prefix'])
    prefix.mkdir(parents=True, exist_ok=True)
    drives = prefix / 'pfx/dosdevices'
    drives.mkdir(parents=True, exist_ok=True)
    game_drive = drives / 'r:'
    if game_drive.is_symlink() or game_drive.exists():
        if game_drive.resolve() != Path(cfg['game_dir']).resolve():
            raise RuntimeError('Private Proton R: drive already maps to an unrelated directory')
    else:
        game_drive.symlink_to(cfg['game_dir'], target_is_directory=True)
    user_drive = drives / 'u:'
    if user_drive.is_symlink() or user_drive.exists():
        if user_drive.resolve() != Path(cfg['user_dir']).resolve():
            raise RuntimeError('Private Proton U: drive already maps to an unrelated directory')
    else:
        user_drive.symlink_to(cfg['user_dir'], target_is_directory=True)
    env = os.environ.copy()
    shader_cache = prefix.parent / 'shader-cache'
    shader_cache.mkdir(parents=True, exist_ok=True)
    env.update(STEAM_COMPAT_DATA_PATH=str(prefix),
               STEAM_COMPAT_CLIENT_INSTALL_PATH=cfg['steam_dir'],
               SteamAppId=cfg['game_app_id'], SteamGameId=cfg['game_app_id'],
               STEAM_COMPAT_APP_ID=cfg['game_app_id'],
               WINEDEBUG='-all', PROTON_LOG='1', PROTON_LOG_DIR=str(prefix.parent),
               VKD3D_SHADER_CACHE_PATH=str(shader_cache),
               DXVK_SHADER_CACHE_PATH=str(shader_cache), DXVK_STATE_CACHE_PATH=str(shader_cache))
    env['PRESSURE_VESSEL_VARIABLE_DIR'] = str(prefix.parent / 'steam-runtime')
    log = prefix.parent / 'proton-launch.log'
    game_args = ['--user_dir=U:/' if a.startswith('--user_dir=') else a for a in arguments[1:]]
    runtime = Path(cfg['steam_runtime'])
    if not runtime.is_file():
        raise RuntimeError('Required Steam Linux Runtime is missing; rerun bootstrap_linux.py')
    command = [str(runtime), '--', cfg['proton'], 'run', 'R:\\binaries\\eu5.exe', *game_args]
    with log.open('ab') as output:
        wrapper = subprocess.Popen(command, env=env, cwd=Path(cfg['game_exe']).parent,
                                   stdout=output, stderr=output, start_new_session=True)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        matches = game_processes(Path(cfg['game_exe']))
        if len(matches) == 1:
            return matches[0], command
        if len(matches) > 1:
            raise RuntimeError('Multiple matching EU5 processes; refusing ambiguous ownership')
        if wrapper.poll() is not None:
            raise RuntimeError(f'Proton exited ({wrapper.returncode}); see {log}')
        time.sleep(.5)
    wrapper.terminate()
    raise RuntimeError(f'Proton did not start EU5 within 90 seconds; see {log}')
