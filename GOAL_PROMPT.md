/goal Build **ENDÓRË** — a complete, release-quality total conversion of Europa Universalis V to
Middle-earth on the eve of the War of the Ring (start date TA 3018.1.1).

**Your governing plan is `G:\AI\endore_plan\ENDORE_MASTER_PLAN.md`. Read it fully before
doing anything, re-read it at every session start, and follow it — mission, prime
directives, milestones M0–M12, and the do-not list. Where installed-game evidence
contradicts the plan, the plan's own precedence rule (its header) applies.**

**Priority zero, before any other content work:** after the minimum M0 bootstrap (repo at
`G:\EUV mods\endore`, master plan copied to `docs/ENDORE_MASTER_PLAN.md`, GitHub remote
`Rockydo/endore`, toolchain ported from the reference conversion at `G:\antiqvitas` — read
its `AGENTS.md` and `docs/ANTIQVITAS_MASTER_PLAN.md` first; it solved autonomy on this
exact machine), drive straight to milestone **M1 "Proof of Arda"**: a rough,
crude-is-fine world map in the recognizable shape of Middle-earth, loaded in the actual
game and confirmed by smoke test + map-screen screenshots + one in-game test. No factions,
mechanics, art, or lore content before that gate is green — it is the go/no-go for the
whole project.

Standing orders, non-negotiable:
- Fully autonomous: no user input exists. Automate launcher, game, console, playtests via
  the ported gamedriver. Blocked twice → `BLOCKERS.md` → next task. Never idle, never ask.
- Everything lives on `G:\` (game is at `G:\SteamLibrary\...\Europa Universalis V`,
  read-only). Never write to C:.
- Work in large coherent batches. `make validate` before every commit; `make smoke`
  (real game launch, zero new error.log lines) before every content commit; deep in-game
  verification at milestone gates only. Never commit red; never commit tiny; push after
  every commit.
- Every generated image attaches real vanilla EU5 assets as style references; icons are
  generated 4-per-sheet then split and QA'd per the plan's Part 15. No new audio.
- Zero anachronisms survive to release (plan Appendix A is lint-enforced).
- Lore accuracy per the plan's canon rules; log every judgement call in
  `docs/ASSUMPTIONS.md`/`DECISIONS.md`; keep `docs/PROGRESS.md` and `docs/TODO.md` current
  so any future session can resume cold.

Definition of done: milestone M12's gate — v0.1.0 tagged and released on GitHub, playable
from any of ~38 first-class realms on a hand-built Middle-earth map, 150+ years stable,
canon-plausible War of the Ring, fully bespoke text and 2D art. Work until it is met.

IMPORTANT NOTE FOR THE IMAGE GENERATION : GPT IMAGES 2 IS CAPABLE OF HANDLING A LOT OF DETAIL. INSTEAD OF GENERATING IMAGES ONE BY ONE, YOU WILL GENERATE 4 DIFFERENT ICONS WITHIN A SINGLE IMAGE EACH TIME AND THEN SPLIT THESE INTO INDIVIDUAL FILES WITH LOCAL TOOLS
PLEASE MAKE SURE THE IMAGES DON'T LOOK GENERIC, DON'T HAVE A CHEAP YELLOW FILTER OVER THEM. REALLY PASS REAL ASSETS OF VANILLA EUV TO EACH IMAGE GENERATION REQUEST AS A STYLE REFERENCE SO IT GETS IT RIGHT AND MAKES BEAUTIFUL NON GENERIC HIGHLY AUTHENTIC THINGS
IT IS CRITICAL TO REALLY PASS ACTUAL PRECISE REFERENCES OF REAL EUV ASSETS TO THE IMAGE GENERATOR OR ELSE THE STYLE IS JUST TOO DIFFERENT AN IMMERSION BREAKING. REALLY FOCUS ON THE VISUAL STYLE
PLEASE HEAVILY REFERE TO PETER JACKSON'S TRILOGY FOR THE


