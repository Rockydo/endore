# Linux recovery — 2026-09-09

The migrated governing plan was found at
`/mnt/data/ai/Games/Modding/EU5/endore_plan/ENDORE_MASTER_PLAN.md` and read fully. The recovered
repository's plan includes the later advances directive; it remains authoritative.
Both ANTIQVITAS governing files were read before adapting the runtime.

Full Git history and LFS assets were recovered from `Rockydo/endore` into
`/mnt/data/ai/Games/Modding/EU5/endore`, starting from main `e408a35`. The older `origin/wip/current`
was retained. No migrated mod working directory was found in the searched local
workspace or read-only external transfer disk. Thus unpushed Windows changes, if
any existed, have not been recovered. The reference conversion is a separate full
clone at `/mnt/data/ai/Games/Modding/EU5/antiqvitas`; treat it as read-only.

Current paths replace the historical G: layout under the plan's installed-evidence
precedence rule and the owner's explicit Linux migration instruction:

- Workspace: `/mnt/data/ai`.
- Installed game: `/mnt/data/ai/Games/SteamLibrary/steamapps/common/Europa Universalis V`.
- Isolated user data: `/mnt/data/ai/Games/Modding/EU5/endore_user_data`.
- Isolated Proton prefix: `/mnt/data/ai/Games/Modding/EU5/endore_runtime/proton`.
- Runtime state: `/mnt/data/ai/Games/Modding/EU5/endore_runtime/state`.
- Shared EU5 lease: `/home/alvinh/ai/eu5_runtime/slot`.

Steam completed installation of build 24187685, the same build used by the
recovered mod. It runs with Proton Experimental 11.0-20260903c. Never modify the
installed game. Private prefix drive R: maps to its root; U: maps to the isolated
user directory. Launch `R:\binaries\eu5.exe --user_dir=U:/`; use `U:/mod/endore/`
in playsets. Long Unix-derived Wine paths exceeded EU5's 250-character texture
limit. Short mappings remove that error without modifying or duplicating retail
assets. The Linux PID is named MainThread; identify its mapped executable and
creation time, not its display name or Proton wrapper PID.

Xwayland screenshots read the leased PID's client drawable. Client coordinates
are 1920×1080, excluding the KWin title bar. Window-directed xdotool mouse input
and Space successfully enter Observer play and advance the date. Generic XTest
pointer input was ineffective. The debug console now opens with F6, with the
conflicting Military Tab binding explicitly cleared. Its fixed toolbox headings
are OCR-verified before typing. KDE's clipboard bridge preserves command braces
on the AZERTY desktop and restores the previous clipboard in memory afterward.
Country switching and source-bound camera transforms execute in the actual game.

Evidence in `docs/screens/20260909_linux_migration/` includes actual country
selection at TA 3018.1.1, the Observer confirmation, live paused Observer, and
play advancing through 7 January 3018. These are migration probes, not M2
acceptance. The subsequent paired smoke and deterministic validation passed.
The sole live error line after the short-path launch was the existing AudioArena
allocation diagnostic; long-path texture failures must never be accepted into
a baseline.

Raster recovery found two elevation-control pixels differing across platforms
despite matching pinned Pillow/numpy versions. Authored geometry and every other
control raster matched. Historical JSON hashes also included Windows CRLF bytes.
The exact audited source hashes are checked with their historical newline
convention; the generated chain was rebuilt on Linux without loosening its
byte-for-byte validation. Preserve the recovered commit as the comparison base.

Current milestone remains reopened M2. Existing provisional realm/population
content is recovered work; do not use it to skip the physical-map acceptance gate.

To recreate the environment, run `python tools/bootstrap_linux.py` from the repo.
Host tools are uv, make, ImageMagick, xdotool, Tesseract and KDE's qdbus6/Klipper.
Python 3.12.14 and the requirements file pin the Python stack. The
initial Linux raster rebuild used ImageMagick 7.1.2-30 Q16-HDRI. DDS encoders can
change compressed bytes between versions; validation continues to reject drift.
The bootstrap installs maintained python-xlib last because PyAutoGUI's obsolete
python3-xlib dependency otherwise overwrites the same import namespace.

The complete Linux rebuild passed all seven `make validate` stages on 2026-09-09.
Fresh paired `make smoke` also passed with zero new normalized error lines;
three historical baseline line types were absent. Smoke fingerprint:
`e1b89ca0891a2a80f4c9c39e8b582f2e75a33a29c7ca585b6d63754afa8f4091`.
Logs are retained in the sibling `endore-migration` recovery directory.

The fresh automated `20260909_linux_deep_v2` run entered Observer and completed
45 seconds of maximum-speed play with five captures and no error-log growth.
Captures show date advancement through 23 January; the final paused state is
28 January. This is a short runtime proof, not the required 150-year stability run.

On 10 September, all seven validation stages passed again. Fresh debug launches
then stalled at an entirely black client before game initialization. Both the
NVIDIA and explicitly selected AMD integrated GPU attempts failed; foregrounding
the window did not help. NVIDIA memory pressure was observed, but is not a proven
cause. No global GPU settings or unrelated workloads were changed.

The installed Proton `toolmanifest.vdf` declares runtime dependency app 4183110
(Steam Linux Runtime 4). Launching through that runtime's `run -- proton run`
cleared the pre-render stall and entered fresh live Observer in the same prefix.
The toolchain now resolves this dependency from Steam's installed manifests and
requires it for Linux launches. Pressure Vessel and shader caches stay under
`endore_runtime`. Direct Proton execution is no longer the supported launch path.
The repeated paired smoke passed on 10 September through the permanent runtime
implementation: both vanilla and ENDÓRË reached the rendered menu, zero new
normalized errors, and three historical baseline types absent. The fingerprint
still matches the generated Linux tree exactly. Log: the sibling recovery
directory's `smoke-steam-runtime-02.log`.
The live console camera proof and eight-detent
Old Forest canopy captures are under `docs/screens/20260910_steam_runtime/`.
The native Terrain slot is selected only after its tooltip is OCR-verified.
Camera parking now avoids the viewport edges, which otherwise caused unattended
edge scrolling after a correctly centered capture.

The initial `test_log` probe produced a console echo but no structured engine
assertion: installed `log_settings_live.json` has an empty sink list for `tests`.
Visual-map launches now merge the recovered `config/m1_test_log_settings.json`
into a private copy of the installed defaults and pass the supported
`--log-settings` option. All existing diagnostic sinks remain intact; the retail
files are unchanged. The fresh two-theatre run emitted the exact structured
`me_m2_map_runtime_pass_20260910_linux_camera_logging_v2` assertion in year 3018,
after its camera captures and 15 seconds of Observer playback.
The atlas collector now requires the exact `[TEST_NAME]`,
`[CUSTOM_MESSAGE]` and `[DATE]` record; a regression test rejects echoes and stale
session markers. The earlier exploratory session contains failed commands and
is preserved separately. The successful fresh debug calibration has one input
context diagnostic besides AudioArena; it is not non-debug deep-log acceptance.
Its durable evidence is in `docs/migration/linux_20260910/`. A fresh non-debug
45-second maximum-speed playtest passed with five captures and no unexpected
errors; the only error-log entry was the established AudioArena diagnostic. M2 itself remains open, including the observed
Earth-formable quarantine leak and full physical-map review.
