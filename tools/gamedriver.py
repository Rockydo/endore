#!/usr/bin/env python3
"""Autonomous EU5 launcher, console hand, screenshot recorder, and process guard."""

from __future__ import annotations

import argparse
import csv
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from eu5_slot import (
    EX_TEMPFAIL,
    SlotBusy,
    acquire,
    game_visible_fingerprint,
    inspect_owner,
    mark_pending,
    release_token,
    require_token,
)
from runtime_state import directory as runtime_state_directory

ROOT = Path(__file__).resolve().parents[1]
STATE = runtime_state_directory(ROOT) / "gamedriver_session.json"
LOCATION_INDEX = ROOT / "docs/world/derived/location_index.csv"
# The installed build explicitly recognizes this display mode in its own UI
# layout scripts.  960x540 was rejected as an enum value and silently fell
# back to the 2560x1440 desktop mode before observer playback.
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080


def enable_dpi_awareness() -> None:
    """Keep pygetwindow and pyautogui in the same physical-pixel coordinate space."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except AttributeError:
            pass


enable_dpi_awareness()


def config() -> dict[str, object]:
    return json.loads((ROOT / "config/local_paths.json").read_text(encoding="utf-8-sig"))


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_steam() -> None:
    if os.name != "nt":
        if not any(p.info["name"] == "steam" for p in psutil.process_iter(["name"])):
            subprocess.Popen([str(config()["steam_exe"])], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(10)
        return
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "tools/steam_ensure.ps1"),
        ],
        text=True,
        capture_output=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    print(result.stdout.strip())


def close_game_crash_reporters(game_exe: Path) -> int:
    """Close only stale reporters belonging to this exact EU5 installation."""
    expected = (
        game_exe.parent / "crash_reporter" / "binaries" / "CrashReporter.exe"
    ).resolve()
    reporters: list[psutil.Process] = []
    for process in psutil.process_iter(("name", "exe")):
        try:
            if process.info["name"] != "CrashReporter.exe" or not process.info["exe"]:
                continue
            if Path(str(process.info["exe"])).resolve() == expected:
                reporters.append(process)
        except (psutil.AccessDenied, psutil.NoSuchProcess, OSError):
            continue
    for process in reporters:
        try:
            process.terminate()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            pass
    _, still_running = psutil.wait_procs(reporters, timeout=5)
    for process in still_running:
        try:
            process.kill()
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            pass
    if reporters:
        print(f"gamedriver: closed {len(reporters)} stale EU5 crash reporter(s)")
    return len(reporters)


def set_fixed_settings(user_dir: Path, *, visual_map: bool = False) -> None:
    path = user_dir / "pdx_settings.json"
    value = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    value.setdefault("Audio", {}).update(
        {
            "volume.bus:/": 0,
            "volume.vca:/MUSIC": 0,
            "volume.vca:/UI": 0,
            "volume.vca:/SFX": 0,
            "volume.vca:/AMBIENT_MAP": 0,
        }
    )
    value.setdefault("Graphics", {}).update(
        {
            # The completed ANTIQVITAS harness on this exact machine pins
            # DX12. Leaving this unset made the fresh ENDÓRË user directory
            # choose Vulkan, which crashed after custom-map game generation.
            "renderer": str(config().get("renderer", "DX12")),
            "display_mode": "windowed",
            "resolution": f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}",
            # 70% is an installed-UI setting value verified in a live menu.
            # The local UI already reports Upscale Method Disabled and Upscale
            # Quality Off, so this is a standalone render-load reduction.
            "render_scale": 0.7,
            "vsync": False,
            "setting_framerate_cap": "30",
            # The installed settings tooltip documents this as the maximum-speed
            # simulation priority toggle.  It is especially appropriate for
            # long autonomous Observer runs, where capture cadence matters more
            # than a smooth rendered frame rate.
            "maximize_tick_speed": True,
            "quality": "very_low",
            "mapobject_quality": "off",
            "anti_aliasing": "DISABLED",
            "portrait_multi_sampling": "x2",
            "texture_quality": "low",
            "anisotropic_filtering": "DISABLED",
            "refraction_quality": "disabled",
            "shadowmap_resolution": "disabled",
            "ssr_quality": "disabled",
            "blur_quality": "disabled",
            "low_quality_shaders": True,
            "animated_portraits": False,
            "portraits_ssao": False,
            "portraits_unsharp_masking": False,
            "bloom_quality": "disabled",
            "ssao": False,
            "depthoffield": False,
            "enable_particles": False,
            "unit_coa_resolution_size": "32 x 32",
            "gui_texture_streaming": True,
            "icon_scaling_quality": "none",
            "single_unit_armies": True,
        }
    )
    if visual_map:
        # Milestone map gates must exercise the renderer the player actually
        # sees.  The ordinary smoke profile deliberately disables 3D terrain
        # for speed, which can conceal stale or malformed terrain caches.
        value["Graphics"].update(
            {
                "quality": "medium",
                "mapobject_quality": "medium",
                "texture_quality": "high",
                "anisotropic_filtering": "x8",
                "low_quality_shaders": False,
                "render_scale": 1.0,
            }
        )
        # The native Terrain map mode still falls back to the paper flatmap at
        # the user's configured threshold.  M2 must test the actual 3D world,
        # so use the installed player setting that the working ANTIQVITAS
        # profile retains: never substitute the flat map during evidence.
        value.setdefault("Map", {}).update({"flatmap_mode": "never"})
    value.setdefault("Terrain", {}).update(
        {
            "3d_terrain_disable": not visual_map,
            "triplanar_uv_quality": "medium" if visual_map else "disabled",
        }
    )
    value.setdefault("Game", {}).update(
        {"skip_welcome_new_game": True, "first_time_playing": False}
    )
    value.setdefault("System", {}).update(
        {
            "scroll_speed": 100,
            "zoom_speed": 100,
            "mouse_cursor_zoom_mode": "mouse_cursor_zoom_mode_zoom_in_to_cursor",
            "user_bindings": "user_bindings/user.bindings",
        }
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent="\t") + "\n", encoding="utf-8")


def set_player_visual_settings(user_dir: Path) -> None:
    """Restore player-facing terrain without overwriting personal UI/audio choices."""

    path = user_dir / "pdx_settings.json"
    value = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    value.setdefault("Graphics", {}).update(
        {
            "quality": "medium",
            "mapobject_quality": "medium",
            "texture_quality": "high",
            "anisotropic_filtering": "x8",
            "low_quality_shaders": False,
            "render_scale": 1.0,
        }
    )
    value.setdefault("Map", {}).update({"flatmap_mode": "never"})
    value.setdefault("Terrain", {}).update(
        {
            "3d_terrain_disable": False,
            "triplanar_uv_quality": "medium",
        }
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent="\t") + "\n", encoding="utf-8")


def profile(args: argparse.Namespace) -> int:
    """Prepare the shared user directory for a later manual player launch."""

    running = [
        process
        for process in psutil.process_iter(["name"])
        if str(process.info.get("name", "")).casefold() == "eu5.exe"
    ]
    if running:
        print(
            "gamedriver: close EU5 before changing its persistent profile; "
            "the running game would overwrite it on exit",
            file=sys.stderr,
        )
        return 1
    user_dir = Path(str(config()["user_dir"]))
    if args.name == "visual":
        set_player_visual_settings(user_dir)
    else:
        set_fixed_settings(user_dir, visual_map=False)
    set_fixed_bindings(user_dir)
    print(f"gamedriver: configured {args.name} profile at {user_dir}")
    return 0


def set_fixed_bindings(user_dir: Path) -> None:
    """Install deterministic map/camera keys for autonomous terrain inspection.

    The retail profile binds the first map-mode slot to Ctrl+Q and pins the
    native ``terrain`` map mode there. Binding-file codes are the engine's
    documented USB/SDL values (Q=20), not Win32 set-1 injection codes (Q=16).
    Linux uses F6 for the console and clears its conflicting military-tab action.
    """
    path = user_dir / "user_bindings" / "user.bindings"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        """version=4

binding={
\tinput_action="max_zoom_out"
\tscancode=43
}

binding={
\tinput_action="camera_zoom_in"
\tscancode=75
}

binding={
\tinput_action="camera_zoom_out"
\tscancode=78
}

binding={
\tinput_action="mapmode_slot_1"
\tscancode=20
\tmodifier=ctrl
}

binding={
\tinput_action="find_province"
\tscancode=68
}
""",
        encoding="utf-8",
    )
    if os.name != "nt":
        with path.open("a", encoding="utf-8") as stream:
            stream.write('\nbinding={\n\tinput_action="console"\n\tscancode=63\n}\n'
                         '\nbinding={\n\tinput_action="top_left_6"\n\tscancode=0\n}\n')


def state() -> dict[str, object]:
    return json.loads(STATE.read_text(encoding="utf-8"))


def save_state(value: dict[str, object]) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def validate_state_identity(value: dict[str, object]) -> None:
    configured_user_dir = Path(str(config()["user_dir"])).resolve()
    session_repo = Path(str(value.get("repo", ""))).resolve()
    session_user_dir = Path(str(value.get("user_dir", ""))).resolve()
    if session_repo != ROOT.resolve():
        raise RuntimeError(
            f"session belongs to {session_repo}, not repository {ROOT.resolve()}"
        )
    if session_user_dir != configured_user_dir:
        raise RuntimeError(
            f"session user directory is {session_user_dir}, expected {configured_user_dir}"
        )


def process_from_state() -> psutil.Process:
    value = state()
    validate_state_identity(value)
    process = psutil.Process(int(value["pid"]))
    if process.create_time() != value["process_create_time"]:
        raise RuntimeError("PID was reused; refusing to control an unrelated process")
    token = str(value.get("slot_token", ""))
    if not token:
        raise RuntimeError("session predates the shared EU5 slot; refusing unsafe control")
    require_token(ROOT, token)
    return process


def stop_session_process(process: psutil.Process, timeout: int) -> bool:
    """Stop only the PID proven by this repository's tokenized session state."""
    try:
        process.terminate()
    except psutil.NoSuchProcess:
        return False
    _, alive = psutil.wait_procs([process], timeout=timeout)
    if alive:
        try:
            process.kill()
        except psutil.NoSuchProcess:
            pass
        psutil.wait_procs(alive, timeout=10)
    return True


def prepare_runtime_test_log(cfg: dict) -> Path:
    """Add test sinks to a private copy of installed logging defaults."""
    source = Path(cfg["game_dir"]) / "platform_specific_game_data/log_settings_live.json"
    settings = json.loads(source.read_text(encoding="utf-8-sig"))
    additions = json.loads((ROOT / "config/m1_test_log_settings.json").read_text())
    existing = {row["category"]: row for row in settings["loggers"]}
    for extra in additions["loggers"]:
        category = extra["category"]
        if category not in existing:
            settings["loggers"].append(extra)
        else:
            row = existing[category]
            row["always_flush_level"] = "debug"
            for sink in extra["sinks"]:
                if sink not in row["sinks"]:
                    row["sinks"].append(sink)
    target = Path(cfg["user_dir"]) / "endore_test_log_settings.json"
    target.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    return target


