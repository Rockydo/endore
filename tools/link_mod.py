#!/usr/bin/env python3
"""Link ENDÓRË into its isolated Linux runtime without changing Steam files."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    if os.name == "nt":
        return subprocess.call(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                                "-File", str(ROOT / "tools/link_mod.ps1")])
    path = ROOT / "config/local_paths.json"
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))
    user = Path(cfg["candidate_relocated_user_dir"])
    link = user / "mod/endore"
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.exists():
        if link.resolve() != ROOT:
            raise RuntimeError(f"Refusing to replace unrelated mod path: {link}")
    else:
        link.symlink_to(ROOT, target_is_directory=True)
    cfg.update(user_dir=str(user), mod_dir=str(link),
               mod_visibility="user_dir_relocation+symlink", user_dir_ascii_safe=str(user).isascii())
    path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    print(f"ENDÓRË: {link} -> {ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
