#!/usr/bin/env python3
"""Prove the Gondor/Hindustan regression is blocked in a fresh live game."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from capture_m2_theatres import deep_log_unexpected_lines
from eu5_slot import game_visible_fingerprint

ROOT = Path(__file__).resolve().parents[1]
TEST_NAME = "me_m2_formable_quarantine"
DEBUG_INPUT_DIAGNOSTIC = "[pdxinput_context.cpp:2896]: Could not push the provided stack context. ID: 0"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", default=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_formables"))
    parser.add_argument("--seconds", type=float, default=120)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_]+", args.session) or args.seconds <= 0:
        parser.error("session must be an identifier and playback seconds must be positive")
    target = ROOT / "docs/screens" / args.session
    target.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((ROOT / "config/local_paths.json").read_text())
    logs = Path(cfg["user_dir"]) / "logs"
    fingerprint = game_visible_fingerprint(ROOT)

    def driver(*parts):
        return subprocess.run([sys.executable, str(ROOT / "tools/gamedriver.py"), *parts], cwd=ROOT).returncode

    result = driver("new-observer", "--debug-mode", "--visual-map", "--session", args.session)
    if result:
        return result
    report = {"session": args.session, "tree_fingerprint": fingerprint, "assertions": []}
    try:
        if driver("goto-location", "minas_tirith", "--settle", "3"):
            return 1
        for phase in ("before", "after"):
            if phase == "after":
                result = driver("observer", "--seconds", str(args.seconds), "--maximum-speed",
                                "--capture-interval", "30", "--session", args.session)
                if result:
                    return result
            marker = f"{args.session}_{phase}_pass"
            failure = f"{args.session}_{phase}_FAIL"
            command = (
                "effect if = { limit = { country_exists = c:GON "
                "NOT = { country_exists = c:HIN } c:GON = { "
                "NOT = { can_form = formable_country:HIN_f } } } "
                f"test_log = {{ name = {TEST_NAME} text = {marker} }} }} "
                f"else = {{ test_log = {{ name = {TEST_NAME} text = {failure} }} }}"
            )
            result = driver("console", command, "--paste", "--settle", "3")
            if result:
                return result
            records = (logs / "tests.log").read_text(encoding="utf-8-sig")
            expected = f"[TEST_NAME][{TEST_NAME}][CUSTOM_MESSAGE][{marker}][DATE]["
            matching = [line for line in records.splitlines() if line.startswith(expected)]
            if len(matching) != 1 or f"[CUSTOM_MESSAGE][{failure}]" in records:
                print(f"FAIL: engine did not prove Gondor cannot form Hindustan ({phase})", flush=True)
                return 1
            report["assertions"].extend(matching)
            if driver("screenshot", f"{phase}_assertion", "--session", args.session):
                return 1
        unexpected = deep_log_unexpected_lines()
        report["debug_input_diagnostics"] = [line for line in unexpected if line == DEBUG_INPUT_DIAGNOSTIC]
        report["unexpected_errors"] = [line for line in unexpected if line != DEBUG_INPUT_DIAGNOSTIC]
        report["final_tree_fingerprint"] = game_visible_fingerprint(ROOT)
        report["passed"] = not report["unexpected_errors"] and report["final_tree_fingerprint"] == fingerprint
        print(json.dumps(report, indent=2), flush=True)
        return 0 if report["passed"] else 1
    finally:
        for name in ("tests.log", "error.log"):
            if (logs / name).exists():
                shutil.copy2(logs / name, target / (name.removesuffix(".log") + ".txt"))
        (target / "formable_proof.json").write_text(json.dumps(report, indent=2) + "\n")
        driver("stop")


if __name__ == "__main__":
    raise SystemExit(main())