def launch(args: argparse.Namespace) -> int:
    fingerprint = game_visible_fingerprint(ROOT)
    try:
        lease = acquire(
            ROOT,
            f"gamedriver launch: {args.mode}",
            fingerprint=fingerprint,
            scope="session",
        )
    except SlotBusy as exc:
        pending = mark_pending(ROOT, f"gamedriver:{args.mode}", fingerprint, exc.owner)
        print(f"gamedriver: DEFERRED — {exc}", file=sys.stderr)
        print(f"gamedriver: pending gate recorded at {pending}", file=sys.stderr)
        return EX_TEMPFAIL
    direct_lease = not lease.inherited
    process: psutil.Process | None = None
    try:
        ensure_steam()
        cfg = config()
        user_dir = Path(str(cfg["user_dir"]))
        game_exe = Path(str(cfg["game_exe"]))
        close_game_crash_reporters(game_exe)
        if os.name != "nt":
            # Select the requested playset only after acquiring the machine
            # lease. A failed vanilla smoke must not leak into a later mod run.
            from enable_mod import configure_json
            configure_json(user_dir / "playsets.json",
                           "U:/mod/endore" if args.mode == "mod" else None)
        set_fixed_settings(user_dir, visual_map=getattr(args, "visual_map", False))
        set_fixed_bindings(user_dir)
        logs = user_dir / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        command = [
            str(game_exe),
            f"--user_dir={user_dir}",
            "--ignore-disable-mods-on-crash",
        ]
        if args.debug_mode:
            command.append("-debug_mode")
        if args.leavepops:
            command.append("-leavepops")
        if getattr(args, "visual_map", False):
            test_settings = prepare_runtime_test_log(cfg)
            test_settings_arg = str(test_settings) if os.name == "nt" else "U:/endore_test_log_settings.json"
            command.append(f"--log-settings={test_settings_arg}")
        command.extend(args.extra)
        if os.name == "nt":
            flags = subprocess.CREATE_NEW_PROCESS_GROUP
            if args.hidden:
                flags |= subprocess.CREATE_NO_WINDOW
            popen = subprocess.Popen(command, cwd=game_exe.parent, creationflags=flags,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            process = psutil.Process(popen.pid)
        else:
            import linux_runtime
            process, command = linux_runtime.launch(cfg, command)
        value = {
            "pid": process.pid,
            "process_create_time": process.create_time(),
            "started_at": now(),
            "command": command,
            "user_dir": str(user_dir),
            "error_log_initial_size": (logs / "error.log").stat().st_size
            if (logs / "error.log").exists()
            else 0,
            "mode": args.mode,
            "repo": str(ROOT.resolve()),
            "slot_token": lease.token,
            "slot_scope": lease.scope,
            "tree_fingerprint": fingerprint,
        }
        save_state(value)
        if direct_lease:
            lease.handoff(
                process,
                operation=f"gamedriver session: {args.mode}",
            )
        print(json.dumps(value, indent=2))
        return 0
    except Exception:
        if process is not None:
            stop_session_process(process, timeout=10)
        if direct_lease:
            release_token(ROOT, lease.token)
        raise


def _window_process_id(window) -> int:
    process_id = ctypes.c_ulong()
    ctypes.windll.user32.GetWindowThreadProcessId(
        window._hWnd,
        ctypes.byref(process_id),
    )
    return int(process_id.value)


def _hwnd_process_id(hwnd: int) -> int:
    process_id = ctypes.c_ulong()
    ctypes.windll.user32.GetWindowThreadProcessId(
        hwnd,
        ctypes.byref(process_id),
    )
    return int(process_id.value)


def find_window():
    if os.name != "nt":
        import linux_runtime
        return linux_runtime.find_window(process_from_state().pid)
    import pygetwindow

    target_pid = process_from_state().pid
    candidates = [
        window
        for window in pygetwindow.getAllWindows()
        # A minimized Win32 window reports a tiny title-bar geometry.  Keep it
        # eligible so activate_window() can restore it before asking for a
        # rendered frame; filtering it here makes the autonomous driver lose a
        # perfectly healthy game between screenshot and click.
        if "Europa Universalis V" in window.title
        and _window_process_id(window) == target_pid
    ]
    return max(candidates, key=lambda item: item.width * item.height) if candidates else None


def input_backend():
    import pyautogui
    if os.name != "nt":
        import linux_runtime
        linux_runtime.install_input_backend(pyautogui, lambda: process_from_state().pid)
    return pyautogui


def capture_screen(region=None):
    if os.name != "nt":
        import linux_runtime
        return linux_runtime.capture(process_from_state().pid, region)
    pyautogui = input_backend()
    return pyautogui.screenshot(region=region)


def rendered_frame_state(window) -> tuple[bool, float]:
    """Return whether the game client area is visibly rendered and its non-black share."""
    pyautogui = input_backend()

    title_height = min(32, max(0, window.height // 8))
    client_height = window.height - title_height
    if client_height < 40:
        return False, 0.0
    image = capture_screen(
        region=(window.left, window.top + title_height, window.width, client_height)
    ).convert("RGB").resize((64, 36))
    pixels = image.load()
    total = image.width * image.height
    non_black = sum(
        1
        for y in range(image.height)
        for x in range(image.width)
        if max(pixels[x, y]) > 20
    )
    share = non_black / total
    return share >= 0.05, share


def resource_loading_overlay_present(window) -> tuple[bool, float]:
    """Detect the main-menu resource-loading modal that blocks button input.

    EU5 can stop writing to debug.log while its asynchronous game resources
    are still loading.  The menu is fully painted in that state, but New Game
    clicks are discarded behind a fixed dark-brown modal at top centre.  Its
    fill is stable across the local vanilla and total-conversion menu art,
    unlike the background beneath it.
    """
    pyautogui = input_backend()

    left = window.left + round(window.width * 0.38)
    top = window.top + round(window.height * 0.035)
    width = max(1, round(window.width * 0.25))
    height = max(1, round(window.height * 0.095))
    image = capture_screen(region=(left, top, width, height)).convert("RGB")
    image = image.resize((80, 30))
    pixels = list(
        image.get_flattened_data()
        if hasattr(image, "get_flattened_data")
        else image.getdata()
    )
    brown = sum(
        1
        for value_r, value_g, value_b in pixels
        if value_r > value_b * 1.15
        and value_r > value_g * 1.03
        and (value_r + value_g + value_b) / 3 < 120
    )
    ratio = brown / len(pixels)
    # Local calibration: blocked resource modal 0.809; ready menu art 0.000.
    return ratio >= 0.45, ratio


def main_menu_new_game_button_state(image) -> tuple[bool, float, float]:
    """Detect the current-build New Game button in a captured main-menu frame.

    This is intentionally a post-click guard, not an input target.  Build
    24187685 can already have a MainMenu->Game preload transaction in flight,
    so its log state cannot prove that a click left the visible main menu.
    """
    import colorsys

    width, height = image.size
    crop = image.crop(
        (
            round(width * 0.055),
            round(height * 0.355),
            round(width * 0.20),
            round(height * 0.415),
        )
    ).convert("RGB").resize((120, 32))
    pixels = list(
        crop.get_flattened_data()
        if hasattr(crop, "get_flattened_data")
        else crop.getdata()
    )
    hsv = [colorsys.rgb_to_hsv(r / 255, g / 255, b / 255) for r, g, b in pixels]
    saturation = sum(item[1] for item in hsv) / len(hsv)
    warm_ratio = sum(
        red > blue * 1.25 and red > 90
        for red, _green, blue in pixels
    ) / len(pixels)
    # Local 1920x1080 calibration: ready menu saturation/warm = 0.724/0.119;
    # Load Game save-list frame = 0.400/0.097.
    return saturation >= 0.58 and warm_ratio >= 0.05, saturation, warm_ratio


def load_game_panel_state(image) -> tuple[bool, float]:
    """Detect the save-list page opened by an accidental Load Game click."""
    width, height = image.size
    crop = image.crop(
        (
            round(width * 0.05),
            round(height * 0.84),
            round(width * 0.21),
            round(height * 0.89),
        )
    ).convert("RGB").resize((120, 32))
    pixels = list(
        crop.get_flattened_data()
        if hasattr(crop, "get_flattened_data")
        else crop.getdata()
    )
    blue_ratio = sum(
        blue > red * 1.12 and blue > green * 1.05 and blue > 64
        for red, green, blue in pixels
    ) / len(pixels)
    # The save-list Back button is a stable blue-edged rectangle. Local
    # calibration: Load Game 0.218; ready main menu 0.001.
    return blue_ratio >= 0.12, blue_ratio


def is_hung_window(window) -> bool:
    """Use Windows' own hung-window check; a visible black window is not ready."""
    if os.name != "nt":
        return False  # frame/log transitions below remain the liveness gates
    return bool(ctypes.windll.user32.IsHungAppWindow(window._hWnd))


def mainmenu_game_transition_state(debug: Path) -> str:
    """Return the state of EU5's most recent MainMenu->Game transaction.

    Build 24187685 starts one of these transactions automatically while the
    main menu is still becoming interactive.  The resource-loading overlay can
    disappear, the window can respond, and debug.log can become quiet while
    that transaction remains in state 1.  New Game can join that active
    transaction, so callers must distinguish an existing state-1 load from a
    genuinely ignored click.  State 4 remains the binding completion signal.
    """
    try:
        lines = debug.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return "not-started"
    state = "not-started"
    for line in lines:
        if "Transition MainMenu->Game started" in line:
            state = "active"
        elif (
            "Running OnTransitionStateChanged callback for state 4" in line
            and "transition: MainMenu->Game" in line
        ):
            state = "complete"
    return state


def wait_ready(args: argparse.Namespace) -> int:
    process = process_from_state()
    value = state()
    user_dir = Path(str(value["user_dir"]))
    debug = user_dir / "logs/debug.log"
    deadline = time.monotonic() + args.timeout
    last_size = -1
    unchanged_since = time.monotonic()
    saw_window = False
    modal_attempts = 0
    try:
        process.cpu_percent()
    except psutil.NoSuchProcess:
        print("gamedriver: process exited before readiness probe", file=sys.stderr)
        return 1
    while time.monotonic() < deadline:
        try:
            alive = process.is_running() and process.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            alive = False
        if not alive:
            try:
                exit_code = process.wait(timeout=1)
            except psutil.NoSuchProcess:
                exit_code = "unknown"
            print(f"gamedriver: process exited with {exit_code}", file=sys.stderr)
            return 1
        window = find_window()
        saw_window = saw_window or window is not None
        responsive = bool(window) and not is_hung_window(window)
        rendered, non_black = rendered_frame_state(window) if window and responsive else (False, 0.0)
        resource_loading, resource_brown = (
            resource_loading_overlay_present(window)
            if window and responsive and rendered
            else (False, 0.0)
        )
        game_init = mainmenu_game_transition_state(debug)
        size = debug.stat().st_size if debug.exists() else 0
        if size != last_size:
            last_size = size
            unchanged_since = time.monotonic()
        quiet = time.monotonic() - unchanged_since
        try:
            cpu = process.cpu_percent(interval=1)
        except psutil.NoSuchProcess:
            print("gamedriver: process exited during readiness probe", file=sys.stderr)
            return 1
        elapsed = time.monotonic() - (deadline - args.timeout)
        menu_verified = True
        if os.name != "nt" and rendered and not resource_loading and elapsed >= args.minimum:
            import linux_runtime
            frame = capture_screen()
            action, coordinate = linux_runtime.menu_action(frame)
            menu_verified = action == "clear" and main_menu_new_game_button_state(frame)[0]
            if coordinate:
                modal_attempts += 1
                if modal_attempts > 4:
                    print("gamedriver: repeated first-run modal; refusing blind retries", file=sys.stderr)
                    return 2
                activate_window()
                click_normalized(*coordinate)
                print(f"gamedriver: dismissed identified {action} modal", flush=True)
        print(
            f"wait {elapsed:5.0f}s window={bool(window)} responsive={responsive} rendered={rendered} "
            f"nonblack={non_black:.1%} resources={resource_loading} "
            f"resource_brown={resource_brown:.1%} debug={size} quiet={quiet:.0f}s "
            f"game_init={game_init} cpu={cpu:.1f}%",
            flush=True,
        )
        if (
            saw_window
            and responsive
            and rendered
            and not resource_loading
            and menu_verified
            and elapsed >= args.minimum
            and quiet >= args.quiet_seconds
            and cpu < args.max_cpu
        ):
            value["ready_at"] = now()
            save_state(value)
            if getattr(args, "capture", None):
                session = getattr(args, "session", None) or datetime.now().strftime("%Y%m%d_%H%M%S")
                target = ROOT / "docs/screens" / session / f"{args.capture}.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                save_window_capture(target)
            print("gamedriver: menu-ready heuristic passed")
            return 0
        time.sleep(4)
    print("gamedriver: menu-ready timeout", file=sys.stderr)
    return 2


def activate_window(*, require_foreground: bool = True):
    if os.name != "nt":
        import linux_runtime
        return linux_runtime.activate(process_from_state().pid, WINDOW_WIDTH, WINDOW_HEIGHT, require_foreground)
    window = find_window()
    if not window:
        raise RuntimeError("EU5 window not found")
    if window.isMinimized:
        window.restore()
    user32 = ctypes.windll.user32
    # Screenshot capture reads desktop pixels rather than a private window
    # buffer. Keep the game visibly above unrelated applications and refuse to
    # capture if Windows will not grant foreground ownership; this avoids
    # accidentally recording material outside the game surface.
    hwnd_topmost = -1
    swp_showwindow = 0x0040
    swp_noownerzorder = 0x0200
    user32.SetWindowPos(
        window._hWnd,
        hwnd_topmost,
        0,
        0,
        WINDOW_WIDTH,
        WINDOW_HEIGHT,
        swp_showwindow | swp_noownerzorder,
    )
    # pygetwindow objects retain their old geometry after SetWindowPos. Refresh
    # before converting normalized driver coordinates, otherwise clicks may land
    # on a different monitor even though screenshots look plausible.
    time.sleep(0.2)
    window = find_window()
    if not window:
        raise RuntimeError("EU5 window disappeared after fixed-window positioning")
    if not require_foreground:
        # Captures and physical pointer input need a visible, topmost,
        # PID-verified rectangle, not Windows keyboard focus. Avoid invoking
        # the foreground-lock dance during EU5's volatile transition window;
        # a physical click on this topmost rectangle grants focus naturally.
        return window
    # A foreground EU5 window is already safe to capture.  Re-running the
    # cross-thread focus dance in that state can make Windows revoke focus from
    # a topmost window between the safety check and the input, despite the game
    # never leaving the foreground.
    target_pid = process_from_state().pid

    def foreground_belongs_to_game() -> bool:
        foreground_hwnd = user32.GetForegroundWindow()
        return bool(foreground_hwnd) and _hwnd_process_id(foreground_hwnd) == target_pid

    # EU5 may temporarily foreground an engine-owned child surface during the
    # MainMenu-to-Game transition. It is just as safe as the top-level window:
    # both handles are proven to belong to the tokenized game PID.
    if foreground_belongs_to_game():
        return window
    try:
        window.activate()
    except Exception:
        user32.SetForegroundWindow(window._hWnd)
    foreground = user32.GetForegroundWindow()
    kernel32 = ctypes.windll.kernel32
    current_thread = kernel32.GetCurrentThreadId()
    foreground_thread = user32.GetWindowThreadProcessId(foreground, None) if foreground else 0
    game_thread = user32.GetWindowThreadProcessId(window._hWnd, None)
    attached_foreground = bool(foreground_thread) and bool(
        user32.AttachThreadInput(foreground_thread, current_thread, True)
    )
    attached_game = bool(game_thread) and bool(
        user32.AttachThreadInput(game_thread, current_thread, True)
    )
    try:
        user32.AllowSetForegroundWindow(-1)
        user32.BringWindowToTop(window._hWnd)
        user32.SetActiveWindow(window._hWnd)
        user32.SetFocus(window._hWnd)
        user32.SetForegroundWindow(window._hWnd)
    finally:
        if attached_game:
            user32.AttachThreadInput(game_thread, current_thread, False)
        if attached_foreground:
            user32.AttachThreadInput(foreground_thread, current_thread, False)
    for attempt in range(12):
        # EU5 can destroy and recreate its top-level DirectX window during the
        # MainMenu-to-Game transition while keeping the same leased process.
        # Re-resolve the handle by PID before every attempt; a stale HWND makes
        # all focus APIs fail even though the game itself is healthy.
        refreshed = find_window()
        if refreshed is not None:
            window = refreshed
        # Windows sometimes refuses an ordinary SetForegroundWindow call after
        # EU5 destroys and recreates its DirectX child surface. Escalate through
        # two bounded, process-safe Win32 focus routes before giving up; never
        # target a handle that has not been tied to the leased EU5 PID.
        if attempt == 4:
            user32.ShowWindowAsync(window._hWnd, 9)  # SW_RESTORE
            user32.SwitchToThisWindow(window._hWnd, True)
        elif attempt == 8:
            # A synthetic ALT release is the documented foreground-lock escape
            # used by desktop automation when the caller cannot inherit the
            # foreground queue. It changes no game input state after release.
            user32.keybd_event(0x12, 0, 0, 0)
            user32.keybd_event(0x12, 0, 0x0002, 0)
        user32.BringWindowToTop(window._hWnd)
        user32.SetForegroundWindow(window._hWnd)
        time.sleep(0.4)
        if foreground_belongs_to_game():
            return window
    # The caller can itself be a background automation process while an IDE
    # owns Windows' foreground lock. Because SetWindowPos above made the
    # tokenized EU5 top-level window visible and topmost at a verified fixed
    # rectangle, one physical click in the middle of its OS title bar is a
    # bounded final focus route: it cannot hit game UI or another process.
    for _ in range(3):
        refreshed = find_window()
        if refreshed is None:
            time.sleep(0.4)
            continue
        window = refreshed
        user32.SetWindowPos(
            window._hWnd,
            hwnd_topmost,
            0,
            0,
            WINDOW_WIDTH,
            WINDOW_HEIGHT,
            swp_showwindow | swp_noownerzorder,
        )
        try:
            title_x = window.left + window.width // 2
            title_y = window.top + min(10, max(1, window.height // 100))
        except Exception:
            # The handle changed again between enumeration and rect lookup.
            time.sleep(0.4)
            continue
        user32.SetCursorPos(title_x, title_y)
        user32.mouse_event(0x0002, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTDOWN
        time.sleep(0.08)
        user32.mouse_event(0x0004, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTUP
        for _ in range(6):
            time.sleep(0.4)
            if foreground_belongs_to_game():
                return window
            user32.BringWindowToTop(window._hWnd)
            user32.SetForegroundWindow(window._hWnd)
    raise RuntimeError("EU5 could not be foregrounded; refusing desktop-pixel capture")


def focus_game():
    pyautogui = input_backend()

    window = activate_window(require_foreground=False)
    pyautogui.click(
        window.left + int(window.width * 0.75),
        window.top + int(window.height * 0.45),
    )
    time.sleep(0.5)
    return window


def screenshot(args: argparse.Namespace) -> int:
    pyautogui = input_backend()

    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    target = ROOT / "docs/screens" / session / f"{args.name}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    window = activate_window(require_foreground=True)
    image = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    image.save(target)
    print(target)
    return 0


def click(args: argparse.Namespace) -> int:
    pyautogui = input_backend()

    x, y = click_normalized(args.x, args.y, button=args.button)
    time.sleep(args.settle)
    print(
        f"clicked {args.button} normalized ({args.x:.3f}, {args.y:.3f}) at ({x}, {y})"
    )
    if args.capture:
        # Another topmost desktop application can briefly cover the game during
        # the settle period.  Re-activate and refresh the geometry before the
        # evidence capture so a post-input screenshot never documents an
        # unrelated window as if it were EU5 state.
        window = activate_window(require_foreground=True)
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        image = capture_screen(
            region=(window.left, window.top, window.width, window.height)
        )
        image.save(target)
        print(target)
    return 0


def click_normalized(x_fraction: float, y_fraction: float, *, button: str = "left") -> tuple[int, int]:
    """Click a fixed-window UI target expressed as a fraction of the client area."""
    pyautogui = input_backend()

    # The autonomous runner may leave the pointer at a desktop corner between
    # invocations.  PyAutoGUI otherwise aborts before it can move into the
    # already verified game window, turning a harmless parked pointer into a
    # false UI failure.  All actions remain constrained to ``activate_window``.
    pyautogui.FAILSAFE = False

    if not (0 <= x_fraction <= 1 and 0 <= y_fraction <= 1):
        raise ValueError("click coordinates must be normalized fractions from 0 through 1")
    window = activate_window(require_foreground=False)
    x = window.left + round(window.width * x_fraction)
    y = window.top + round(window.height * y_fraction)
    # Clausewitz/Jomini widgets can acknowledge hover yet drop pyautogui's
    # zero-duration click when the frame is composing a tooltip or modal.
    # A brief physical press/release is still imperceptible to the user and is
    # markedly more reliable for selector, event-option, and dialog controls.
    pyautogui.moveTo(x, y, duration=0.05)
    pyautogui.mouseDown(button=button)
    time.sleep(0.08)
    pyautogui.mouseUp(button=button)
    return x, y


def save_window_capture(target: Path) -> object:
    """Capture the PID-verified topmost EU5 rectangle, never the wider desktop."""
    pyautogui = input_backend()

    window = activate_window(require_foreground=True)
    image = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target)
    print(target)
    return image


def autosave_fingerprint(user_dir: Path) -> list[dict[str, object]]:
    """Describe the newest rotating autosaves without parsing or mutating them."""
    candidates: list[Path] = []
    for directory_name in ("save games", "savegames"):
        directory = user_dir / directory_name
        if directory.exists():
            candidates.extend(directory.glob("autosave_*.eu5"))
    newest = sorted(
        {path.resolve() for path in candidates},
        key=lambda path: path.stat().st_mtime_ns,
        reverse=True,
    )[:3]
    return [
        {
            "path": str(path.relative_to(user_dir)),
            "bytes": path.stat().st_size,
            "modified_utc": datetime.fromtimestamp(
                path.stat().st_mtime, timezone.utc
            ).isoformat(),
        }
        for path in newest
    ]


def wait_for_observer_pause(timeout: int, poll_interval: float = 1.0) -> bool:
    """Wait until the live Observer HUD proves that country selection ended.

    Debug-mode fresh games do not always render the centered red pause banner.
    They do render the fixed top-left ``You are currently in Observer Mode``
    panel once the country-selection lobby has actually transitioned. The
    centered crop alone is deliberately insufficient: a red political-map
    region can occupy the same pixels while the lobby is still active.
    """
    pyautogui = input_backend()

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            window = activate_window(require_foreground=True)
        except RuntimeError:
            return False
        image = capture_screen(
            region=(window.left, window.top, window.width, window.height)
        )
        observer_hud, paused, ratio, dark_ratio, light_ratio = (
            observer_frame_state(image)
        )
        if observer_hud:
            print(
                "gamedriver: live Observer HUD detected "
                f"(paused={paused} red={ratio:.3f} "
                f"dark={dark_ratio:.3f} light={light_ratio:.3f})"
            )
            return True
        time.sleep(poll_interval)
    return False


def transition_completion_signal(
    saw_state_four: bool,
    saw_cache_finish: bool,
    log_quiet_seconds: float,
    cache_settle: float,
    country_stable_seconds: float,
    country_required_seconds: float = 5.0,
) -> str | None:
    """Classify independently proven completion of MainMenu-to-Game.

    The log route remains preferred when build 24187685 emits both expected
    markers. A continuously rendered and responsive country-selection bar is
    an equally direct engine-state proof when either marker falls outside the
    sampled log suffix.
    """
    if country_stable_seconds >= country_required_seconds:
        return "country-selection"
    if saw_state_four and saw_cache_finish and log_quiet_seconds >= cache_settle:
        return "log"
    return None


def wait_for_transition_log(
    user_dir: Path, start_offset: int, timeout: int, cache_settle: int
) -> bool:
    """Wait for a proven MainMenu->Game completion after Continue or New Game.

    Either route can display an almost-full loading bar for several minutes;
    a fixed sleep is therefore unsafe.  The installed build writes state 4 only
    after committing the MainMenu->Game transaction.  The same local log then
    records cached-data rebuilds; waiting for it to go quiet after their
    completion prevents clicks landing on the 98%-complete loading screen. If
    those markers are omitted or missed after a log rotation, five continuous
    seconds of the calibrated country-selection frame provide an independent
    authoritative completion signal. The subsequent interactive-window gate
    reconfirms the same visual state before any input is sent.
    """
    debug = user_dir / "logs" / "debug.log"
    try:
        process = process_from_state()
    except (RuntimeError, psutil.NoSuchProcess):
        return False
    deadline = time.monotonic() + timeout
    scan_offset = start_offset
    saw_state_four = False
    saw_cache_finish = False
    last_change = time.monotonic()
    last_size = start_offset
    country_stable_since: float | None = None
    while time.monotonic() < deadline:
        try:
            alive = process.is_running() and process.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            alive = False
        if not alive:
            print(
                "gamedriver: process exited before MainMenu->Game completion",
                file=sys.stderr,
            )
            return False
        if debug.exists():
            size = debug.stat().st_size
            # A fresh engine transition can rotate or truncate debug.log.
            # Rebase rather than treating the old byte offset as permanent.
            if size < scan_offset:
                scan_offset = 0
            if size != last_size:
                last_change = time.monotonic()
                last_size = size
            if size > scan_offset:
                with debug.open("rb") as stream:
                    stream.seek(scan_offset)
                    suffix = stream.read().decode("utf-8", errors="replace")
                scan_offset = size
                saw_state_four = saw_state_four or (
                    "Setting Task state 4" in suffix and "MainMenu->Game" in suffix
                )
                saw_cache_finish = saw_cache_finish or (
                    "Finished ClearAndRecalculateCachedData" in suffix
                )
        now_monotonic = time.monotonic()
        try:
            # Desktop screenshots sample visible pixels. A topmost window can
            # still be covered by another topmost application, so foreground
            # the exact leased EU5 PID before treating pixels as engine state.
            window = activate_window(require_foreground=True)
        except (RuntimeError, psutil.NoSuchProcess):
            window = None
        responsive = bool(window) and not is_hung_window(window)
        rendered, _ = (
            rendered_frame_state(window)
            if window is not None and responsive
            else (False, 0.0)
        )
        try:
            country_frame, *_ = (
                country_selection_frame_present(window)
                if window is not None and responsive and rendered
                else (False, 0.0, 0.0, 0.0)
            )
        except OSError:
            country_frame = False
        if country_frame:
            country_stable_since = country_stable_since or now_monotonic
        else:
            country_stable_since = None
        country_stable_seconds = (
            now_monotonic - country_stable_since
            if country_stable_since is not None
            else 0.0
        )
        signal = transition_completion_signal(
            saw_state_four,
            saw_cache_finish,
            now_monotonic - last_change,
            cache_settle,
            country_stable_seconds,
        )
        if signal == "log":
            print("gamedriver: MainMenu->Game and cached-data completion detected")
            return True
        if signal == "country-selection":
            print(
                "gamedriver: country-selection frame proved MainMenu->Game "
                f"completion after {country_stable_seconds:.1f}s "
                "(logged completion markers unavailable)"
            )
            return True
        time.sleep(2)
    return False


def country_selection_frame_present(window) -> tuple[bool, float, float, float]:
    """Detect the fixed country-selection top bar in build 24187685.

    A merely responsive window is insufficient: both the main menu and the
    98% loading screen render non-black frames.  The country lobby has a
    locally stable dark-blue date bar across the top centre.  Its saturation,
    value, and value variance are calibrated against 35 successful lobby
    captures and 61 menu/loading captures in ``docs/screens``.
    """
    import colorsys
    pyautogui = input_backend()

    left = window.left + round(window.width * 0.35)
    top = window.top + round(window.height * (0.003 if os.name != "nt" else 0.035))
    width = max(1, round(window.width * 0.35))
    height = max(1, round(window.height * 0.03))
    image = capture_screen(region=(left, top, width, height)).convert("RGB")
    image = image.resize((200, 16))
    pixels = list(
        image.get_flattened_data()
        if hasattr(image, "get_flattened_data")
        else image.getdata()
    )
    hsv = [colorsys.rgb_to_hsv(r / 255, g / 255, b / 255) for r, g, b in pixels]
    saturation = sum(item[1] for item in hsv) / len(hsv)
    value = sum(item[2] for item in hsv) / len(hsv)
    variance = sum((item[2] - value) ** 2 for item in hsv) / len(hsv)
    present = (
        0.25 <= saturation <= 0.62
        and 0.15 <= value <= 0.30
        and 0.004 <= variance <= 0.03
    )
    return present, saturation, value, variance


def observer_confirmation_dialog_state(image) -> tuple[bool, float, float]:
    """Detect the Observer game-rule confirmation dialog's button row."""
    width, height = image.size
    crop = image.crop(
        (
            round(width * 0.32),
            round(height * 0.54),
            round(width * 0.68),
            round(height * 0.62),
        )
    ).convert("RGB").resize((100, 24))
    pixels = list(
        crop.get_flattened_data()
        if hasattr(crop, "get_flattened_data")
        else crop.getdata()
    )
    dark_ratio = sum(max(pixel) < 95 for pixel in pixels) / len(pixels)
    blue_ratio = sum(
        blue > red * 1.05
        and blue > green * 1.02
        and max(red, green, blue) > 50
        for red, green, blue in pixels
    ) / len(pixels)
    return dark_ratio >= 0.65 and blue_ratio >= 0.12, dark_ratio, blue_ratio


def observer_start_button_state(image, *, require_label=False) -> tuple[bool, float, float]:
    """Detect the bottom-centre gold Observer start control.

    ENDÓRË's dark-bronze button fills most of this crop, while the installed
    vanilla lobby uses a brighter and wider gold frame.  Both are authoritative
    layouts in build 24187685; require the shared gold signature and accept the
    measured dark-pixel floor of either skin.
    """
    width, height = image.size
    crop = image.crop(
        (
            round(width * 0.40),
            round(height * 0.80),
            round(width * 0.60),
            round(height * 0.91),
        )
    ).convert("RGB").resize((100, 30))
    pixels = list(
        crop.get_flattened_data()
        if hasattr(crop, "get_flattened_data")
        else crop.getdata()
    )
    dark_ratio = sum(max(pixel) < 95 for pixel in pixels) / len(pixels)
    gold_ratio = sum(
        red > green * 1.08
        and green > blue * 1.25
        and red > 90
        for red, green, blue in pixels
    ) / len(pixels)
    detected = dark_ratio >= 0.38 and gold_ratio >= 0.08
    if require_label:
        import linux_runtime
        text = linux_runtime.read_text(image, (.39, .85, .61, .90))
        detected = "start observing the game" in text
    return detected, dark_ratio, gold_ratio


def observer_toggle_ready(confirmation_seen: bool, start_visible: bool) -> bool:
    """Authorize Observer start only after the independent rule dialog proof."""
    return confirmation_seen and start_visible


def wait_for_interactive_game_window(
    timeout: int,
    stable_seconds: float = 5,
) -> bool:
    """Wait past the post-cache 98% loading screen.

    Build 24187685 can commit MainMenu->Game and finish every logged cached-data
    rebuild while its top-level window remains hung on "Loading Savegame -
    98%". Native-density maps make that interval materially longer. Require a
    rendered, Windows-responsive EU5 window continuously before any evidence
    capture or country-selection input.
    """
    try:
        process = process_from_state()
    except (RuntimeError, psutil.NoSuchProcess):
        return False
    deadline = time.monotonic() + timeout
    stable_since: float | None = None
    last_report = 0.0
    while time.monotonic() < deadline:
        try:
            alive = process.is_running() and process.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            alive = False
        if not alive:
            print(
                "gamedriver: process exited before country selection became interactive",
                file=sys.stderr,
            )
            return False
        try:
            window = activate_window(require_foreground=True)
        except (RuntimeError, psutil.NoSuchProcess):
            window = None
        responsive = bool(window) and not is_hung_window(window)
        rendered, non_black = (
            rendered_frame_state(window)
            if window is not None and responsive
            else (False, 0.0)
        )
        country_frame, bar_saturation, bar_value, bar_variance = (
            country_selection_frame_present(window)
            if window is not None and responsive and rendered
            else (False, 0.0, 0.0, 0.0)
        )
        now_monotonic = time.monotonic()
        if responsive and rendered and country_frame:
            stable_since = stable_since or now_monotonic
            stable = now_monotonic - stable_since
            if stable >= stable_seconds:
                print(
                    "gamedriver: post-cache window interactive "
                    f"(stable={stable:.1f}s nonblack={non_black:.1%} "
                    f"bar_s={bar_saturation:.3f} bar_v={bar_value:.3f} "
                    f"bar_var={bar_variance:.4f})"
                )
                return True
        else:
            stable_since = None
            stable = 0.0
        if now_monotonic - last_report >= 5:
            print(
                "gamedriver: waiting past post-cache loading "
                f"window={bool(window)} responsive={responsive} "
                f"rendered={rendered} country={country_frame} stable={stable:.1f}s "
                f"bar_s={bar_saturation:.3f} bar_v={bar_value:.3f} "
                f"bar_var={bar_variance:.4f}",
                flush=True,
            )
            last_report = now_monotonic
        time.sleep(2)
    print("gamedriver: post-cache interactive-window timeout", file=sys.stderr)
    return False


def wait_for_transition_start(
    user_dir: Path,
    start_offset: int,
    timeout: int,
    *,
    active_before_click: bool = False,
) -> bool:
    """Confirm that a main-menu click actually began MainMenu->Game.

    A fully painted and foregrounded EU5 main menu can still discard one click
    while its final UI frame is settling.  Detecting the engine's transition
    marker before entering the long load wait turns that intermittent miss
    into a bounded retry instead of a ten-minute false map failure.
    """
    debug = user_dir / "logs" / "debug.log"
    if active_before_click:
        # The installed build commonly begins MainMenu->Game while its visible
        # menu is still settling.  New Game joins that existing transaction;
        # requiring a second state-1 marker causes three destructive retries
        # and stops an otherwise valid load.  The later state-4 + cache gate
        # and country-frame detector still prove that the click took effect.
        current = mainmenu_game_transition_state(debug)
        if current in {"active", "complete"}:
            print(
                "gamedriver: New Game joined the active MainMenu->Game transaction"
            )
            return True
    deadline = time.monotonic() + timeout
    scan_offset = start_offset
    while time.monotonic() < deadline:
        if debug.exists():
            size = debug.stat().st_size
            if size < scan_offset:
                scan_offset = 0
            if size > scan_offset:
                with debug.open("rb") as stream:
                    stream.seek(scan_offset)
                    suffix = stream.read().decode("utf-8", errors="replace")
                scan_offset = size
                if "MainMenu->Game" in suffix:
                    print("gamedriver: MainMenu->Game transition started")
                    return True
        time.sleep(1)
    return False


def enter_live_observer(args: argparse.Namespace, target_dir: Path, prefix: str) -> bool:
    """Turn the loaded country-selection map into a paused live Observer HUD."""
    # A visible country-selection map is not necessarily input-ready directly
    # after its cache transaction.  Wait before the first Observer click;
    # screenshots from the local recovery probe showed that clicking earlier
    # merely opened the map's Country tooltip and did not toggle Observer.
    time.sleep(args.country_selection_settle)
    observer_ready = False
    for observer_attempt in range(1, 3):
        # A topmost game window can still lose Windows keyboard focus to the
        # shell that launched this command. Explicitly foreground the verified
        # leased PID so the first UI click is not consumed merely activating it.
        activate_window(require_foreground=True)
        click_normalized(0.23, 0.018 if os.name != "nt" else 0.047)
        time.sleep(args.ui_settle)
        enabled_image = save_window_capture(
            target_dir / f"{prefix}_observer_enabled_attempt{observer_attempt}.png"
        )
        if observer_attempt == 1:
            enabled_image.save(target_dir / f"{prefix}_observer_enabled.png")
        confirmation, confirmation_dark, confirmation_blue = (
            observer_confirmation_dialog_state(enabled_image)
        )
        start_visible, start_dark, start_gold = observer_start_button_state(
            enabled_image, require_label=os.name != "nt"
        )
        if confirmation:
            # With country changes prohibited by the active game rule, toggling
            # Observer opens a confirmation dialog. Accept only after its
            # button-row signature is visible; a missed Observe click must not
            # turn this coordinate into an unrelated map selection.
            activate_window(require_foreground=True)
            click_normalized(0.60, 0.582 if os.name != "nt" else 0.606)
            time.sleep(args.ui_settle)
            accepted_image = save_window_capture(
                target_dir
                / f"{prefix}_observer_rule_accepted_attempt{observer_attempt}.png"
            )
            accepted_image.save(target_dir / f"{prefix}_observer_rule_accepted.png")
            start_visible, start_dark, start_gold = observer_start_button_state(
                accepted_image, require_label=os.name != "nt"
            )
        # In this single-player ruleset a successful Observer toggle always
        # presents the blocking-country confirmation first. The ordinary
        # ``Select a Country`` control shares the same dark/gold paint as
        # ``Start Observing the game`` and used to satisfy the permissive
        # start-button detector after a missed Observe click. Require the
        # independently observed confirmation and its accepted post-state.
        if observer_toggle_ready(confirmation, start_visible):
            print(
                "gamedriver: Observer start control detected "
                f"(attempt={observer_attempt} dark={start_dark:.3f} "
                f"gold={start_gold:.3f})"
            )
            observer_ready = True
            break
        print(
            "gamedriver: Observer toggle did not reach a confirmed UI state "
            f"(attempt={observer_attempt} dialog_dark={confirmation_dark:.3f} "
            f"dialog_blue={confirmation_blue:.3f} start_dark={start_dark:.3f} "
            f"start_gold={start_gold:.3f}); retrying"
        )
    if not observer_ready:
        return False
    # The map is visible as soon as cached data finishes, but the observer
    # start button is not reliably interactive until its following UI frame.
    # This value was calibrated against the local save-load sequence.
    for start_attempt in range(1, 3):
        time.sleep(args.observer_enable_settle if start_attempt == 1 else args.ui_settle)
        # The accepted Observer control spans the bottom centre. Its true
        # centre remains unobscured by the optional country-information panel;
        # the former 0.42 target can fall outside the ordinary selection
        # button after a missed toggle and conceal the state error.
        activate_window(require_foreground=True)
        click_normalized(0.50, 0.876 if os.name != "nt" else 0.86)
        time.sleep(args.ui_settle)
        save_window_capture(target_dir / f"{prefix}_start_attempt{start_attempt}.png")
        if wait_for_observer_pause(max(15, args.live_timeout // 2)):
            save_window_capture(target_dir / f"{prefix}_live.png")
            return True
        print(
            f"gamedriver: Observer start attempt {start_attempt} did not show "
            "the pause banner; retrying"
        )
    return False


def recovery_evidence_path(session: str) -> Path:
    return ROOT / "docs/screens" / session / "observer_recovery.json"


def record_recovery_evidence(session: str, item: dict[str, object]) -> None:
    """Append machine-readable checkpoint/relaunch evidence beside screenshots."""
    path = recovery_evidence_path(session)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        history = json.loads(path.read_text(encoding="utf-8"))
    else:
        history = []
    history.append(item)
    path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")


def resume_observer_from_autosave(args: argparse.Namespace, cycle: int) -> bool:
    """Launch, continue the latest autosave, and return at the live Observer HUD.

    EU5's normal menu has a stable, locally verified route for a previously
    observed save: Continue -> Continue as Observer -> Observe -> Start
    Observing the game.  This is deliberately UI-driven instead of depending
    on undocumented save-file formats or console load semantics.
    """
    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    target_dir = ROOT / "docs/screens" / session
    cfg = config()
    user_dir = Path(str(cfg["user_dir"]))
    prefix = f"recovery_{cycle:02d}"
    evidence: dict[str, object] = {
        "cycle": cycle,
        "started_at": now(),
        "autosaves_before": autosave_fingerprint(user_dir),
        "steps": [],
    }

    for ui_attempt in range(1, 3):
        evidence["ui_attempt"] = ui_attempt
        print(f"gamedriver: recovery cycle {cycle}, menu attempt {ui_attempt}")
        launched = launch(
            argparse.Namespace(
                mode="mod",
                leavepops=False,
                debug_mode=False,
                hidden=False,
                visual_map=getattr(args, "visual_map", False),
                extra=[],
            )
        )
        if launched:
            evidence["steps"].append(f"launch-deferred-or-failed:{launched}")
            record_recovery_evidence(session, evidence)
            return False
        ready = wait_ready(
            argparse.Namespace(
                timeout=args.menu_timeout,
                minimum=args.menu_minimum,
                quiet_seconds=args.menu_quiet_seconds,
                max_cpu=args.menu_max_cpu,
            )
        )
        if ready:
            evidence["steps"].append("menu-ready-failed")
            record_recovery_evidence(session, evidence)
            stop(argparse.Namespace(timeout=10))
            continue

        save_window_capture(target_dir / f"{prefix}_menu_attempt{ui_attempt}.png")
        debug = user_dir / "logs" / "debug.log"
        debug_offset = debug.stat().st_size if debug.exists() else 0
        # The branded total-conversion menu places Continue lower than the
        # vanilla-layout coordinate used by the first recovery prototype.
        click_normalized(0.14, 0.360)
        time.sleep(args.ui_settle)
        save_window_capture(target_dir / f"{prefix}_continue_attempt{ui_attempt}.png")
        # The dialog advertises Enter as the Ok binding.  It is more reliable
        # than a mouse click while the menu is still composing its widgets.
        time.sleep(args.confirm_settle)
        activate_window()
        press_scan_code(0x1C)
        if not wait_for_transition_log(
            user_dir, debug_offset, args.load_timeout, args.cache_settle
        ):
            evidence["steps"].append("mainmenu-to-game-transition-timeout")
            record_recovery_evidence(session, evidence)
            stop(argparse.Namespace(timeout=10))
            continue
        if not wait_for_interactive_game_window(args.load_timeout):
            evidence["steps"].append("country-selection-interactive-timeout")
            record_recovery_evidence(session, evidence)
            stop(argparse.Namespace(timeout=10))
            continue
        time.sleep(args.ui_settle)
        save_window_capture(target_dir / f"{prefix}_country_select_attempt{ui_attempt}.png")

        # In the country-selection lobby, enabling Observer reveals the
        # bottom-centre 'Start Observing the game' control.  Do not use Space
        # here: the clock has not been started at this stage.
        attempt_prefix = f"{prefix}_attempt{ui_attempt}"
        if enter_live_observer(args, target_dir, attempt_prefix):
            evidence["steps"].append("live-observer-ready")
            evidence["completed_at"] = now()
            evidence["autosaves_after"] = autosave_fingerprint(user_dir)
            record_recovery_evidence(session, evidence)
            return True
        evidence["steps"].append("live-observer-banner-timeout")
        record_recovery_evidence(session, evidence)
        stop(argparse.Namespace(timeout=10))
    return False


def resume_observer(args: argparse.Namespace) -> int:
    """Expose the autosave-to-live-Observer transition as a bounded command."""
    if resume_observer_from_autosave(args, cycle=0):
        print("gamedriver: autosave resumed into live Observer")
        return 0
    print("gamedriver: could not resume latest autosave into live Observer", file=sys.stderr)
    return 1


def new_observer(args: argparse.Namespace) -> int:
    """Generate a new game and enter its live Observer HUD.

    This is the evidence-safe alternative to ``resume-observer`` when a map
    change can be serialized into an existing save.  It deliberately drives
    Main Menu -> New Game -> country selection -> Observer and records every
    transition beside the resulting visual evidence.
    """
    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    target_dir = ROOT / "docs/screens" / session
    cfg = config()
    user_dir = Path(str(cfg["user_dir"]))
    evidence_path = target_dir / "new_observer.json"
    evidence: dict[str, object] = {
        "started_at": now(),
        "steps": [],
    }
    target_dir.mkdir(parents=True, exist_ok=True)

    launched = launch(
        argparse.Namespace(
            mode="mod",
            leavepops=False,
            debug_mode=getattr(args, "debug_mode", False),
            hidden=False,
            visual_map=getattr(args, "visual_map", False),
            extra=[],
        )
    )
    if launched:
        evidence["steps"].append(f"launch-deferred-or-failed:{launched}")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        return launched

    ready = wait_ready(
        argparse.Namespace(
            timeout=args.menu_timeout,
            minimum=args.menu_minimum,
            quiet_seconds=args.menu_quiet_seconds,
            max_cpu=args.menu_max_cpu,
        )
    )
    if ready:
        evidence["steps"].append("menu-ready-failed")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        stop(argparse.Namespace(timeout=10))
        return 1

    save_window_capture(target_dir / "fresh_menu.png")
    debug = user_dir / "logs" / "debug.log"
    debug_offset = debug.stat().st_size if debug.exists() else 0
    transition_state_before_click = mainmenu_game_transition_state(debug)
    # The PID-verified 1936x1119 release-layout capture includes Win32 chrome.
    # In build 24187685 the menu centres are Continue ~=0.362, New Game
    # ~=0.420, and Load Game ~=0.475. The former 0.383 target can activate the
    # lower edge of Continue and expose its incompatible-save confirmation.
    # Confirm that the engine actually begins MainMenu->Game before entering
    # its long load wait: EU5 can intermittently discard an otherwise valid
    # foreground click during the menu's final composited frame.
    transition_started = False
    for click_attempt in range(1, args.new_game_attempts + 1):
        click_normalized(0.125, 0.368) if os.name != "nt" else click_normalized(0.14, 0.420)
        time.sleep(args.ui_settle)
        click_capture = target_dir / f"fresh_new_game_clicked_attempt{click_attempt}.png"
        post_click_image = save_window_capture(click_capture)
        if click_attempt == 1:
            save_window_capture(target_dir / "fresh_new_game_clicked.png")
        evidence["steps"].append(f"new-game-clicked:attempt{click_attempt}")
        load_panel, load_panel_blue = load_game_panel_state(post_click_image)
        still_menu, menu_saturation, menu_warm = main_menu_new_game_button_state(
            post_click_image
        )
        if still_menu:
            evidence["steps"].append(
                "new-game-click-visually-ignored:"
                f"saturation={menu_saturation:.3f}:warm={menu_warm:.3f}:"
                f"attempt{click_attempt}"
            )
            # A retained menu may have a modal above it (notably Continue's
            # incompatible-save confirmation). Escape restores a known clean
            # menu before the next bounded attempt; it is harmless when the
            # click was merely ignored.
            press_scan_code(0x01)
            time.sleep(args.ui_settle)
            evidence["steps"].append(
                f"retained-menu-dismissed-with-escape:attempt{click_attempt}"
            )
            continue
        if wait_for_transition_start(
            user_dir,
            debug_offset,
            args.transition_start_timeout,
            active_before_click=transition_state_before_click == "active",
        ):
            evidence["steps"].append(
                (
                    f"new-game-joined-active-transition:attempt{click_attempt}"
                    if transition_state_before_click == "active"
                    else f"new-game-transition-started:attempt{click_attempt}"
                )
            )
            transition_started = True
            break
        # Loading illustrations can contain the same blue values as the Load
        # Game panel's Back control.  Only classify the panel after the log has
        # independently failed to show a MainMenu->Game transition; a real
        # transition always outranks this deliberately conservative visual
        # tripwire.
        if load_panel:
            evidence["steps"].append(
                "new-game-target-error:load-game-panel:"
                f"blue={load_panel_blue:.3f}:attempt{click_attempt}"
            )
            evidence_path.write_text(
                json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
            )
            print(
                "gamedriver: New Game target opened the Load Game panel; "
                "refusing a false MainMenu->Game proof",
                file=sys.stderr,
            )
            stop(argparse.Namespace(timeout=10))
            return 1
        evidence["steps"].append(
            f"new-game-click-ignored:attempt{click_attempt}"
        )

    if not transition_started:
        evidence["steps"].append("mainmenu-to-game-transition-never-started")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        stop(argparse.Namespace(timeout=10))
        return 1

    if not wait_for_transition_log(
        user_dir, debug_offset, args.load_timeout, args.cache_settle
    ):
        evidence["steps"].append("mainmenu-to-game-transition-timeout")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        stop(argparse.Namespace(timeout=10))
        return 1
    if not wait_for_interactive_game_window(args.load_timeout):
        evidence["steps"].append("country-selection-interactive-timeout")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        stop(argparse.Namespace(timeout=10))
        return 1

    time.sleep(args.ui_settle)
    save_window_capture(target_dir / "fresh_country_select.png")
    evidence["steps"].append("fresh-country-selection-ready")
    if not enter_live_observer(args, target_dir, "fresh"):
        evidence["steps"].append("live-observer-banner-timeout")
        evidence_path.write_text(
            json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
        )
        stop(argparse.Namespace(timeout=10))
        return 1

    evidence["steps"].append("live-observer-ready")
    evidence["completed_at"] = now()
    evidence_path.write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8"
    )
    print("gamedriver: fresh new game entered live Observer")
    return 0


def start_observer(args: argparse.Namespace) -> int:
    """Exercise the final country-selection-to-Observer UI transition."""
    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    target_dir = ROOT / "docs/screens" / session
    if enter_live_observer(args, target_dir, "manual_selection"):
        print("gamedriver: country selection entered live Observer")
        return 0
    print("gamedriver: could not enter live Observer", file=sys.stderr)
    return 1


def observer_recover(args: argparse.Namespace) -> int:
    """Run Observer from durable autosaves, relaunching after renderer exits."""
    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    args.session = session
    if not resume_observer_from_autosave(args, cycle=0):
        return 1
    # `--seconds` is gameplay time under observation, not menu/load time.
    # A cold autosave reload can legitimately take several minutes.
    started = time.monotonic()
    restarts = 0
    while True:
        remaining = args.seconds - (time.monotonic() - started)
        if remaining <= 0:
            print(f"gamedriver: recovery observer completed with {restarts} restart(s)")
            return 0
        monitor = argparse.Namespace(
            seconds=remaining,
            capture_interval=args.capture_interval,
            status_interval=args.status_interval,
            poll_interval=args.poll_interval,
            session=session,
            maximum_speed=args.maximum_speed,
        )
        result = observer_run(monitor)
        if not result:
            print(f"gamedriver: recovery observer completed with {restarts} restart(s)")
            return 0
        restarts += 1
        record_recovery_evidence(
            session,
            {
                "cycle": restarts,
                "renderer_exit_at": now(),
                "autosaves_after_exit": autosave_fingerprint(
                    Path(str(config()["user_dir"]))
                ),
            },
        )
        if restarts > args.max_restarts:
            print(
                f"gamedriver: renderer exited {restarts} time(s), exceeding "
                f"--max-restarts={args.max_restarts}",
                file=sys.stderr,
            )
            return 1
        if not resume_observer_from_autosave(args, cycle=restarts):
            return 1


def drag(args: argparse.Namespace) -> int:
    """Drag across the rendered game window using normalized coordinates."""
    pyautogui = input_backend()

    # Window activation is sufficient for pointer drags. Unlike `focus_game`,
    # it does not click the map first and therefore preserves the inspected
    # country while testing viewport movement.
    window = activate_window()
    coordinates = (args.start_x, args.start_y, args.end_x, args.end_y)
    if any(not 0 <= value <= 1 for value in coordinates):
        raise ValueError("drag coordinates must be normalized fractions from 0 through 1")
    start = (
        window.left + round(window.width * args.start_x),
        window.top + round(window.height * args.start_y),
    )
    end = (
        window.left + round(window.width * args.end_x),
        window.top + round(window.height * args.end_y),
    )
    pyautogui.moveTo(*start)
    pyautogui.mouseDown(button=args.button)
    try:
        # EU5 distinguishes a middle-map click from camera rotation through
        # Jomini's MIDDLE_MOUSE_LOCK_TIME (installed value: 0.25 seconds).
        # Holding before motion makes the diagnostic camera gesture
        # deterministic while retaining ordinary zero-hold pan drags.
        if args.hold:
            time.sleep(args.hold)
        pyautogui.moveTo(*end, duration=args.duration)
    finally:
        pyautogui.mouseUp(button=args.button)
    time.sleep(args.settle)
    print(
        f"dragged {args.button} normalized ({args.start_x:.3f}, {args.start_y:.3f}) "
        f"to ({args.end_x:.3f}, {args.end_y:.3f})"
    )
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        # The requested drag settle can outlive Windows' foreground grant.
        # Reassert EU5 immediately before reading desktop pixels.
        save_window_capture(target)
    return 0


def move(args: argparse.Namespace) -> int:
    """Move the pointer without clicking, for edge-scroll and hover probes."""
    pyautogui = input_backend()

    window = activate_window()
    if not (0 <= args.x <= 1 and 0 <= args.y <= 1):
        raise ValueError("move coordinates must be normalized fractions from 0 through 1")
    x = window.left + round(window.width * args.x)
    y = window.top + round(window.height * args.y)
    pyautogui.moveTo(x, y, duration=args.duration)
    time.sleep(args.settle)
    print(f"moved normalized ({args.x:.3f}, {args.y:.3f}) to ({x}, {y})")
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        # Another topmost window may appear during the requested hover settle.
        # Reassert EU5 immediately before reading desktop pixels.
        save_window_capture(target)
    return 0


def scroll(args: argparse.Namespace) -> int:
    """Turn the mouse wheel at a normalized in-window point for map zoom probes."""
    pyautogui = input_backend()

    window = activate_window()
    if not (0 <= args.x <= 1 and 0 <= args.y <= 1):
        raise ValueError("scroll coordinates must be normalized fractions from 0 through 1")
    x = window.left + round(window.width * args.x)
    y = window.top + round(window.height * args.y)
    pyautogui.FAILSAFE = False
    pyautogui.moveTo(x, y, duration=min(args.duration, 0.2))
    # A large wheel delta delivered in one Windows message is coalesced by
    # Clausewitz into only a handful of zoom steps. Emit physical detents over
    # the requested duration so near/mid/far map gates are deterministic.
    detents = abs(args.clicks)
    direction = 1 if args.clicks > 0 else -1
    interval = args.duration / detents if detents else 0.0
    for _ in range(detents):
        if os.name != "nt":
            pyautogui.scroll(direction)
        elif args.backend == "post":
            # Some Clausewitz windows ignore the synthesized global input used
            # by pyautogui while still consuming ordinary WM_MOUSEWHEEL
            # messages. Deliver the message to the verified EU5 window, with
            # the cursor coordinates encoded exactly as Windows expects.
            wheel_delta = direction * 120
            wheel_wparam = ctypes.c_size_t((wheel_delta & 0xFFFF) << 16).value
            wheel_lparam = ctypes.c_size_t(
                ((y & 0xFFFF) << 16) | (x & 0xFFFF)
            ).value
            ctypes.windll.user32.SendMessageW(
                window._hWnd,
                0x020A,  # WM_MOUSEWHEEL
                wheel_wparam,
                wheel_lparam,
            )
        elif args.backend == "native":
            ctypes.windll.user32.mouse_event(
                0x0800,  # MOUSEEVENTF_WHEEL
                0,
                0,
                direction * 120,
                0,
            )
        else:
            pyautogui.scroll(direction)
        if interval:
            time.sleep(interval)
    time.sleep(args.settle)
    print(
        f"scrolled {args.clicks:+d} {args.backend} detents at normalized "
        f"({args.x:.3f}, {args.y:.3f})"
    )
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        # Wheel interpolation and settle can outlive Windows' foreground
        # grant. Reassert EU5 immediately before reading desktop pixels.
        save_window_capture(target)
    return 0


def hotkey(args: argparse.Namespace) -> int:
    pyautogui = input_backend()

    window = focus_game()
    keys = tuple(part.strip() for part in args.keys.split("+") if part.strip())
    if not keys:
        raise ValueError("hotkey must contain one or more keys separated by '+'")
    pyautogui.hotkey(*keys)
    time.sleep(args.settle)
    print(f"hotkey sent: {'+'.join(keys)}")
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        image = capture_screen(
            region=(window.left, window.top, window.width, window.height)
        )
        image.save(target)
        print(target)
    return 0


def press_console_key(vk: int) -> None:
    key_up = 0x0002
    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
    ctypes.windll.user32.keybd_event(vk, 0, key_up, 0)


def press_scan_code(scan_code: int) -> None:
    if os.name != "nt":
        import linux_runtime
        linux_runtime.scan_key(scan_code)
        return
    key_up = 0x0002
    scan_flag = 0x0008
    ctypes.windll.user32.keybd_event(0, scan_code, scan_flag, 0)
    ctypes.windll.user32.keybd_event(0, scan_code, scan_flag | key_up, 0)


def toggle_console() -> None:
    if os.name != "nt":
        pyautogui = input_backend()
        pyautogui.keyDown("f6")
        time.sleep(.15)
        pyautogui.keyUp("f6")
    else:
        press_scan_code(0x29)


def debug_console_visible(image) -> bool:
    """Verify the live console's fixed toolbox headings or Windows treatment."""
    if os.name != "nt":
        import linux_runtime
        headings = (("toolbox", (.008, .718, .14, .748)),
                    ("2d tools", (.008, .816, .13, .855)),
                    ("3d editors", (.008, .916, .14, .952)))
        return all(label in linux_runtime.read_text(image, box) for label, box in headings)
    rgb = image.convert("RGB")
    width, height = rgb.size
    gold = 0
    for y_fraction in (0.683, 0.710, 0.719, 0.754, 0.777, 0.785):
        for x_fraction in (0.03, 0.05, 0.155, 0.28):
            red, green, blue = rgb.getpixel(
                (round(width * x_fraction), round(height * y_fraction))
            )
            if (
                red >= 90
                and green >= 60
                and red >= green * 1.08
                and green >= blue * 1.18
            ):
                gold += 1
    return gold >= 8


def console(args: argparse.Namespace) -> int:
    pyautogui = input_backend()

    # The debug console is a window-level surface; foregrounding it must not
    # first select a map country, which made country-inspection runs unstable.
    window = activate_window()
    # Physical key directly below Escape (scan code 0x29) works across QWERTY
    # and AZERTY layouts; virtual-key fallbacks cover OEM mappings.
    if args.already_open:
        pyautogui.click(
            window.left + int(window.width * 0.14),
            window.top + int(window.height * (0.694 if os.name != "nt" else 0.74)),
        )
        time.sleep(0.4)
    else:
        toggle_console()
        time.sleep(1)
    console_frame = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    if not debug_console_visible(console_frame):
        print(
            "gamedriver: debug console is not visibly open; "
            "launch the bounded navigation probe with --debug-mode",
            file=sys.stderr,
        )
        return 2
    if os.name != "nt":
        import linux_runtime
        click_normalized(.14, .694)
        linux_runtime.type_text(args.command, process_from_state().pid)
    elif args.paste:
        import pyperclip

        pyperclip.copy(args.command)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.5)
    else:
        for index, segment in enumerate(args.command.split("_")):
            if index:
                # Raw VK_8 without Shift emits '_' on the active French layout.
                press_console_key(0x38)
            pyautogui.write(segment, interval=0.015)
    press_scan_code(0x1C)
    time.sleep(args.settle)
    if not args.leave_open:
        toggle_console()
        time.sleep(0.5)
    print(f"console command sent: {args.command}")
    return 0


def terrain_map(args: argparse.Namespace) -> int:
    """Activate the native default Terrain map mode through its pinned slot.

    ``mapmode terrain`` is not a console command in retail EU5; it is a GUI
    data-model action.  The first pinned slot is Terrain by default, and the
    shipped input profile exposes that exact route as Ctrl+Q.  Send physical
    scan code 0x10 while holding Ctrl on Windows. On Linux, verify and click
    the native slot tooltip because its modifier shortcut did not execute.
    """
    pyautogui = input_backend()

    window = activate_window()
    if os.name != "nt":
        import linux_runtime
        # Hover the native slot first. If the bar is collapsed, open it and
        # require its actual Terrain tooltip before selecting anything.
        def terrain_slot_visible():
            pyautogui.moveTo(window.left + round(window.width * .35),
                             window.top + round(window.height * .977))
            time.sleep(1.5)
            frame = capture_screen(region=(window.left, window.top, window.width, window.height))
            return "terrain (default)" in linux_runtime.read_text(frame, (.23, .62, .47, .70))
        if not terrain_slot_visible():
            click_normalized(.5, .981)
            if not terrain_slot_visible():
                print("gamedriver: native Terrain slot is not visibly available", file=sys.stderr)
                return 2
        click_normalized(.35, .977)
        pyautogui.moveTo(window.left + round(window.width * .5),
                         window.top + round(window.height * .1))
    else:
        ctrl_down = 0x0000
        ctrl_up = 0x0002
        ctypes.windll.user32.keybd_event(0x11, 0, ctrl_down, 0)  # VK_CONTROL
        try:
            press_scan_code(0x10)  # Q-position scan code used by default.profile
        finally:
            ctypes.windll.user32.keybd_event(0x11, 0, ctrl_up, 0)
    time.sleep(args.settle)
    print("terrain map requested through native Terrain slot")
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        image = capture_screen(
            region=(window.left, window.top, window.width, window.height)
        )
        image.save(target)
        print(target)
    return 0


def exact_location_camera_command(location: str) -> str:
    """Return the installed camera command for one generated location key.

    The renderer camera uses four world units for each generated 4096x2048
    control pixel, but its world Y origin is at the *bottom* of that control
    frame.  The first live calibration deliberately caught the inverse-axis
    failure: Old Forest ``(1589,500)`` placed the camera in southern Gondor
    when serialized as ``6356,2000``.  It must instead use
    ``6356,(2048-500)*4``.  Binding a key through the generated index makes
    this route source-coordinate exact without relying on the console's
    unreliable ``goto <key>`` lookup.
    """
    try:
        with LOCATION_INDEX.open(encoding="utf-8-sig", newline="") as handle:
            rows = [row for row in csv.DictReader(handle) if row["key"] == location]
    except (OSError, KeyError) as exc:
        raise ValueError(f"cannot read generated location index: {exc}") from exc
    if len(rows) != 1:
        raise ValueError(
            f"generated location key {location!r} resolves to {len(rows)} index rows"
        )
    try:
        control_x = int(rows[0]["control_x"])
        control_y = int(rows[0]["control_y"])
    except (KeyError, ValueError) as exc:
        raise ValueError(f"invalid control coordinates for {location!r}: {exc}") from exc
    world_y = (2048 - control_y) * 4
    return f"Camera.SetTransform {control_x * 4} 0 {world_y} 1800 72 0"


def goto_location(args: argparse.Namespace) -> int:
    """Center on an exact generated key through the proven console camera ABI.

    Finder and the engine's textual ``goto`` command can both accept input yet
    leave the camera on an unrelated result.  The generated key instead maps
    to its audited control coordinate and invokes the installed
    ``Camera.SetTransform`` ABI.  A measured screen change remains mandatory,
    so a typed but ignored command cannot label a screenshot.
    """
    pyautogui = input_backend()

    location = args.location.strip()
    if not location or not re.fullmatch(r"[A-Za-z0-9_]+", location):
        print("gamedriver: invalid internal location key", file=sys.stderr)
        return 1
    try:
        camera_command = exact_location_camera_command(location)
    except ValueError as exc:
        print(f"gamedriver: {exc}", file=sys.stderr)
        return 1
    window = activate_window()
    before = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    result = console(
        argparse.Namespace(
            command=camera_command,
            settle=args.settle,
            already_open=False,
            leave_open=False,
            paste=True,
        )
    )
    if result:
        return result
    window = activate_window()
    pyautogui.moveTo(
        window.left + round(window.width * 0.50),
        window.top + round(window.height * 0.10),
        duration=0.1,
    )
    time.sleep(1)
    after = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    delta = camera_delta_ratio(before, after)
    if delta < MIN_FINDER_CAMERA_DELTA:
        print(
            "gamedriver: goto did not prove a camera transition "
            f"for {location!r} (delta={delta:.6f})",
            file=sys.stderr,
        )
        return 2
    print(
        f"gamedriver: centered internal location {location!r} "
        f"(camera_delta={delta:.6f})"
    )
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        save_window_capture(target)
    return 0


def key(args: argparse.Namespace) -> int:
    pyautogui = input_backend()

    # Preserve map/country selection when sending viewport or UI shortcuts.
    activate_window()
    if args.char:
        pyautogui.press(args.code)
    elif args.scan:
        press_scan_code(int(args.code, 0))
    else:
        press_console_key(int(args.code, 0))
    time.sleep(args.settle)
    print(f"key sent: {'scan' if args.scan else 'vk'} {args.code}")
    return 0


FINDER_TAB = (0.830, 0.140)
# The Finder shortcut menu's explicit `Open Finder` button (not the map below
# it) is centered around x=1280, y=322 in the fixed 1920x1080 viewport.
FINDER_OPEN = (0.667, 0.298)
# Finder's editable search box is in the header of the opened lateral view.
# The former y=.290 point is in the empty results area: text was therefore sent
# to the map rather than the field, and Enter could act on an unrelated selection.
# Coordinates are normalized against the verified 1920x1080 EU5 viewport.
FINDER_TEXT = (0.870, 0.222)
# The first result button begins immediately under the search header.  Clicking
# it is more robust than synthesizing Return through the input stack and
# executes FindLocationItem.OnClick directly.
FINDER_FIRST_RESULT = (0.870, 0.280)
MIN_FINDER_CAMERA_DELTA = 0.002


def camera_delta_ratio(before, after) -> float:
    """Measure map-camera change inside a UI-safe central crop."""
    if before.size != after.size:
        return 1.0
    width, height = before.size
    crop = (
        round(width * 0.30),
        round(height * 0.18),
        round(width * 0.72),
        round(height * 0.78),
    )
    left = np.asarray(before.convert("RGB").crop(crop), dtype=np.int16)
    right = np.asarray(after.convert("RGB").crop(crop), dtype=np.int16)
    return float(np.abs(left - right).mean() / 255.0)


def focus_location(args: argparse.Namespace) -> int:
    """Center the live non-debug camera through EU5's clickable native Finder."""
    pyautogui = input_backend()
    import pyperclip

    query = args.query.strip()
    if not query:
        print("gamedriver: location query is empty", file=sys.stderr)
        return 1
    if not query.isascii():
        print(
            "gamedriver: use a distinctive ASCII prefix for location finder "
            "automation",
            file=sys.stderr,
        )
        return 1
    window = activate_window()
    before = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    # The installed EU5 right-panel Finder exposes a reliable two-step clickable
    # control. The advertised F11 shortcut does not reach the active Observer
    # viewport on this host, so use the visible control rather than claiming a
    # focus action that never moved the camera.
    pyautogui.click(
        window.left + round(window.width * FINDER_TAB[0]),
        window.top + round(window.height * FINDER_TAB[1]),
    )
    time.sleep(args.open_settle)
    window = activate_window()
    pyautogui.click(
        window.left + round(window.width * FINDER_OPEN[0]),
        window.top + round(window.height * FINDER_OPEN[1]),
    )
    time.sleep(args.open_settle)
    # Finder does not consistently transfer keyboard focus to its edit box
    # when another location panel owned focus.  An unfocused write silently
    # leaves the old selection active, so Enter can center an unrelated place.
    # Click the stable search-box interior and replace any retained query.
    window = activate_window()
    pyautogui.click(
        window.left + round(window.width * FINDER_TEXT[0]),
        window.top + round(window.height * FINDER_TEXT[1]),
    )
    pyautogui.hotkey("ctrl", "a")
    pyautogui.press("backspace")
    # The Finder consumes direct key synthesis inconsistently under this
    # machine's French keyboard layout.  The same native Ctrl+V path used by
    # the proven console driver provides exact ASCII text without layout drift.
    pyperclip.copy(query)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(args.search_settle)
    # Keep an inspectable readback of the native Finder query whenever the
    # caller asked for evidence.  A camera-delta alone cannot establish that
    # the requested text reached the edit box.
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        query_target = ROOT / "docs/screens" / session / f"{args.capture}_finder_query.png"
        save_window_capture(query_target)
    window = activate_window()
    pyautogui.click(
        window.left + round(window.width * FINDER_FIRST_RESULT[0]),
        window.top + round(window.height * FINDER_FIRST_RESULT[1]),
    )
    time.sleep(args.settle)
    # The selected result centers the camera and intentionally leaves Finder
    # open. Its focused edit box owns Escape as FindLocationView.OnClose.
    press_scan_code(0x01)
    time.sleep(1)
    # Keep hover popups out of the evidence frame after the camera transition.
    window = activate_window()
    pyautogui.moveTo(
        window.left + round(window.width * 0.98),
        window.top + round(window.height * 0.04),
        duration=0.1,
    )
    time.sleep(1)
    window = activate_window()
    after = capture_screen(
        region=(window.left, window.top, window.width, window.height)
    )
    delta = camera_delta_ratio(before, after)
    if delta < MIN_FINDER_CAMERA_DELTA:
        print(
            "gamedriver: Finder did not prove a camera transition "
            f"for {query!r} (delta={delta:.6f})",
            file=sys.stderr,
        )
        return 2
    print(
        f"gamedriver: focused first location matching {query!r} "
        f"(camera_delta={delta:.6f})"
    )
    if args.capture:
        session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
        target = ROOT / "docs/screens" / session / f"{args.capture}.png"
        save_window_capture(target)
    return 0


def observer_pause_banner(image) -> tuple[bool, float]:
    """Detect the centered red `Game is Paused` banner in the fixed EU5 layout.

    This deliberately uses only a narrow, stable UI region.  It avoids sending
    a blind Space key while the game is already running, which would otherwise
    alternate between accelerating and pausing an Observer playback run.
    """
    width, height = image.size
    left = int(width * 0.44)
    top = int(height * 0.16)
    right = int(width * 0.56)
    bottom = int(height * 0.20)
    region = image.crop((left, top, right, bottom)).convert("RGB").resize((80, 40))
    pixels = list(
        region.get_flattened_data()
        if hasattr(region, "get_flattened_data")
        else region.getdata()
    )
    red = sum(
        1
        for value_r, value_g, value_b in pixels
        if value_r >= 80 and value_r >= value_g * 1.45 and value_r >= value_b * 1.65
    )
    ratio = red / len(pixels)
    # This detector is intentionally permissive because every action based on
    # it is now gated by observer_frame_state's independent Observer HUD. Live
    # calibration spans 0.293..0.436 for the banner and 0.192 without it.
    return ratio >= 0.24, ratio


def observer_hud_banner(image) -> tuple[bool, float, float]:
    """Detect the fixed top-left live-Observer status panel.

    The panel occupies a stable release-layout rectangle and is nearly black,
    with a small amount of bright eye/text paint.  The country-selection lobby
    shows the political map in this region, while the intervening loading
    veil is nearly all white.  Requiring both dark background and light glyphs
    keeps either state from becoming a false positive.
    """
    width, height = image.size
    region = image.crop(
        (
            int(width * 0.005),
            int(height * 0.070),
            int(width * 0.325),
            int(height * 0.115),
        )
    ).convert("RGB")
    pixels = list(
        region.get_flattened_data()
        if hasattr(region, "get_flattened_data")
        else region.getdata()
    )
    dark_ratio = sum(1 for red, green, blue in pixels if max(red, green, blue) < 70) / len(pixels)
    light_ratio = sum(1 for red, green, blue in pixels if min(red, green, blue) > 150) / len(pixels)
    return dark_ratio >= 0.70 and light_ratio >= 0.005, dark_ratio, light_ratio


def observer_frame_state(
    image,
) -> tuple[bool, bool, float, float, float]:
    """Classify an Observer frame using the HUD as the live-state authority.

    The pause banner remains useful for deciding whether playback should be
    resumed, but it is not unique to the live game: country-selection map
    paint can satisfy the same red-pixel heuristic. Requiring the independent
    top-left Observer HUD prevents that lobby state from passing either the
    fresh-game gate or the playback pause check.
    """
    paused, red_ratio = observer_pause_banner(image)
    observer_hud, dark_ratio, light_ratio = observer_hud_banner(image)
    return observer_hud, paused and observer_hud, red_ratio, dark_ratio, light_ratio


def observer_run(args: argparse.Namespace) -> int:
    """Autonomously keep an active Observer session running and capture evidence."""
    pyautogui = input_backend()

    try:
        process = process_from_state()
    except (FileNotFoundError, psutil.NoSuchProcess):
        print("gamedriver: no active game session", file=sys.stderr)
        return 1
    value = state()
    user_dir = Path(str(value["user_dir"]))
    error_log = user_dir / "logs" / "error.log"
    error_size = error_log.stat().st_size if error_log.exists() else 0
    session = args.session or datetime.now().strftime("%Y%m%d_%H%M%S")
    target_dir = ROOT / "docs/screens" / session
    target_dir.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + args.seconds
    next_capture = time.monotonic()
    next_status = time.monotonic()
    captures = 0
    resumes = 0
    last_pause_state: bool | None = None

    if args.maximum_speed:
        # A direct UI coordinate is not stable here: in the current 1920px
        # layout the former target is the multiplayer control.  Fresh Observer
        # games enter paused; physical Space is the locally verified play
        # toggle and keeps the existing maximum-tick-speed setting effective.
        activate_window()
        press_scan_code(0x39)
        time.sleep(0.5)

    while time.monotonic() < deadline:
        try:
            alive = process.is_running() and process.status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess:
            alive = False
        if not alive:
            print("gamedriver: observer process exited", file=sys.stderr)
            return 1
        try:
            window = activate_window()
        except RuntimeError as error:
            # A crashing EU5 process can briefly remain visible to psutil while
            # Windows has already destroyed its top-level window.  Treat that
            # as a bounded observer termination rather than emitting a Python
            # traceback that obscures the game-side crash evidence.
            print(
                f"gamedriver: observer window unavailable ({error}); "
                "ending monitor",
                file=sys.stderr,
            )
            return 1
        image = capture_screen(
            region=(window.left, window.top, window.width, window.height)
        )
        _, paused, red_ratio, _, _ = observer_frame_state(image)
        if paused:
            press_scan_code(0x39)
            resumes += 1
            time.sleep(0.35)
        if time.monotonic() >= next_capture:
            capture = target_dir / f"observer_{captures:04d}.png"
            image.save(capture)
            print(capture)
            captures += 1
            next_capture += args.capture_interval
        current_error_size = error_log.stat().st_size if error_log.exists() else 0
        if current_error_size != error_size:
            print(
                f"observer: error.log changed {error_size}->{current_error_size}",
                flush=True,
            )
            error_size = current_error_size
        if time.monotonic() >= next_status or paused != last_pause_state:
            elapsed = args.seconds - max(0.0, deadline - time.monotonic())
            print(
                f"observer {elapsed:5.1f}s paused={paused} banner_red={red_ratio:.3f} "
                f"resumes={resumes} captures={captures}",
                flush=True,
            )
            last_pause_state = paused
            next_status += args.status_interval
        time.sleep(args.poll_interval)
    print(
        f"gamedriver: observer interval complete ({args.seconds:.1f}s; "
        f"resumes={resumes}; captures={captures}; error_log={error_size})"
    )
    return 0


def stop(args: argparse.Namespace) -> int:
    try:
        value = state()
    except FileNotFoundError:
        print("gamedriver: already stopped (no configured session)")
        return 0
    try:
        validate_state_identity(value)
    except RuntimeError as exc:
        print(f"gamedriver: refusing foreign session state — {exc}", file=sys.stderr)
        return 1
    token = str(value.get("slot_token", ""))
    if not token:
        print(
            "gamedriver: refusing to stop an unleased legacy session",
            file=sys.stderr,
        )
        return 1
    scope = str(value.get("slot_scope", "session"))
    process: psutil.Process | None = None
    try:
        candidate = psutil.Process(int(value["pid"]))
        if candidate.create_time() != value["process_create_time"]:
            raise RuntimeError("PID was reused; refusing to stop an unrelated process")
        process = candidate
    except psutil.NoSuchProcess:
        pass
    owner = inspect_owner(ROOT, reclaim_stale=False)
    if owner is not None and owner.get("token") != token:
        print(
            "gamedriver: refusing to stop a session owned by another token",
            file=sys.stderr,
        )
        return 1
    if process is not None:
        require_token(ROOT, token)
    stopped = stop_session_process(process, args.timeout) if process else False
    if process is not None:
        close_game_crash_reporters(Path(str(config()["game_exe"])))
    if scope == "session":
        release_token(ROOT, token)
    if stopped:
        print(f"gamedriver: stopped configured EU5 session: {value['pid']}")
    else:
        print("gamedriver: configured EU5 session was already stopped")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="subcommand", required=True)
    launch_parser = sub.add_parser("launch")
    launch_parser.add_argument("--mode", choices=("vanilla", "mod"), default="mod")
    launch_parser.add_argument("--leavepops", action="store_true")
    launch_parser.add_argument(
        "--no-debug-mode",
        action="store_false",
        dest="debug_mode",
        help="Launch without -debug_mode for a bounded non-debug renderer probe.",
    )
    launch_parser.set_defaults(debug_mode=True)
    launch_parser.add_argument("--hidden", action="store_true")
    launch_parser.add_argument(
        "--visual-map",
        action="store_true",
        help="enable player-facing 3D terrain quality for milestone map gates",
    )
    launch_parser.add_argument("extra", nargs="*")
    launch_parser.set_defaults(func=launch)
    profile_parser = sub.add_parser("profile")
    profile_parser.add_argument("name", choices=("visual", "smoke"))
    profile_parser.set_defaults(func=profile)
    wait_parser = sub.add_parser("wait")
    wait_parser.add_argument("--timeout", type=int, default=480)
    wait_parser.add_argument("--minimum", type=int, default=45)
    wait_parser.add_argument("--quiet-seconds", type=int, default=15)
    wait_parser.add_argument("--capture", help="capture the ready frame before returning")
    wait_parser.add_argument("--session")
    wait_parser.add_argument(
        "--max-cpu",
        type=float,
        default=1000,
        help="aggregate process CPU percentage ceiling after logs quiesce",
    )
    wait_parser.set_defaults(func=wait_ready)
    screenshot_parser = sub.add_parser("screenshot")
    screenshot_parser.add_argument("name")
    screenshot_parser.add_argument("--session")
    screenshot_parser.set_defaults(func=screenshot)
    click_parser = sub.add_parser("click")
    click_parser.add_argument("x", type=float, help="horizontal normalized position")
    click_parser.add_argument("y", type=float, help="vertical normalized position")
    click_parser.add_argument(
        "--button", choices=("left", "middle", "right"), default="left"
    )
    click_parser.add_argument("--settle", type=float, default=2)
    click_parser.add_argument("--capture", help="capture this name after the click")
    click_parser.add_argument("--session")
    click_parser.set_defaults(func=click)
    drag_parser = sub.add_parser("drag")
    drag_parser.add_argument("start_x", type=float, help="starting horizontal normalized position")
    drag_parser.add_argument("start_y", type=float, help="starting vertical normalized position")
    drag_parser.add_argument("end_x", type=float, help="ending horizontal normalized position")
    drag_parser.add_argument("end_y", type=float, help="ending vertical normalized position")
    drag_parser.add_argument("--button", choices=("left", "middle", "right"), default="right")
    drag_parser.add_argument(
        "--hold",
        type=float,
        default=0.0,
        help="seconds to hold before motion; use >=0.3 for EU5 middle-camera rotation",
    )
    drag_parser.add_argument("--duration", type=float, default=1)
    drag_parser.add_argument("--settle", type=float, default=2)
    drag_parser.add_argument("--capture", help="capture this name after the drag")
    drag_parser.add_argument("--session")
    drag_parser.set_defaults(func=drag)
    move_parser = sub.add_parser("move")
    move_parser.add_argument("x", type=float, help="horizontal normalized position")
    move_parser.add_argument("y", type=float, help="vertical normalized position")
    move_parser.add_argument("--duration", type=float, default=0.2)
    move_parser.add_argument("--settle", type=float, default=2)
    move_parser.add_argument("--capture", help="capture this name after waiting")
    move_parser.add_argument("--session")
    move_parser.set_defaults(func=move)
    scroll_parser = sub.add_parser("scroll")
    scroll_parser.add_argument(
        "clicks", type=int, help="mouse-wheel detents; positive zooms in"
    )
    scroll_parser.add_argument("--x", type=float, default=0.5)
    scroll_parser.add_argument("--y", type=float, default=0.5)
    scroll_parser.add_argument("--duration", type=float, default=0.2)
    scroll_parser.add_argument("--settle", type=float, default=2)
    scroll_parser.add_argument(
        "--backend",
        choices=("post", "native", "pyautogui"),
        default="post",
        help="wheel injection route; direct window messages are deterministic",
    )
    scroll_parser.add_argument("--capture", help="capture this name after scrolling")
    scroll_parser.add_argument("--session")
    scroll_parser.set_defaults(func=scroll)
    hotkey_parser = sub.add_parser("hotkey")
    hotkey_parser.add_argument("keys", help="keys separated by '+', e.g. ctrl+s")
    hotkey_parser.add_argument("--settle", type=float, default=2)
    hotkey_parser.add_argument("--capture", help="capture this name after the hotkey")
    hotkey_parser.add_argument("--session")
    hotkey_parser.set_defaults(func=hotkey)
    terrain_map_parser = sub.add_parser("terrain-map")
    terrain_map_parser.add_argument("--settle", type=float, default=2)
    terrain_map_parser.add_argument("--capture", help="capture after selecting Terrain")
    terrain_map_parser.add_argument("--session")
    terrain_map_parser.set_defaults(func=terrain_map)
    console_parser = sub.add_parser("console")
    console_parser.add_argument("command")
    console_parser.add_argument("--settle", type=float, default=2)
    console_parser.add_argument("--already-open", action="store_true")
    console_parser.add_argument("--leave-open", action="store_true")
    console_parser.add_argument("--paste", action="store_true")
    console_parser.set_defaults(func=console)
    key_parser = sub.add_parser("key")
    key_parser.add_argument("code")
    key_parser.add_argument("--scan", action="store_true")
    key_parser.add_argument("--char", action="store_true")
    key_parser.add_argument("--settle", type=float, default=1)
    key_parser.set_defaults(func=key)
    focus_parser = sub.add_parser("focus-location")
    focus_parser.add_argument(
        "query",
        help="ASCII location name or distinctive prefix; first result is centered",
    )
    focus_parser.add_argument("--open-settle", type=float, default=1)
    focus_parser.add_argument("--search-settle", type=float, default=2)
    focus_parser.add_argument("--settle", type=float, default=4)
    focus_parser.add_argument("--capture", help="capture after centering")
    focus_parser.add_argument("--session")
    focus_parser.set_defaults(func=focus_location)
    goto_parser = sub.add_parser("goto-location")
    goto_parser.add_argument(
        "location",
        help="exact generated internal location key, e.g. me_land_4390",
    )
    goto_parser.add_argument("--settle", type=float, default=4)
    goto_parser.add_argument("--capture", help="capture after centering")
    goto_parser.add_argument("--session")
    goto_parser.set_defaults(func=goto_location)
    observer_parser = sub.add_parser("observer")
    observer_parser.add_argument(
        "--seconds", type=float, default=45, help="bounded playback interval"
    )
    observer_parser.add_argument(
        "--capture-interval", type=float, default=10, help="seconds between captures"
    )
    observer_parser.add_argument(
        "--status-interval", type=float, default=10, help="seconds between status lines"
    )
    observer_parser.add_argument(
        "--poll-interval", type=float, default=1, help="pause/process polling interval"
    )
    observer_parser.add_argument("--session", help="evidence session directory")
    observer_parser.add_argument(
        "--maximum-speed",
        action="store_true",
        help="start a fresh paused Observer session at the configured maximum-tick setting",
    )
    observer_parser.set_defaults(func=observer_run)
    resume_parser = sub.add_parser("resume-observer")
    resume_parser.add_argument("--session", help="evidence session directory")
    resume_parser.add_argument(
        "--visual-map",
        action="store_true",
        help="enable player-facing 3D terrain quality while resuming",
    )
    resume_parser.add_argument("--menu-timeout", type=int, default=240)
    resume_parser.add_argument("--menu-minimum", type=int, default=25)
    resume_parser.add_argument("--menu-quiet-seconds", type=int, default=15)
    resume_parser.add_argument("--menu-max-cpu", type=float, default=1000)
    resume_parser.add_argument(
        "--load-timeout",
        type=int,
        default=600,
        help="maximum seconds for EU5's logged MainMenu-to-Game transition",
    )
    resume_parser.add_argument(
        "--cache-settle",
        type=int,
        default=15,
        help="quiet seconds after the logged cached-data rebuild",
    )
    resume_parser.add_argument(
        "--live-timeout",
        type=int,
        default=60,
        help="seconds to wait for the live Observer pause banner",
    )
    resume_parser.add_argument("--ui-settle", type=float, default=2)
    resume_parser.add_argument(
        "--confirm-settle",
        type=float,
        default=5,
        help="seconds for the Continue confirmation dialog to become interactive",
    )
    resume_parser.add_argument(
        "--observer-enable-settle",
        type=float,
        default=10,
        help="seconds for the post-cache Observer start button to become interactive",
    )
    resume_parser.add_argument(
        "--country-selection-settle",
        type=float,
        default=15,
        help="seconds for a cache-complete country-selection map to accept input",
    )
    resume_parser.set_defaults(func=resume_observer)
    new_observer_parser = sub.add_parser("new-observer")
    new_observer_parser.add_argument("--session", help="evidence session directory")
    new_observer_parser.add_argument(
        "--visual-map",
        action="store_true",
        help="enable player-facing 3D terrain quality for fresh-map evidence",
    )
    new_observer_parser.add_argument(
        "--debug-mode",
        action="store_true",
        help="enable the console for bounded navigation probes; never use for gate evidence",
    )
    new_observer_parser.add_argument("--menu-timeout", type=int, default=240)
    new_observer_parser.add_argument("--menu-minimum", type=int, default=25)
    new_observer_parser.add_argument("--menu-quiet-seconds", type=int, default=15)
    new_observer_parser.add_argument("--menu-max-cpu", type=float, default=1000)
    new_observer_parser.add_argument(
        "--load-timeout",
        type=int,
        default=600,
        help="maximum seconds for EU5's logged New Game transition",
    )
    new_observer_parser.add_argument(
        "--transition-start-timeout",
        type=int,
        default=20,
        help="seconds to confirm each New Game click began MainMenu-to-Game",
    )
    new_observer_parser.add_argument(
        "--new-game-attempts",
        type=int,
        default=3,
        help="bounded New Game click attempts before declaring the UI route failed",
    )
    new_observer_parser.add_argument(
        "--cache-settle",
        type=int,
        default=15,
        help="quiet seconds after the logged cached-data rebuild",
    )
    new_observer_parser.add_argument("--live-timeout", type=int, default=60)
    new_observer_parser.add_argument("--ui-settle", type=float, default=2)
    new_observer_parser.add_argument("--observer-enable-settle", type=float, default=10)
    new_observer_parser.add_argument("--country-selection-settle", type=float, default=15)
    new_observer_parser.set_defaults(func=new_observer)
    start_observer_parser = sub.add_parser("start-observer")
    start_observer_parser.add_argument("--session", help="evidence session directory")
    start_observer_parser.add_argument("--live-timeout", type=int, default=60)
    start_observer_parser.add_argument("--ui-settle", type=float, default=2)
    start_observer_parser.add_argument("--observer-enable-settle", type=float, default=10)
    start_observer_parser.add_argument("--country-selection-settle", type=float, default=0)
    start_observer_parser.set_defaults(func=start_observer)
    recover_parser = sub.add_parser("observer-recover")
    recover_parser.add_argument(
        "--seconds", type=float, default=600, help="total live-Observer monitoring interval"
    )
    recover_parser.add_argument("--max-restarts", type=int, default=8)
    recover_parser.add_argument("--capture-interval", type=float, default=10)
    recover_parser.add_argument("--status-interval", type=float, default=10)
    recover_parser.add_argument("--poll-interval", type=float, default=1)
    recover_parser.add_argument("--session", help="evidence session directory")
    recover_parser.add_argument(
        "--visual-map",
        action="store_true",
        help="enable player-facing 3D terrain quality after every recovery",
    )
    recover_parser.add_argument(
        "--maximum-speed",
        action="store_true",
        help="use the configured maximum-tick setting after each autosave resume",
    )
    recover_parser.add_argument("--menu-timeout", type=int, default=240)
    recover_parser.add_argument("--menu-minimum", type=int, default=25)
    recover_parser.add_argument("--menu-quiet-seconds", type=int, default=15)
    recover_parser.add_argument("--menu-max-cpu", type=float, default=1000)
    recover_parser.add_argument("--load-timeout", type=int, default=600)
    recover_parser.add_argument("--cache-settle", type=int, default=15)
    recover_parser.add_argument("--live-timeout", type=int, default=60)
    recover_parser.add_argument("--ui-settle", type=float, default=2)
    recover_parser.add_argument("--confirm-settle", type=float, default=5)
    recover_parser.add_argument("--observer-enable-settle", type=float, default=10)
    recover_parser.add_argument("--country-selection-settle", type=float, default=15)
    recover_parser.set_defaults(func=observer_recover)
    stop_parser = sub.add_parser("stop")
    stop_parser.add_argument("--timeout", type=int, default=10)
    stop_parser.set_defaults(func=stop)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
