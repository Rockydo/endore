# Decisions

## 2026-08-05 - Bind M2 camera evidence to generated control coordinates

The native Finder is a repeated fail-closed route, while console text without `-debug_mode`
can appear to succeed without opening a console at all. Use only a bounded debug navigation
calibration for source-bound cameras: require visible console chrome, resolve the generated
internal key in `docs/world/derived/location_index.csv`, then emit the installed
`Camera.SetTransform` ABI. The renderer uses four world units per control pixel and inverts
the 2048-pixel control Y axis; the first visual calibration caught that inversion before
any M2 evidence was accepted.

This route proves where a screenshot is centered, not that debug rendering substitutes for
release acceptance. Keep the M2 non-debug deep-log/smoke gates separate, retain the
measured-transition check, and do not re-enable Finder as a fallback.

## 2026-08-05 - Pin physical source places without turning them into settlements

The prior landmark resolver preserves source controls but can legitimately choose the
nearest generated cell, which is too imprecise for a small named feature when no seed falls
at the direct source point. Generalize the existing Buckland slot-preserving mechanism into
an inactive geographic-anchor layer. It replaces only a reviewed generic slot at the exact
Arda Maps point, keeps every surviving location key and seed fixed, and feeds the complete
named-place owner ledger without granting an active-settlement claim.

Apply the mechanism to the Slag-hills, Haudh in Gwanûr, and the Forsaken Inn: three separated
source witnesses at the Morannon approach, southern Gondor, and east of Bree. The Doors of
Durin remains a source-pinned impassable gate/relief control because its exact pixel is
mountain terrain; do not falsify it as a passable political cell. Do not use this mechanism
for aliases or uncertain points, and do not use a named marker to redraw a broad political
boundary.

## 2026-08-05 - Keep Eregion empty and the Angle north of its documented low ridge

The first Eregion hierarchy batch correctly separated the former Elven land from broad
Enedwaith, but its conservative northern join still admitted the exact Ranger seat at the
Angle, and its Moria eligibility retained ten generated land cells west of the mountain
cliffs. That contradicts the source relationship rather than merely making a rough border:
Eregion's northern boundary is a low ridge south of Rivendell, while the Angle is a distinct
North Arnor refuge; Eregion's eastern boundary is the western cliff of Moria's West-gate.

Tighten only the northern UI join between the Angle and Hollin, preserving the direct Hollin
Ridge witness. Make all land classified as Eregion deliberate wilderness at TA 3018, and
limit Moria to the Anduin-side mountain interior. The Doors, Gate-stream, and exterior
Eregion road are access geography, not evidence that the orc-hold administers Eregion.
No new polity, terrain, river, forest, coast, or location is created by this ruling.

## 2026-08-04 - Keep source-pinned Warg Hill outside the Moria claim

ArdaCraft places Warg Hill in Eregion close to, but outside, Moria's West-gate; *The
Lord of the Rings*, Book II, Chapter 4 makes it the Fellowship's exposed hilltop after
leaving the gate area. The earlier nearest-seat allocator absorbed its exact generated
cell (`me_land_2010`) into the compact Moria realm. That is not sufficient evidence of
TA 3018 territorial administration beyond Moria itself.

Bind the exact direct ArdaCraft point at `0.479405, 0.318111` as Warg Hill and mark its
single resolved Eregion cell deliberate wilderness. Do not infer an Eregion realm, move
the West-gate, alter Moria's hold, or redraw a broader boundary. Moria remains a single
compact component; this correction removes the source-demonstrated exterior overreach.

## 2026-08-04 - Restore Eregion as a source-bounded Eriador region

The M2 hierarchy had no Eregion region, despite the project already carrying direct
controls for Hollin Ridge, Ost-in-Edhil, Warg Hill, the Glanduin, the Sirannon, and the
Doors of Durin. Its broad classifier therefore labelled the land inconsistently as North
Arnor or Enedwaith. This is a map-fidelity defect, not a reason to create a surviving
Eregion polity.

Create a compact `me_eregion_region` in Eriador. Bind its south edge to the source Glanduin
with one control-cell centroid tolerance; keep its eastern edge immediately west of Moria,
and use conservative joins for Tolkien's described northern foothills and western extent.
Moria remains eligible only for its existing immediate source-reviewed approach cells;
Warg Hill, Hollin Ridge, and Ost-in-Edhil remain explicitly wild. The empty-region people
fallback is Sindar/Valar worship solely for static map-mode consistency, never evidence of
a living TA 3018 Elven state.

## 2026-08-04 - Add only source-resolvable regional orientation markers

Lock Frecasburg, Sarn Gebir, the Falls of Nimrodel, and Cormallen to direct Ardacraft
markers after confirming that each has a nearby unreserved generated land cell already on
its correct TA 3018 political side. Keep Parth Galen and Dimrill Dale as aliases: their
first available cells are more than 0.011 normalized units away after existing canonical
landmarks reserve the immediate geography. This improves readable precision without
displacing an established feature or fabricating a border.

## 2026-08-04 - Restore the three eastern villages to Bree-land

Archet, Combe, and Staddle are the three explicitly named companion villages of Bree in
*The Lord of the Rings*, Book I, Chapter 9. Their direct Ardacraft markers fall just east
of the existing settlement anchor and had resolved as wild North Arnor cells. Assign only
those exact three cells to Bree-land and lock their marker provenance. The hierarchy region
remains geographic; no arbitrary eastward political border is drawn.

## 2026-08-04 - Let indexed rivers be the sole river surface

Remove ENDÓRË's terrain-cache channel-6 copy of the native river graph. Although v124
mapped that duplicate mask to a dry installed material, the cache samples it at a different
virtual resolution and direct review still identified it as a painted blue/tiled shoulder
beside a thin spline. `map_data/rivers.png` is now the exclusive water and width authority;
normal source terrain remains below it, and source lakes keep their separate channel-4
material treatment. Retain the installed palette and the Great River's index-15 contract.
See `docs/m2/V129_INDEXED_RIVER_SURFACE_ISOLATION.md`.

## 2026-08-04 - Add only map-scale source points as new named locations

Use the exact Arda Maps point transformation to add nine missing, well-separated named
landmarks. The new rows improve practical map orientation in Eriador, Rohan, Gondor,
Mordor, and the Lonely Mountain theatre while leaving all physical geometry and broad
political claims untouched. Closely packed source points remain aliases of their existing
exact EU5 locations instead of being forced into a misleading neighbouring cell. The
cartography audit freezes every new coordinate and source point type.

Bombadil's House remains an exact source reference but not a separate generated cell: the
local tessellation resolves it into the Brandywine frontier and a discrete ownership cell
would create a false Breeland fragment. Ravenhill and its immediately adjacent southern
spur are instead bounded by the source-pinned compact Erebor contour; this preserves the
Lonely Mountain holding and prevents a false one-cell Dale enclave.

## 2026-08-04 - Make the full political review fail closed without inventing borders

Bind six source-led political review envelopes to the generated ownership model: the Gap
of Rohan, Lothlórien/Moria, Dale/Lonely Mountain, Mordor/Ithilien, East/South, and the
represented Far Harad fringe. Each envelope permits only reviewed owners, requires local
polities that the TA 3018 map actually represents, and requires named landmark witnesses
to remain within its documented source scope. These envelopes are validation-only: they
cannot allocate a cell, expand a country, or convert uncertain wilderness into a tidy
colour block. Claim polygons and exact landmark contracts remain the only allocation
authority. See `docs/m2/V128_FRONTIER_THEATRE_AUDIT.md`.

## 2026-08-04 - Add source-pinned frontier names before redrawing a border

Use exact ArdaCraft markers to improve the map's political readability where a named
crossing, ridge, or frontier gives a stronger control signal than an invented smooth
border. The seven v127 records name and lock their exact cells only; Hollin Ridge is
corrected to wild abandoned Eregion, while the other six confirm already plausible
controls. Do not extrapolate either side of the East Wall, Old Ford, Redhorn Pass, or Ford
of Bruinen from its individual point. See `docs/m2/V127_FRONTIER_GAZETTEER_AND_CONTROL.md`.

## 2026-08-04 - Audit every named landmark as a political control witness

Replace the hand-maintained subset of frontier ownership rules with a complete 89-row
source ledger. Each named site gets one exact TA 3018 disposition: occupied realm,
abandoned/independent wilderness, or an explicitly selected side of a shared frontier.
The ledger changes only five incorrect cells: Argonath, Amon Hen, and Amon Lhaw to Gondor;
Mindolluin to Gondor; and deserted Edhellond to wild land. It is a point-control audit,
not a licence for broad border fills; the normal source-zone/claim checks remain in force.
See `docs/m2/V126_COMPLETE_LANDMARK_CONTROL_AUDIT.md`.

## 2026-08-04 - Separate Mordor's guarded gateworks from a frozen lowland envelope

Keep the source-derived Mordor enclosure as the ordinary political boundary, but do not
let its passable-lowland reduction turn canonically occupied gate geography into a wild
gap. `Cirith Gorgor` is the guarded Haunted Pass at the Black Gate (LOTR, Book IV,
Chapter 3), and `Morgai` is the inner ridge within Mordor on Frodo and Sam's route
(LOTR, Book IV, Chapter 8). Both become exact Mordor witnesses through a two-entry,
source-cited exception table. It permits neither a new polygon nor a neighbouring claim.

Conversely, Methedras is the mountain above Nan Curunir rather than an inhabited Isengard
holding (LOTR, Book III, Chapter 9), so its exact landmark returns to wild mountain land.
See `docs/m2/V125_NAMED_GATE_AND_RIDGE_CONTROL_AUDIT.md`.

## 2026-08-04 - Let the native river renderer own water, not terrain channel 6

The owner's close-zoom report correctly identifies the residual failure: an exact
indexed-raster footprint can still look like painted water when channel 6 resolves to the
custom still-water material. The installed EU5 material registry labels channel 6 as
`Rivers/Lakes`, but its ordinary land biomes resolve that channel to dry ground treatments
such as `grass_scatter_dark_variation_01`; the separate one-pixel indexed `rivers.png`
graph supplies the rendered water and its `NRivers` width class.

Retain the graph, the source axes, the Great River's widest-class contract, and the subtle
source-aligned height incision. Remap ENDÓRË channel 6 to that vanilla dry-bank material
and enforce it in the material generator. Small source ponds continue to use the dedicated
still-water channel 4; they are not rivers. This is a rendering responsibility fix, not a
change to canon, coastlines, hydrology, or location ownership. See
`docs/m2/V124_NATIVE_RIVER_SURFACE_FIX.md`.

## 2026-08-04 - Make every active named settlement a control witness

Treat each non-ruined record in the source-controlled settlement ledger as evidence of
its stated TA 3018 realm. The M3 check now derives its required tag from the ledger's
realm hint and reports it in the ownership audit; Dol Amroth retains its separately
authored starting realm. Exclude Annúminas, Fornost, and Amon Sûl because the ledger
explicitly classifies them as ruins and their wild status is intentional. This protects
named sites without turning nearby unlabelled land into a political claim. See
`docs/m2/V123_ACTIVE_SETTLEMENT_CONTROL_AUDIT.md`.

## 2026-08-04 - Bind the Fords of Isen to Rohan at the start date

The Fords are a named Westfold strongpoint of Rohan in TA 3018; Saruman's 3019 attacks
are not grounds to pre-assign them to Isengard. Replace the old negative-only Isengard
exclusion with a positive Rohan witness. Lock Helm's Deep, Edoras, and Dunharrow in the
same compact review because each is a named Rohirric anchor of the frontier theatre.
These four witnesses do not infer a surveyed Rohan-Dunland border or authorize any
ownership change beyond their exact existing locations. See
`docs/m2/V122_ROHAN_DUNLAND_FRONTIER_AUDIT.md`.

## 2026-08-04 - Treat canon-clear named sites as exact control witnesses

Lock a named site only where the ownership is explicit in the text or unambiguous from
the named realm context, and only after the normal allocator already resolves it to that
same owner. The v121 witnesses cover Wellinghall and Beorn's Hall; Cerin Amroth and the
northern Mountains of Mirkwood; the interior of Mordor; Gondor's southern fiefs and
beacon chain; and Rohan's named White Mountains sites. They are site-level regression
controls, not a cadastral survey: no surrounding location, frontier, settlement, or
population is inferred from one witness. Each continues to require its accepted source
zone, polygon, or side-envelope proof. See `docs/m2/V121_CANONICAL_SITE_CONTROL_AUDIT.md`.

## 2026-08-04 — Keep the Eagles' Eyrie politically and demographically empty

Treat the source-exact Eagles' Eyrie as an independent wild landmark at TA 3018, not a
Beorning outpost. Its occupants are Eagles, so exclude it from the mortal M5 population
allocator just as canonical ruins are excluded. Bind the rule to the `eagles_eyrie` M3
reference, `landmark` rank, and `WILD` owner; a future political or gazetteer change must
therefore fail validation rather than silently recreating a generic human hamlet.

## 2026-08-04 — Prove Finder camera moves before accepting map evidence

The installed UI exposes Finder through a clickable right-panel control. The previously
used F11 route can return without opening it in the active Observer viewport, so a tool
message alone is not evidence of focus. The real Finder menu and lateral view have now
been measured, but its edit box rejected both direct typing and clipboard paste in a
fresh Observer session. Keep the corrected click geometry and query readback capture,
then compare a UI-safe central-map crop before and after selection; reject the capture if
the query is absent or its measured camera delta is below the committed threshold. Do not
make source-location claims from this navigation path until a materially different input
route is proven.

## 2026-08-04 — Distinguish strategic overlay from close physical rendering

Treat a flat-looking far-zoom political overview as evidence only of the strategic map
overlay, never as evidence that physical terrain has failed to load. The dedicated
ENDÓRË visual profile enables 3D terrain and triplanar material projection; v115 confirms
that close zoom renders physical ground, vegetation, and relief. Keep feature-level
acceptance bound to source-targeted close cameras, not this generic renderer probe.

## 2026-08-04 — Promote exact source points as names, not new states

When a named point in the hash-pinned Arda Maps Third Age topology resolves to a unique,
passable unreserved ENDÓRË land location, it may replace that generated location's
generic regional name. This is a gazetteer/readability improvement only: it cannot move
the mesh, alter a physical control, create a political claim, or imply a population.

Assign `village` only where the source identifies a named settlement, preserve an
attested abandoned site as `ruin`, and use `landmark` for geographic, military, mountain,
or ceremonial sites. Therefore Framsburg remains empty in the starting census; the seven
Gondor beacons, peaks, passes, and sites such as Cerin Amroth receive names without
invented settlement weight or sovereignty.

## 2026-08-04 — Preserve source boundaries; do not invent political maps

The direct 2026-08-04 upstream re-audit confirms that the local Arda Maps Third Age
topology and every consumed ArdaCraft V2/V3 control are exact byte matches. Treat this
as a freeze on physical controls unless a future source revision is deliberately adopted
and re-audited. These geographic sources do not supply a comprehensive TA 3018 sovereignty
map, so their blank spaces cannot authorize speculative political expansion. Preserve
wildland buffers unless a canonical strategic anchor or specific physical frontier supports
an ownership correction.

## 2026-08-04 — Correct political map by named frontier witnesses

Use the source-pinned gazetteer to repair only exact TA 3018 control mistakes which have
an explicit textual basis. The v118 review moves Frogmorton, Stock, Haysend, and Nardol
to their evidenced owners, and removes Bree-land's spurious claim on the Old Forest.
Cirith Gorgor and Shelob's Lair stay wild because their exact pass cells are outside the
frozen Mordor enclosure, even though the surrounding gate/fortress cells are
Mordor-controlled. This does not turn geographic maps into a speculative global
sovereignty layer: empty Ithilien and other uncertain frontiers remain wild.
See `docs/m2/V118_POLITICAL_FRONTIER_WITNESSES.md`.

## 2026-08-04 — Freeze generic names across political corrections

`docs/world/control/m3_name_lock.csv` records the complete last-committed gazetteer before
the first named-frontier reassignment. Generic location names must read from that ledger;
canonical anchors and newly named landmarks may still override their own entries. This
prevents a five-cell ownership correction from shifting thousands of unrelated generated
names and keeps source-bound camera evidence stable. The one-time bootstrap refuses to
overwrite an existing lock.

## 2026-08-04 — Erebor evidence framing

Preserve Erebor as the compact isolated source-pinned summit at its exact Ardacraft
coordinate rather than enlarging it to compensate for a settlement/army overlay in a
political camera. A fresh maximum-close physical frame focused on exact canonical Dale
shows the actual cone north of its marker. The capture validator may accept one exact
canonical Finder result amid prefix matches, but remains strict for prefix-only queries.
This is an evidence-tooling correction, not an authorization to change relief controls.

## 2026-07-29 — M5 census slice and road-source contract

Treat the authored nine-route ledger and its 302 adjacent land edges as source data, not
as permission to install a runtime road graph. EU5 requires a matching Arda-native strip
inside `spline_network.splnet` for every starting road edge. The two bounded map-editor
attempts could not produce that binary, and the installed Earth cache may not survive.
Therefore M5 emits an explicitly empty `road_network` while continuing to validate every
route waypoint and edge. Markets, settlements, development, census, raw materials, town
setups, and provisional pre-M7 armies remain independently shippable.

The M5 demographic total is 9.029 million for the represented map extent. This is a
gameplay census, not an assertion that Tolkien supplied numerical totals. Installed
culture presences remain parser ABI only and are excluded from all authored totals.

## 2026-07-29 — Physical-map gate precedence

Treat political-shape screenshots as insufficient evidence for any custom-map milestone.
M1/M2 is green only when the same authored coordinates agree across the political raster,
16-bit height source, complete virtual terrain cache, and close physical renderer. The
owner's close-zoom report superseded the earlier gate immediately; unfinished M3 realm
work was isolated until the physical world was corrected.

Use the installed raw-height waterline as an enforced generator contract. Keep every
authored water sample below it and every ordinary land sample safely above it after river
incision. Own the complete terrain cache and suppress every installed Earth-authored
generated/static transform definition through deterministic exact-file overlays.

## 2026-07-29 — Later generated-art reference direction

For every later generated bitmap family, use precise real EU5 assets as the primary style
and format references and actual images from Peter Jackson's three *Lord of the Rings*
films as additional art-direction references. Film material guides mood, production
design, costume, landscape, and lighting only; Tolkien canon remains authoritative for
content. Reference images stay in a gitignored G:-drive cache and are not redistributed.
Icons are generated four distinct designs per sheet, split locally, and individually QA'd.

## 2026-07-29 — M3 political contract

Ship 38 first-class realm tags in the first political partition. Fold Minas Morgul into
Mordor as a fortress-location rather than a separate country; use the plan's micro-tag
allowance for Qarsad of Harad and a third Rhûnic confederation so the sparse South and
East have playable texture.

Political ownership is generated only for passable-land locations. Sea zones, lakes, and
impassable mountains are always unowned, and selected desolations remain deliberately
wild. The M3 validator projects the exact realm lookup onto the authored elevation control
and fails if any owned pixel lies at or below the installed waterline, if any non-land
location receives an owner, or if a capital snaps materially away from its authored seat.
This makes the owner's reported “labels/colors in the ocean” failure mechanically
non-regressible.

Keep the installed monarchy, culture, faith, and demographic registries only as
parser-safe technical bridges. M4 replaces culture and faith, M5 replaces the census, and
M6 replaces government titles and rulers; none of those visible placeholders is accepted
as final Middle-earth content.

## 2026-07-29 — M2 deep-load quarantine

Keep the M2 inherited-content quarantine exact, generated, and milestone-scoped. The
production world retains one installed technical country only to satisfy the setup
contract. Installed cultures and religions receive a tiny technical census so their
retained registries validate; Earth country setup, unsafe hardcoded on-actions, flag
predicates, historical schedules, and unreferenced Earth-only static modifiers are
neutralized by deterministic exact-file overlays.

Guard retail building `market` scopes during the neutral world's first tick and disable
Earth dynasty comparisons where the corresponding historical database is deliberately
absent. These are parser/runtime isolation measures, not ENDÓRË content. M3 and later
replace the scaffolds as bespoke databases become authoritative.

## 2026-07-28 — Workspace path precedence

The explicit task path `G:\EUV mods\endore` supersedes the older `G:\endore` path embedded
inside the master plan. Runtime user data remains at `G:\endore_user_data`.

## 2026-07-28 — Installed DLC playset

Use the same four installed content entries as the proven ANTIQVITAS environment:
`D000_shared`, `D008_fate_of_the_phoenix`, `D015_ancient_monuments_pack`, and
`D017_sacred_sites_pack`. This maximizes reproducibility on this machine and preserves
the monuments framework for later Middle-earth landmarks.

## 2026-07-28 — Bootstrap thumbnail

Use a temporary 512×512 recomposition of the installed EU5 paper-map table texture for the
M0 metadata contract. It is explicitly tracked for replacement through the reference-driven
art pipeline before M11 and is not treated as bespoke final art.

## 2026-07-29 — M1 proof-world scope

Use exactly 300 installed location identities and colors on a new Middle-earth-shaped
geometry: 50 sea, 190 plains, 10 lakes, 20 impassable mountains, and 30 forests. Group
them into 30 temporary provinces and one temporary owned realm using the installed `SWE`
identity solely to satisfy the start contract. These are engineering scaffolds, not world
content; M2 replaces the hierarchy and M3 replaces ownership.

The accepted proof canvas is 16384×8192 because it matches the installed renderer contract
and remained stable at roughly 5–6 GB. M2 will still study and target the plan's 8192×4096
production canvas before committing the final projection.

## 2026-07-29 — Temporary geography compatibility overlays

Generate token-level overlays for retained retail scripts that name removed Earth
geography. They preserve the engine definitions required to reach a playable 300-location
world while redirecting only geography symbols to the proof hierarchy. Every file is
marked as M1-only, generated from the read-only install, and listed in a manifest. M2 must
remove the entire layer during its quarantine sweep; none of these overlays are final
Middle-earth content.

## 2026-07-29 — Locator source of truth

Use the automated engine command `MapObjects.GenerateGameLocators <type>` to establish
eligibility, then encode the resulting rule in the generator. Combat and unit-stack
locators cover all live locations except impassable mountains (280 of 300); deterministic
member-cell positions are valid and avoid any manual map-editor step.

## 2026-07-29 — M2 projection and hierarchy split

Use an original 2:1 normalized projection covering Lindon to western Rhûn and Forochel to
northern Far Harad. It is authored from textual relative geography and travel logic, not
traced from a published map. The production location canvas is 8192×4096, with 1024×512
committed controls and a 4096×2048 terrain heightmap target.

Use six top-level strategic geography groups in the production hierarchy: Eriador,
Forodwaith, Rhovanion, Gondor, Mordor-and-Rhûn, and Harad. Rohan belongs to Rhovanion
because its strategic ties and movement corridors run through the Gap of Rohan and Anduin
system; Gondor remains a distinct group for useful map-mode scale. Mordor and western Rhûn
share a top-level group because each is too narrow for balanced UI regions alone and their
eastward strategic theatre is tightly linked.

## 2026-07-29 — M2 production location model

Generate 5,812 deterministic locations from the authored controls: 5,200 passable land,
260 impassable mountains, 32 lakes, and 320 sea zones. The density-weighted seed model
pins all 41 cited settlement anchors and uses a minimum control-cell area of eight. This
stays within the plan's intended land-location range while leaving explicit tactical
classes for mountain barriers and inland water.

Follow the installed parser's six-level hierarchy contract rather than the plan's
five-name shorthand: continent, subcontinent, region, area, province, location. ENDÓRË
uses six continents, six corresponding subcontinents, and 24 authored strategic regions.

## 2026-07-29 — M2 inherited-reference compatibility

Retain the installed named-location color registry as unpainted definitions and allocate
all ENDÓRË colors from a disjoint set. This is not retained Earth content: it is a parser
compatibility measure for inherited files that still resolve location tokens during the
quarantine phase. No installed location occupies a pixel in the production world.

The generated M2 quarantine overlays replace the M1 proof overlays and redirect remaining
installed geography references to one valid Middle-earth hierarchy path. They are exact,
marked, deterministic source transformations and remain milestone-scoped scaffolding to
be deleted as inherited Earth scripts are retired.

## 2026-07-29 — M2 setup placeholders

Use installed `catholic`, `swedish`, and `wheat` values as explicit temporary parser-safe
religion, culture, and raw-material defaults for the 5,200 passable locations. Real-game
evidence requires a raw material on every passable land location. These values make no
lore claim and M4–M5 must replace them completely with bespoke Middle-earth systems.

## 2026-07-29 — M2 ports and authored crossings

Restrict naval ports to sea zones. Esgaroth is deliberately represented as a lakeshore
settlement without a naval-port edge because the installed dock validator rejects lake
endpoints.

Ship M2 with the proven zero-byte `adjacencies.csv` fallback. Two bounded A/B attempts
showed that any non-empty file on the custom canvas causes an empty-location lookup even
when its rows are valid. Keep the intended Himling and Tolfalas crossings in generator
source, but do not activate them until a later editor-backed contract is proven.

## 2026-07-29 — M4 people model

Model the playable world with 33 cultures in 10 broad culture groups. Rangers remain a
social and military identity inside the Dúnedain rather than a separate ethnicity.
Trolls remain units or special populations rather than a first-class culture. Orcs are
split by sustained regional communities where gameplay and lore support the distinction.

The installed engine rejects arbitrary language-family keys, so eight semantic
Middle-earth families map onto fixed installed family adapters whose visible names are
fully relocalized. Ten language roots and 33 culture dialects drive name pools. Major
roots target at least 60 male, 40 female, and 30 house names; minor roots target
30/20/15. The generated localization contains 1,105 name entries.

Model spiritual allegiance with 10 faiths in three gameplay groups: Light, Shadow, and
Old Ways. These are not organized-church claims. Every inherited religion file is
exact-overlaid with `enable = 3200.1.2`, keeping its parser symbol available while making
it unavailable throughout the ENDÓRË campaign.

## 2026-07-29 — M4 installed culture ABI

Installed culture keys behave as a compile-time ABI in this build: removing or disabling
them produces widespread invalid-key failures. Keep one distributed size `0.01`
compatibility presence per custom-dominant land location while assigning all visible
dominant populations and realm primaries to authored Middle-earth cultures. These ABI
presences never dominate and make no worldbuilding claim.

A size `0.001` experiment is rejected because the engine rounded it away and reported
2,086 cultures without populations. The narrow Sinicization compatibility overlay keeps
the installed script structure and variable reads intact while replacing only its
country-base lookup with zero, preventing a selection-screen type error.

## 2026-07-29 — M5 robust population-ABI hosts

Assign the 2,086 size `0.01` compatibility populations only after the authored census has
been allocated, selecting the 2,086 largest custom-dominant locations and enforcing at
least 1.0k authored population per host. Fresh-game evidence rejected 23 ABI populations
placed in 0.063k–0.095k Lossoth locations even after reducing their setup entry count,
while larger Lossoth hosts were accepted. The robust-host policy keeps compatibility
populations non-dominant without inflating them or encoding inherited cultures as lore.

## 2026-07-29 — Owner visual review reopens M2 as the blocking gate

The current map proves that a self-contained Arda canvas loads, but it is not an accepted
production map. Owner close-zoom review found geometric oval inland waters and forests,
imprecise line-like coasts, absent visible mountain relief, absent forest and terrain
detail, weak or invisible rivers, and insufficient geographic polish/granularity.

Suspend new M5–M12 gameplay, faction, mechanic, lore, and art expansion. Preserve already
green work, but return active development to Part 5 and require a vanilla-detail
player-facing physical map before resuming later milestones. The full native 16384×8192
locations canvas is already in use; “larger” therefore means improving Middle-earth's
footprint on that canvas and its locations-per-region density, not inventing an
unsupported larger raster contract.

## 2026-07-30 â€” Reopened-M2 natural geometry and native vegetation

Keep the proven 1024Ã—512 control/location ABI for the first physical-production slice so
all 5,812 downstream locations remain mechanically regenerable while relief and hydrology
stabilize. Replace source primitives with hand-authored polygon vertices and apply
deterministic multi-frequency perturbation only between those vertices.

Model mountain systems as broad shoulders, irregular overlapping massifs, local rugged
height octaves, and explicit valley/pass cuts. Impassable classification follows authored
cores; foothill relief is physical rather than an impassable wall. The White Mountains
are shifted south of Edoras and Minas Tirith.

Reuse installed EU5 vegetation meshes and exact LOD layers, but generate every transform
from ENDÃ“RÃ‹ biome controls. Never re-enable retail Earth transform bins. River previews
may retain smooth interpolation, but the engine raster uses four-connected authored
polylines for 12 independent major channels. All 23 axes remain height/valley controls,
but custom affluent junctions are omitted because neither naturalized nor retail-style
red-endpoint variants were parser-safe.

Quantize only the derived terrain-cache height tiles to 512 units so the single payload
stays below GitHub's 100 MiB hard limit. Preserve the authored 8192Ã—4096 16-bit heightmap
at full precision and keep all generator/check manifests explicit about the cache quantum.

## 2026-07-30 — Reopened-M2 native-detail lattice

Raise the authored physical-control lattice from 1024×512 to 4096×2048 while retaining
the installed-proven 16384×8192 locations canvas. This reduces source-derived coastline
steps from 16 engine pixels to four and supports 11,200 passable land locations without
changing the engine raster contract.

Use 520 impassable mountain locations, 64 lake locations, and the proven 320 sea-zone
count, for 12,104 locations total. Attempts at 520, 480, and 440 sea zones over-partitioned
a narrow coastal pocket whose two zones shared only one eligible land port; 320 preserves
the complete 605-port one-to-one contract while shoreline precision remains controlled by
the higher-resolution source mask.

Scale location-seed spacing with the new lattice and pin infrastructure routes only to
named anchors. Tharbad and Fields of Nurn replace obsolete generated-number waypoints.
Widen the High Pass cut around Goblin-town so the hold remains connected through the
Misty Mountains rather than becoming an isolated passable island.

Treat every passable location as requiring a land path to a legal port component. Ridge
anchors now carve narrow access paths rather than isolated 3×3 cells, and unprotected
mountain-enclosed land pockets are absorbed before seeding. The first live smoke exposed
14 such locations that the former capital-only static check missed; the generator now
checks all 11,200 passable locations.

Assign raw materials from each location's dominant biome, matching the terrain-template
emitter, rather than from its seed pixel. A seed-pixel mismatch assigned lumber to two
grassland locations during the live Observer gate; dominant-biome allocation and a
lumber/forest compatibility invariant prevent recurrence after map regeneration.

## 2026-07-30 — Arda-native continuous terrain materials

Generate the terrain-cache material layer directly from ENDÓRË's continuous biome,
height, river, and projection controls. Use the installed 16-bit bitmask ABI and only the
universally populated material-variation slots 10-12. Blend neighboring variation bits
instead of assigning hard location-sized patches.

Keep `index_map.bin` and `intensity_map.bin` empty because they are Earth-authored decal
layers, not required material paint. Never copy installed Earth cache payloads. Record
source hashes, coverage, tile diversity, preview hash, and output sizes in the manifest,
and fail validation if the material layer regresses to a shared placeholder tile.

## 2026-07-30 — Crop beyond-edge Rhûn and Harad as land

Supersede the rounded-island outline and the earlier 320-sea-zone density. The plan says
beyond-edge lands are handled by the map border: western Rhûn therefore continues through
the east edge and Far Harad through the south edge. Only actual western and internal
waters remain water. A 25% heightmap-water floor replaces the old one-third heuristic;
the authored crop is 29.87% water and still cannot regress to an accidental all-land map.

The reduced true-ocean footprint cannot sustain 320 unique sea-zone ports. Use 200 sea
zones and transfer the 120 cells to passable land, preserving exactly 12,104 locations:
11,320 land, 520 impassable mountains, 64 lakes, and 200 seas. Keep the strict one-port
per coastal water-zone matching invariant.

Engine-reported localization hash collisions are never baselined. Remap the specific
`me_belfalas_sea_area_30_21` runtime key to a deterministic `_arda` suffix while retaining
its generated display label and geography.

## 2026-07-30 — Spatial vegetation batches and high mountain cores

Treat generated map-object transform order as part of EU5's renderer ABI. The installed
bins keep contiguous instance records spatially local, consistent with range-based
generated-instance batching and culling. Serialize each ENDÓRË mesh/LOD payload on a
16-bit Hilbert curve and reject bins whose median consecutive distance exceeds 250 world
units or whose median 32-record span exceeds 800. This changes only disk order: all
positions, rotations, scales, and meshes remain deterministic Arda-derived placements.

Separate physical mountain relief from the gameplay mountain material/classification.
Broad massif shoulders and foothills remain in the height field, but only modulated ridge
values above 0.56 receive the mountain topography template. This preserves physical
barriers and passes while preventing whole ranges from becoming uniform snow/rock
ribbons.

The terrain-cache river channel is a visible wet-corridor material, not the parser's
one-pixel directed graph. It therefore follows naturalized control paths, shares the
Baranduin source/mouth corrections, and uses a stronger downstream taper. The parser
raster remains unchanged and authoritative for river topology.

## 2026-07-30 — Porous margins and vanilla-density Arda vegetation

Keep forest polygons as binding large forms, but never serialize or render their vector
boundaries as a wall. Deterministic broad fields feather each woodland, and Arda-native
transforms are weighted continuously across its margin. Internal glades suppress only
object placement; they do not cut holes in the discrete gameplay biome.

Reject transition paint along every generated location-biome boundary. A live close
probe showed that this makes the renderer emphasize pale Voronoi patches rather than
hide them. Terrain transition bits remain tied to the authored continuous atlas, while
dense, feathered physical tree coverage carries the forest margin across location seams.

Match vanilla's installed transform counts per forest, woods, and pine LOD: about 10.2
million deterministic Arda placements rather than the proof batch of 420,000. All bins
remain Hilbert-ordered and every position remains generated from ENDÓRË controls.

Exclude a narrow dilation of the 23 authored river controls from every vegetation
placement field. This is a renderer clearance, not a second hydrology model: it keeps
the visible wet material and banks legible through vanilla-density canopy while the
indexed river raster remains authoritative for topology.

Keep the installed 16384×8192 canvas and 12,104-location target. The current map already
uses the full vanilla raster contract; perceived scale and quality must be solved through
physical detail, coherent terrain layers, and close-view density rather than inventing a
larger unsupported canvas.

## 2026-07-30 — Parser-safe natural major rivers

Supersede the constant-width straight engine raster without reopening the rejected custom
affluent topology. Keep exactly 12 independent major channels, but densify the
hand-authored axes with the same deterministic natural-path phase used by the terrain
material. Statically prove that each result is four-connected, has no duplicate or
self-touching pixel, never touches another independent channel, and terminates against
palette-index-254 water. Any failure aborts generation before EU5 can parse the raster.

Follow the installed downstream width grammar rather than assigning one width per river:
index 4 at sources, then 5 and 11 downstream, with index 15 reserved for the final Anduin
reach. Extend the Anduin, Ringló, Gilrain, Poros, and Harnen through their coastal plains
to the current authored coast, just as the proven Baranduin override already does.
Tributaries remain physical valley/material controls until a genuinely editor-proven
affluent contract exists.

## 2026-07-30 — Entire covered extent is north of the equator

Place `equator_y` beyond the 8192-pixel southern map edge. The covered north-western
Middle-earth extent runs from Forochel to northern Far Harad and contains no southern-
hemisphere land. The previous value 4600 crossed Rohan: Fangorn at canvas y=4984
consequently received full southern winter on 4 August while Mirkwood remained green.
Encode this as a generator invariant rather than compensating with weaker climates,
because `continental = { winter = normal }` is an installed gameplay contract and
temperate Middle-earth should retain real northern seasons.

## 2026-07-30 — Named woodland coverage is a generated-content invariant

Do not accept the global vanilla-density transform count as sufficient vegetation proof.
It could remain numerically green while a control change redistributed trees away from a
binding forest. The map-object validator therefore requires at least 50,000 high-detail
transforms inside Fangorn, 50,000 inside the Old Forest, 25,000 inside Lórien, and 50,000
inside Ithilien. The current exact tree is comfortably above every floor; the thresholds
protect theatre coverage without freezing each forest's precise future boundary.

## 2026-07-30 — Vanilla-count topology and altitude-correct mountain material

Supersede the 12,104-location target with the installed world's exact 28,490-location
count on the same proven 16384×8192 canvas: 22,000 passable land, 6,000 impassable
mountain, 90 lake, and 400 sea locations. The rejected close probe occupied 497 control
pixels; the refined mountain distribution has a 37-pixel median. Count parity is a
granularity control, not visual acceptance, and M2 remains red until the real renderer
passes all required theatres.

Keep the complete full-precision (`height_quantum = 1`) Arda cache despite its large
derived binary, using Git LFS only for `heightmap.bin`. Visible mountain terraces are a
more serious production defect than repository convenience, and installed-game evidence
has already proved that the retail renderer consumes this payload.

Treat installed `mountain_wasteland` material-array order as binding: slot 10 snow,
slot 11 base rock, slot 12 dark dirt transition. Paint by continuous physical height and
organic noise, reserving dirt for low shoulders, rock for the body, and snow for the
highest crests. Never infer altitude semantics from generic slot order.

Occupied operational landmarks override broad wilderness masks before realm allocation.
Henneth Annûn and Cair Andros remain Gondorian; Derndingle belongs to Fangorn; Cirith
Ungol, Durthang, Narchost, and Carchost belong to Mordor. This prevents canonically active
forts/refuges from receiving ownerless town setup after topology regeneration.

## 2026-07-30 — q64 runtime height cache after native-density q1 load failure

Supersede only the earlier decision to ship the q1 *derived cache*. Preserve the exact
28,490-location topology and the complete 65,536×32,768 authored height source, but
serialize the runtime height tiles at q64. The corrected interactive-window observer
showed both full-visual and lightweight q1 sessions exiting at the retail 98% load
boundary after setup/cache completion; repeating the 700 MB payload is therefore an
exhausted route on the target machine.

q64 is 0.098% of the unsigned 16-bit engine range, eight times finer than the q512 cache
already proven in the live renderer. Generator v19 yields 120,118 unique height tiles in
172,161,411 bytes while retaining all 174,763 virtual entries. Continue tracking the
height payload through Git LFS. This memory-envelope decision does not waive visual
acceptance: if q64 produces perceptible terraces in the exact target/theatre captures,
reject it and pursue a different cache mechanism rather than silently accepting them.

## 2026-07-31 — Half-vanilla topology and reference-led cartographic reauthoring

Supersede installed-location-count parity after two independently bounded q64 lightweight
launches reproduced the same 98% hang and 14–23.5 GB working-set oscillation. The owner
explicitly authorizes approximately 50% fewer locations because the represented Middle-
earth extent is smaller than vanilla Earth. Target exactly 14,245 locations—half the
installed 28,490—while keeping the native engine canvas, the 65,536×32,768 authored
height source, q64 cache precision, vegetation density, rivers, materials, and physical
detail. Spend a disproportionate share of cells on narrow mountain systems rather than
using count parity as a proxy for quality.

Treat the owner-approved Arda Maps Third Age map and ArdaCraft interactive map as primary
cartographic references alongside Tolkien's published map evidence. Use them heavily for
relative position, coastline, hydrology, mountain, woodland, lake, road, settlement, and
regional-boundary checks. Downloaded vectors, tiles, and images are transient development
references under `G:\endore_runtime` and never enter the repository. Commit only original
ENDÓRË controls, a provenance/crosswalk ledger, and measured conformance results. This
amends the earlier no-tracing caution only to the extent necessary for the owner's
near-perfect positional-fidelity requirement; it does not authorize redistributing a
source map or its raw data.

## 2026-07-31 — Equal-scale projection and split Anduin engine channels

Preserve the ArdaCraft grid's physical scale with
`x = 0.5 + (world_x - 10651.5) / 86014` and
`y = (world_z + 10240) / 43007`. The unused width of EU5's 2:1 canvas is honest ocean
and eastern margin, not permission to stretch Middle-earth. ArdaCraft point markers take
precedence for named sites; Arda Maps linework takes precedence for continuous coast,
river, forest, lake, and mountain geometry. The permanent audit must cover all 42
settlement anchors, require cartographic provenance on all 62 additional landmarks, and
keep all 38 realm-seat coordinates identical to their capital controls.

Represent the Anduin as separate upper and lower engine channels divided by Nen Hithoel.
The physical controls still show one continuous source-aligned river system, but EU5's
independent-channel parser cannot serialize a river that leaves land for a large internal
lake and later re-enters land. Select the main source stem rather than every mapped
distributary, erase only sub-pixel raster backtracks, and retain exact source axes.
Carnen joins Celduin, Poros joins the lower Anduin, and Morthond joins Ringló; these
tributaries remain height/material controls until the affluent parser contract is proven.

## 2026-07-31 — Preserve source-coast micro-water and open Gundabad's gate

Do not let generic component cleanup absorb even a one-pixel source-coast sea inlet.
The initial reduced-topology validation found two Lindon sea pixels assigned to a land
location at the 420-unit water datum. Sea micro-components now remain water, even when
they are smaller than a gameplay location; the fixed 180 sea seeds partition them
without changing the location target.

Gundabad is a playable fortress, not an impassable mountain location. The original
reduced-topology correction put its pass at the canonical stronghold coordinate. That
specific placement and the former 3,200-mountain-cell count are superseded by the
2026-08-01 v32 decision below: the 600-cell release-safe topology preserves the exact
summit and opens a separate north-east saddle.

## 2026-07-31 — Return runtime tessellation to the proven 12,104-cell envelope

Supersede only the 14,245-location runtime allocation after paired smoke passed but both
full-visual and lightweight fresh-game routes remained noninteractive for the complete
600-second post-cache bound. Use the last live-proven aggregate of 12,104 locations:
9,200 passable land, 2,700 impassable mountain, 60 lake, and 144 sea. This is still more
than twice the master plan's original 4,500–6,000 land-location scale and preserves over
five times the mountain granularity of the rejected 520-cell proof.

Do not change the equal-scale projection, 1,251-vertex source coast, 15 lake outlines,
43 mountain footprints, 9 ridge axes, 10 pass controls, 24 river/valley controls, 21
biome zones, full-resolution physical source, 42 settlement anchors, 62 landmarks, or
38 realm seats for this reduction. Runtime political cells are not a substitute for
cartographic precision. The 12,104-cell tree must independently pass static validation,
paired smoke, fresh checkpoint creation, cold full-render resume, nine-theatre review,
and explicit owner acceptance.

## 2026-07-31 — Ratio-preserving vegetation residency budget

Supersede the decision to ship the installed world's exact 10,193,212 vegetation-transform
population. That set is valid and rendered densely in an earlier cold-resume proof, but
on the source-frame tree it makes every fresh-game checkpoint profile peak near 23.5 GB
and miss the bounded interactive transition. Reducing political locations from 14,245 to
12,104 did not change that behavior, so further cartographic granularity cuts are not
justified.

Scale every installed forest/woods/pine high/medium/low count to 40%, preserving all nine
family/LOD ratios and exact renderer-discovered filenames. The resulting 4,077,285
Arda-native transforms remain roughly ten times denser than the visibly sparse 420,000
proof. Preserve Hilbert spatial locality, river clearances, porous authored placement,
and explicit high-detail coverage floors for Fangorn, the Old Forest, Lórien, and
Ithilien. This is a bounded renderer candidate, not automatic visual acceptance; only
the nine-theatre close/regional review can decide whether density remains sufficient.

## 2026-07-31 — Rebalance impassable political cells before height degradation

Keep the 12,104-location aggregate and the 4,077,285-transform stratified vegetation
candidate, but supersede its 9,200 land / 2,700 mountain split with 10,700 land / 1,200
mountain. The smaller object set still reached roughly 22 GB and missed the same fresh
checkpoint bound. The last live 12,104 topology had 520 mountain locations, making the
2,700 impassable cells—not total location count—the strongest remaining structural
difference not already isolated.

This decision changes only political tessellation classification. Preserve all 43 source
mountain footprints, 9 ridge axes, 10 pass cuts, full-resolution height/material sources,
mountain topography thresholds, and physical massif relief. A 1,200-cell mountain budget
is still over twice the live baseline and averages substantial granularity across every
source range. Test it before moving the derived height cache from q64 toward a visibly
coarser quantum.

## 2026-07-31 — Smoke fingerprints hash runtime bytes, not Git state

Replace the v1 `HEAD + dirty paths` shortcut with a complete hash of the bytes EU5 can
actually read under the four game-visible roots. A successful smoke must remain valid
when identical bytes are staged, committed, and pushed; those operations do not change
the game. Conversely, any tracked, untracked, ignored, or LFS-smudged runtime byte under
those roots must affect the fingerprint.

The current tree hashes in about 1.7 seconds, far cheaper than a redundant paired game
launch. The permanent slot test creates a temporary G:-resident repository and proves
that a byte edit changes the fingerprint while staging and committing the identical
edited bytes do not.

## 2026-07-31 — Keep q64 after the 1,200-mountain runtime breakthrough

The 12,104-location, 10,700-land / 1,200-mountain topology reached fresh live Observer
under both the debug checkpoint profile and a cold non-debug full visual-map profile.
It also advanced through 3018.2.04 without a mod-caused diagnostic. The fresh-load
constraint was therefore structural enough to resolve through impassable political-cell
rebalancing; it does not justify degrading the physical height cache.

Keep the full-resolution authored source and q64 runtime height cache. Do not test q128,
q256, or q512 unless a future, materially different renderer failure proves q64 itself is
the limiting payload. Continue with physical terrain-mode selection and the nine-theatre
review. Runtime success does not green M2; only visible physical quality and explicit
owner acceptance can do that.

## 2026-07-31 — Recognize the live Observer HUD as a start transition

The fresh-game driver previously recognized only the centered red `Game is Paused`
banner. On the current debug path, the first Start click completed successfully and
rendered the fixed `You are currently in Observer Mode` HUD, but no red banner appeared
within the bounded wait. The driver then clicked a live game again and reported a false
failure.

Accept the stable top-left Observer HUD as an equivalent success signal, requiring both
its near-black panel field and its bright eye/text glyphs. The country-selection map and
white transition veil satisfy neither condition. A repeat debug checkpoint and a cold
non-debug visual-map launch both proved this route.

## 2026-07-31 — One continuous renderer biome across dry Middle-earth

Use a unique `me_arda_surface` climate solely as the highest-priority biome-selection
adapter for every land and impassable-mountain location. Its gameplay modifiers and
seasonality match the retained continental contract, while
`endore_dynamic_land_biome` assigns cache channels 10–15 to grass, earth, volcanic rock,
exposed rock, snow, and sand. Paint those channels from continuous height, moisture,
source-biome, coastline, river, and landmark fields. Do not use location-scoped climate,
vegetation, or topography transition bits for physical colour: fresh renderer evidence
shows that they expose generated Voronoi cells as ochre, green, or pale islands.

Keep Mordor, Rhûn, and Harad as broad source-aligned environmental envelopes, but feather
their weights with organic deterministic fields. Their macro borders follow the audited
cartographic sources; the renderer transition must never be a ruler-straight mask or a
hard gameplay-location boundary.

## 2026-07-31 — Mountain polygons are foothill envelopes, not summit plates

Interpret all 43 Arda Maps mountain polygons as the outer physical footprint of their
ranges. They contribute low, irregular foothill mass. The nine source-aligned axes,
branches, deterministic folds, and landmark relief carry the high crests. Authored pass
coordinates lower those crests into high saddles rather than cutting circular lowland
holes.

This supersedes the nearly full-strength polygon lift that made the retail renderer show
flat grey mesas. It changes only vertical interpretation: source polygon borders, ridge
axes, named passes, political impassability, and the equal-scale projection remain
unchanged. The candidate must still pass fresh non-debug close views at Khazad-dûm,
Dunharrow, Goblin-town, and Orodruin before M2 can advance.

## 2026-07-31 — Pin named summits and make exposed material slope-aware

Retain 18 exact hash-pinned Arda Maps `point_mount` controls as named relief constraints:
Weathertop, Methedras, Celebdil, Fanuidhol, Caradhras, Mindolluin, Erech, Thrihyrne,
Dol Baran, Irensaga, Dwimorberg, Starkhorn, Ras Morthil, Carrock, Gundabad, the Lonely
Mountain, Ravenhill, and Amon Hen. Mount Doom remains its separate cratered landmark.
Retain all 10 passes as narrow source or reconciled saddles rather than broad circular
cuts.

Paint generic highland earth by altitude, but require measured local physical slope for
dark rock, exposed rock, and snow. The old height-only material bands visually expanded
high shoulders into flat grey and white slabs even after the height polygons became low
foothill envelopes. Fresh Observer evidence proves the new route exposes the actual
ridge geometry. It does not accept the current hard threshold edges: source-ridge-aligned
feathering remains required before M2 can pass.

## 2026-07-31 — Preserve equal scale; the vertical extent forbids enlargement

Keep the ArdaCraft equal-scale projection unchanged. At 4096×2048 control resolution,
physical land occupies 46.46% of the canvas; its bounding box spans 70.29% of canvas
width and exactly 100% of canvas height. The source land has 1,846 pixels touching the
north edge and 1,672 touching the south edge. A uniform enlargement cannot improve
close scale without clipping the owner-required Forochel-to-Far-Harad extent, while an
x-only stretch would falsify relative distances and shapes.

Do not trade cartographic fidelity for canvas occupancy. Keep the honest western ocean
and eastern margin. Improve close detail through source geometry, height/material
precision, and later political tessellation within the runtime envelope.

## 2026-07-31 — Rejected experiment: sub-location Shire material ponds

Retain the exact Arda Maps polygons for `minor_lake_10`, `minor_lake_11`, and
`minor_lake_12`, but exclude only those three from the physical-water land cut. They
cover 11, 6, and 26 control pixels and are substantially smaller than one runtime
location. Their lake-biome masks now sit on the surrounding dry datum and select wet
pond plus feathered water-transition material. Every larger lake, including Long Lake,
Mirrormere, Lake Evendim, Nen Hithoel, Núrnen, and the Sea of Rhûn, remains real engine
water.

This was the materially different route required after template substitution and a
near-water bed both left the cell-shaped quarry. It preserved source existence, outline,
and placement while refusing an engine topology that cannot represent the feature at
the current political scale.

Runtime decision: reject this implementation. Two fresh New Games completed cache/setup
work and then remained noninteractive for the full post-cache bound. Remove generator
v27 and restore v25 engine-water semantics without weakening the exact source geometry
or the audit. A later attempt must use a materially different runtime representation.

## 2026-07-31 — Belfalas source geometry outranks an unaudited visual redraw

Do not redraw the apparent inlet near Dol Amroth from visual intuition. The production
coast is the hash-pinned Arda Maps mainland ring; its Belfalas window contains 2,043 raw
source vertices, and the committed simplification tolerance is 0.00018 normalized units
(about three pixels on the 16384-wide location raster). Dol Amroth itself remains pinned
to the ArdaCraft equal-scale anchor.

The close-view defect is therefore shoreline/material/location presentation unless a
second binding source demonstrates a specific geometric contradiction. Preserve the
source coast and repair the renderer layer rather than making the map less faithful.

## 2026-07-31 — Recover the unnamed Arda Maps Harnen and Morgulduin channels

Replace the former eight-point manual Harnen diagonal with the hash-pinned Arda Maps
`line_river` geometry 8. It is the only substantial unnamed channel in the Harnen
corridor and provides 216 raw source vertices from the Harad-facing uplands toward the
canonical western drainage. Retain 49 meaningful bends after the same bounded
simplification used by named rivers, then add only two reconciled points to enter the
source coastline.

The earlier manually chosen mouth at x=0.445/y=0.880 is rejected: native land/water
analysis proves that continuing there crosses the sea and can re-enter land. The
corrected x=0.516/y=0.858 mouth stays on land until its final eight parser pixels enter
open water. The strict river writer accepts the resulting 51-point control with no
self-touch, land re-entry, or palette error.

Likewise replace the four-point manual Morgulduin with unnamed `line_river` geometry 14.
Its 40 raw vertices occupy the exact Morgul Vale-to-Anduin corridor and retain six
meaningful bends after bounded simplification. The source endpoints match the prior
canonical reconciliation, but the intervening course now comes from the same
hash-verified payload as every other production river.

## 2026-07-31 — Register the dynamic terrain biome in EU5's city-material database

EU5 resolves terrain surface materials and city-ground road/decal materials through
separate registries. Defining `endore_dynamic_land_biome` only in
`gfx/terrain2/materials.txt` therefore leaves the renderer with no city material during
the map transition. Add the same key under `gfx/city_materials` and inherit the installed
`default_biome` road/decal stack. This is an installed-contract repair, not bespoke art:
it introduces no texture and preserves the vanilla style/format until the physical map
gate is accepted.

## 2026-07-31 — Preserve source-backed southern rivers after the v25 byte A/B

Do not revert Harnen or Morgulduin to diagnose the current country-selection timeout.
An isolated candidate using the complete last live-proven v25 derived map payload,
before either source-river integration, reproduced the same post-cache timeout twice.
The only additional runtime file was the independently required city-material registry.
Therefore the new river raster, local incision/material tiles, flatmap pixels, and woods
clearances are not the distinguishing cause. Preserve the more accurate source geometry
and investigate a broader runtime-environment or country-selection input instead.

## 2026-07-31 — Never restore pre-Arda generated user map caches

The user directory's July `gfx` and shader caches predate the current source-pinned map.
They are derived engine state, not authored content, and include a 350 MB navmesh that
cannot be valid for the current coastline or topology. Keep them in the recoverable
`G:\endore_runtime\quarantine\20260731_pre_fresh_map_cache` quarantine and let EU5
regenerate only from the active ENDÓRË tree. A fresh 128 MB flatmap has already replaced
the old copy. Clearing these caches did not by itself fix country selection, but restoring
the stale navmesh would reintroduce an independent correctness risk.

## 2026-07-31 — Separate geographic precision from the fresh-game runtime budget

The 12,104-location / 4,077,285-object topology was not release-reliable. It loaded twice
while close to the target machine's memory limit, but later exact-byte repeats completed
setup and cached-data recalculation before allocating 32.42 GB private memory and paging
indefinitely without a country-selection frame. Reverting later rivers, relief details,
or user caches did not distinguish the failure.

Retain the full 4096x2048 source controls, 8192x4096 heightfield, 174,763-entry q64 terrain
cache, source coast, 43 mountain footprints, 24 rivers, 15 forests, 18 peaks, and 10 passes.
Reduce only runtime political tessellation to 5,200 land, 600 mountain, 60 lake, and 144
sea cells (6,004 total), and derived 3D vegetation to 2,038,645 transforms. Reallocate the
fixed high-LOD population so Fangorn, Old Forest, Lothlórien, and Ithilien keep their
explicit detail floors. This tree reached fresh country selection and live Observer in
135 seconds at roughly 8.62 GB private memory and advanced through 3018.1.7.

## 2026-07-31 — Make fresh New Game evidence state-aware and visually specific

EU5 build 24187685 can begin MainMenu-to-Game while its visible menu is still settling;
a valid New Game click then joins that active transaction. The driver must issue one
click, accept the already-active transaction, require state 4 plus completed cache
recalculation, and then require the calibrated country-selection top bar for five stable
seconds. A responsive non-black loading or menu frame is not sufficient. Regression-test
the transition-state parser in canonical validation.

Fresh Git worktrees must also reproduce generator-authored LF bytes despite this
machine's global `core.autocrlf=true`. Enforce LF for repository text in `.gitattributes`
while exempting exact installed event mirrors from text normalization.

## 2026-07-31 — Separate impassability from mountain surface presentation

`default.map` owns mountain movement through its explicit `impassable_mountains` list;
location topography is not required to enforce that rule. Keep all 600 generated range
cells in the impassable list, but give them the neutral `flatland` / `grasslands` /
`me_arda_surface` renderer template used by continuous land. The q64 heightfield and
semantic material cache remain the sole visual owners of rock, snow, slope, and volcanic
ground. Fresh Khazad-dûm evidence proves this removes giant cell-shaped
`mountain_wasteland` slabs without changing the source relief or opening the range.

## 2026-07-31 — Keep sub-location Shire pools out of engine-water topology

The exact Arda Maps polygons `minor_lake_10`, `minor_lake_11`, and `minor_lake_12` occupy
only 43 pixels in the 4096×2048 control atlas and are substantially smaller than a runtime
location. Engine-water classification therefore replaces an entire host cell with a deep
rectangular quarry. Preserve the three polygons as lake-biome wet material at their
source coordinates over continuous dry topology; retain the other 12 source lakes as
true engine water. This representation is now admissible because the independent
6,004-location runtime fix proved a fresh full-visual load, unlike the earlier v27 test on
the unreliable 12,104-location memory cliff.

## 2026-07-31 — Make the Observer HUD authoritative for live-game automation

The centered red `Game is Paused` crop is not a unique state signal: country-selection
political paint can satisfy the same red-pixel heuristic before Observer has started.
Never accept or act on that crop alone. Require the independent top-left Observer HUD to
prove live state, and require the same HUD before sending a pause-resume key. With that
independent guard, use the empirically calibrated 0.24 red threshold to cover real pause
banners measured from 0.293 to 0.436 while keeping banner-free live political paint at
0.192. Regression-test both the false lobby frame and the valid HUD-backed frame.

## 2026-07-31 — Classify sub-location lakes by source-raster scale

Engine water owns whole runtime cells, so any source lake substantially smaller than one
cell becomes a deep rectangular quarry regardless of its authored shoreline. At the
release-safe 6,004-location scale, classify every source lake occupying at most 64 pixels
in the 4096x2048 control atlas as an exact wet-material pond over continuous physical
land. Keep the explicit ten-key set and validate it against the threshold on every build;
retain the five larger lakes as engine water. This generalizes the proven Shire fix to
Mirrormere and the other sub-location pools without subjective one-off exceptions.

## 2026-07-31 — Accept stable country selection when transition logs are incomplete

Do not classify a fresh world as unloadable merely because `debug.log` omits or rotates
away one of the `MainMenu->Game` state-4/cache-completion markers. The current v29 world
was responsive at country selection after the outer command exhausted its 600-second log
wait, and the same owned process subsequently entered HUD-proven Observer and advanced
simulation. Extend the transition wait with the already calibrated country-selection top
bar: an owned, Windows-responsive EU5 window must render that signature continuously for
five seconds. This is an authoritative fallback only, not a generic non-black-frame
heuristic. The following interactive-window stage independently reconfirms the same bar
for another five seconds before any input, while complete logs retain their existing
state-4 plus cache-finish plus quiet-period route.

Desktop pixels are admissible only after foreground ownership is tied to the tokenized EU5
PID. A merely topmost window can still be occluded by another topmost application, which
previously made the fallback sample Codex instead of EU5. Foreground the owned game for
transition probes and evidence captures, abort promptly if that process exits, and require
visual confirmation of both the Observer warning dialog and the gold start control before
allowing their coordinate clicks. A missed first click must never cascade into selecting a
map country and falsely reporting an Observer or load failure.

## 2026-08-01 — Freeze the coast and deepen inland fidelity before political repair

Treat the current source-derived coastline as provisionally accepted by the owner and do
not reopen it without a specific cartographic mismatch. The remaining physical priority is
taller, narrower, jagged mountain structure—especially exact Mordor and northern ranges
plus an unmistakably isolated Erebor—followed by wider major rivers and a substantially
denser source-traced tributary network. Complete a theatre-by-theatre fidelity audit against
Arda Maps and Ardacraft before reassigning political locations. Political cleanup, including
Dunland's blocky footprint, must follow terrain so boundaries cannot distort geography.

## 2026-07-31 — Paint mountain exposure from source crests, not hard bands

Retain the source-pinned heightfield as physical authority, but derive rock/snow exposure
continuously from all source ridge axes and branches, named peaks, smoothed physical
slope, altitude, and deterministic organic noise. Hard altitude/slope thresholds broke
continuous ranges into coarse grey ribbons and islands. The v28 field improves regional
continuity without changing relief, passes, impassability, or location topology; it is an
intermediate renderer correction, not M2 acceptance.

## 2026-07-31 — Promote Arda Maps highlands and moors to binding physical controls

Import every renderable in-view `poly_highland` footprint and all eight `poly_moor`
footprints from the existing hash-pinned Arda Maps payload. Treat highlands as low,
feathered rolling relief and restrained earth-biased material, never as new mountain
cells or impassability. Treat moors as exact wet-ground biome controls. Broad climate
paint renders first, moors second, and named source forests last so proof-era climate
envelopes cannot erase canonical woods. Pin exact counts, vertex floors, geometry type,
provenance, and the resulting projection hash in validation.

## 2026-07-31 — Replace Mordor's ash oval with source-range proximity

Reject the fifteen-point organic polygon that painted Mordor as one smooth oval. Derive
the volcanic envelope from Arda Maps mountain footprints 8-11, the source-aligned Ered
Lithui, Ephel Dúath, and Mountains of Shadow axes, and the exact Mount Doom point. Those
three axes own the north/west/south limits; the open eastern landward edge fades
exponentially rather than receiving a straight clip. Keep Núrnen as engine water and
leave the southern Nurn lands outside the strongest ash field. This is an audited
cartographic reconciliation, not a claim that canon supplies a surveyed climate border.

## 2026-07-31 — Preserve Ithilien's canopy inside the fixed object budget

Rendering exact forests after macro climates changed the eligible-cell distribution and
starved Ithilien's seventeen narrow woodland strips of high-LOD trees. Increase only
Ithilien's sampling weight while retaining exactly 2,038,645 total vegetation transforms
and all other named-forest floors. Validation must continue to count the resulting
transforms inside the exact source polygons; no extra global renderer load is permitted.

## 2026-08-01 — Bind crest structure to reduced Ardacraft relief

Use the hash-pinned Ardacraft Heightmap V2 overlay as the placement authority for
mountain crests and secondary branches, while Arda Maps polygons continue to bind the
outer mountain/foothill envelopes and named points bind canonical summits. Never ship the
overlay. The development rebuild reduces it to a 640×513, 4-bit warm-rock response with
only 24,836 nonzero numeric samples and RLE serialization in
`ardacraft_relief.json`; colour, hillshade, water, labels, and political information are
discarded. Hash-pin both the quarantined source and committed numeric field.

Demote the nine former hand-reconciled ridge axes to 18% relief weight: they remain useful
for range identity, pass continuity, and renderer fields but may no longer pull a broad
massif away from the source crest structure. Narrow their residual cross-range kernels,
reduce Erebor's generic peak radius, and apply a continuous soft ceiling at both control
and final height stages. This preserves summit ordering and removes the thousands of
identical 65535 samples that rendered as flat plateaus.

## 2026-08-01 — Separate dense physical drainage from the retail river parser

Expand physical hydrology from 24 to 100 Arda Maps controls. The original 24 reviewed
trunks/confluences remain; 76 additional source parts supply named tributaries,
headwaters, distributaries, and substantial unnamed channels. These additions explicitly
set `engine_raster = false`: they carve terrain and drive wet material without entering
the installed river parser, whose rejection of custom affluent junctions is already
proven. Widen the independent major trunks through earlier downstream palette progression
up to index 15. This gains source fidelity and close-zoom drainage without weakening the
load-safe river-graph contract.

Render those terrain-only channels at 96/255 control strength and reserve 255/255 for the
24 reviewed major controls. Major rivers keep a fifteen-pixel vegetation clearance at
control scale; supplementary streams receive five pixels. This preserves visible
tributaries without cutting Anduin-sized valleys or treeless corridors through compact
canonical forests. The fixed high-LOD tree budget remains unchanged. Bind the atlas to
at least 1,800 retained control vertices and normalized source-path length 5.20; v32
contains 1,863 vertices over length 5.330748. Bind all nine explicitly widened trunks to
their reviewed widths so a later simplification cannot silently undo the user's river
readability requirement.

As with relief, a world-total drainage count can conceal a locally emptied basin. Bind
overlapping normalized windows for the northern basins, the Anduin system, White
Mountains, and Mordor/Gondor. Each window independently enforces minimum source controls,
retained vertices, and normalized path length. Preserve the 24 parser-safe engine trunks
plus 76 terrain/material feeders; these regional floors validate source density without
weakening the installed affluent-graph constraint.

## 2026-08-01 — Reject widened source relief after live review

The first source-field live candidate preserved the correct Ardacraft crest placement but
used exponent 0.82, expanding every nonzero lower response. Real EU5 views at Gundabad,
Erebor, Mordor, Morannon, and Dunharrow proved physical relief and exact branching but
still read as broad high hills. Retain those screenshots as rejection evidence and do not
accept that vertical profile.

The v31 replacement used exponent 1.38 and passed load/smoke, but live evidence rejected
it: its final multiplicative curve still raised the middle half of every source envelope.
Keep Orodruin's dedicated cone, but replace the generic final transform with a convex
profile and contract source relief at exponent 1.90. Reduce polygon-footprint lift so Arda
Maps polygons remain low foothill bounds rather than a second mountain body. Validation
must bind both high terrain and steep upper-massif gradient density; broad high-area
counts alone are forbidden because they reward the rejected hill/plateau geometry. The
final height field must continue to contain zero clipped samples; coast and source range
placement remain unchanged. Static conformance must also retain at least 93% of the
Ardacraft response at or above 0.70 as generated relief at or above 0.50, and at least
99% of generated high-ridge pixels inside a ten-control-pixel source-support envelope.
v32 records 93.3855% core coverage and 99.5973% source support.

The exact Arda Maps `point_mount Gundabad` is the summit, not the pass. v31 placed the
saddle at that point and physically suppressed Mount Gundabad. Preserve the summit and
put the narrow gameplay saddle at the already reviewed north-east approach
`[0.506471, 0.097215]`, radius 0.0040. That point already terminates on main-component
land, so the former explicit corridor is unnecessary. Bind this separation in
cartographic validation.

Erebor's previous shared-landmark anchor `[0.599699, 0.137606]` is rejected because the
live camera centred roughly 40 final-height pixels from the true summit. Align the
settlement, cartography target, and ERE realm seat with exact Arda Maps
`point_mount LonelyMountain` `[0.603783, 0.145042]`; retain the compact isolated-peak
relief profile. This is a correction to a stronger source, not permission to move other
political borders before terrain is final.

## 2026-08-01 — Compact Gundabad's crown without moving its source ranges

Reject v32's generic size-class named-peak envelope at Gundabad after the first correctly
framed live close view showed a range-sized mesa cap. Preserve exact Arda Maps
`point_mount Gundabad` `[0.502345, 0.102487]`, the Misty/Grey Mountains junction beneath
it, and the separate north-east saddle. Replace only the redundant named-peak overlay:
radius 0.0071 becomes 0.0045 with a `chain_peak` profile whose compact exact-centred core
sits inside small irregular shoulders. Bind the radius/profile in the cartography audit.
This is not an isolated-mountain treatment like Erebor and must not sever either chain.

Changing the relief mask also deterministically changes the weighted location tessellation
at this pre-M2 stage; the resulting 298-port world is a coherent regeneration, not a
terrain-only byte patch. Freeze topology only after the physical atlas is accepted, as
required by the M2 work order.

## 2026-08-01 — Restore narrow named-range continuity after v33 live review

Retain Ardacraft Heightmap V2 as the exact crest and secondary-branch placement authority,
Arda Maps as the outer range-envelope authority, and named Arda Maps points as summit
authority. Live v33 evidence accepts the compact Gundabad crown, isolated Erebor, and
Orodruin components but rejects the Ered Lithui/Ephel Duath around Morannon and the White
Mountains near Dunharrow because their source-correct relief still renders too low and
green. The fault is continuity strength, not placement: the blanket 18% residual weight is
too weak to carry long named chains through the renderer.

Replace that blanket weight with reviewed range-specific continuity values: 0.40 Misty
Mountains, 0.38 Grey Mountains, 0.34 Ered Luin, 0.48 White Mountains, 0.50 Ephel Duath,
0.50 Ered Lithui, 0.46 southern Mountains of Shadow, 0.32 Iron Hills, and 0.28 Mountains
of Mirkwood. Narrow the residual broad/body/spine kernels from 2.00/1.05/0.28 to
1.50/0.82/0.20, and shift their coefficients from 0.18/0.40/0.42 to 0.12/0.32/0.56.
Bind every value in static cartography validation. This restores tall, connected named
ranges without widening or relocating their source geometry, and it does not authorize
political-border work before the physical atlas is accepted.

Global source-conformance averages are insufficient because a strong northern score could
conceal a locally broken Mordor or White Mountains. Bind normalized equal-scale windows
for the northern ranges, Erebor, White Mountains, and Mordor, and enforce independent
strong-core coverage plus high-ridge source-support floors in each. Store the measured
values and thresholds in `control_manifest.json` so future sessions can identify which
theatre regressed rather than accepting a good world average.

## 2026-08-01 — Reject range-axis continuity as a sufficient renderer fix

Retain v34's source-correct per-range continuity weights and narrower residual kernels:
they improve the offline field, preserve Gundabad/Erebor/Orodruin, and are protected by
the new theatre audits. Do not accept them as the complete live solution. Exact-fingerprint
smoke and a fresh Observer prove v34 loads cleanly, but valid reset views still render the
Morannon and Dunharrow theatres as low green relief. The remaining fault therefore lies
after placement—in final height response, pass suppression, and/or terrain-material
classification—not in missing range geometry.

For v35, trace exact source, ridge, pass, final-height, slope, and material values around
both locations. Preserve the Morannon and Dunharrow as strategically low routes, but raise
and expose their adjacent source-backed flanks so each reads as a pass through a tall,
jagged range rather than a depression in rolling hills. No global height increase and no
movement of source ranges or pass centres is permitted.

## 2026-08-01 — Correct pass shape and material exposure without moving cartography

Retain every Arda Maps summit/pass coordinate, every Ardacraft relief sample, and v34's
reviewed secondary range axes. Correct the two live failures downstream. Paths of the
Dead crosses the east-west White Mountains, so its depression is narrow along that range
and elongated north-south across it. Cirith Gorgor opens north-west/south-east at the
Ered Lithui/Ephel Duath corner, so its depression follows that crossing and preserves the
two enclosing arms. Bind those two orientations in cartography validation; leave all
already accepted pass profiles unchanged.

Raise the exact hash-pinned Ardacraft crest field by 1.28 after its 1.90 contraction.
Do not raise the secondary axes globally: the attempted stronger axes failed the source
support gate, especially in Mordor, and were rejected. Expose earlier dark-rock and rock
materials only where the reviewed White Mountains/Mordor range axes and real physical
height overlap. Keep the pass floors below the highland gate. Add independent physical
height and material-coverage contracts around Dunharrow and Morannon so a continent-wide
average cannot hide another green bowl.

Anchor passability is a topological contract distinct from visible summit relief. When a
mountain anchor requires an access carve, connect it to the nearest land component proven
to contain at least 2,048 control cells rather than the nearest nominal land pixel. This
prevents Gundabad from becoming a one-location island inside a green mountain pocket
without lowering or relocating its accepted crown.

## 2026-08-01 — Gate stronger range continuity through exact source support

Reject v35 as the visual mountain solution despite green validation and smoke. Valid
reset live frames prove that its increased exact crest response remains too fragmented at
renderer scale around Morannon and Dunharrow. Retain its oriented saddles, material rules,
and accepted landmark components.

For v36, strengthen only the four still-failed severe ranges and multiply that added axis
response by a softly dilated binary support field derived from Ardacraft relief >=0.15.
This makes the reviewed axes continuity guides inside measured source ranges rather than
independent height authorities. Bind exact gains in cartography audit and retain every
existing theatre-support floor. If the generated high ridge leaves source support, reject
the candidate; do not relax the floor.

## 2026-08-01 — Reject v36 live plateaus and rebuild the source profile

Accept v36 only as load proof. Corrected exact-fingerprint smoke is clean and a fresh
Observer load succeeds, but controlled regional/close pairs reject its visual result at
Gundabad, Morannon, and Dunharrow. The root causes are downstream construction choices,
not missing or movable cartography: a 640×513 four-bit source was bicubic-expanded; relief
normalization clipped every control sample above 36,000 even though the field reaches
40,800; and wide axis/material contracts rewarded large high or exposed areas.

For v37, double the numeric source reduction to 1280×1026 and five-bit precision. Keep
Arda Maps envelopes, all peak/pass coordinates, and Ardacraft branch placement fixed.
Separate restrained foothills from a strongly convex upper-arête response, normalize at
the real control maximum, and concentrate supported named axes into narrow spines. Add
compact source-supported shoulders beside the two oriented strategic passes while keeping
their saddle floors low. Replace one-sided minimum-area tests with bounded-area and steep-
gradient contracts so both green bowls and broad plateaus fail deterministically.

The material layer follows the same rule. Mordor's volcanic interior is broadly dark, but
its silhouette must be the source-range enclosure rather than a Mount Doom-centred oval.
Ordinary Gorgoroth ground may not become a light-grey slab, and high volcanic crests may
not be overwritten to one uniform dark channel. Terrain-cache algorithm changes advance
the generator version so a source-hash shortcut cannot silently retain stale paint.

## 2026-08-01 — Make New Game and G: runtime identity fail closed

The first v36 fresh-world attempt clicked Continue's lower edge because the hard-coded
normalized y coordinate no longer matched the captured release-layout centre. Its
incompatible-save/Continue-as-Observer modal is inadmissible as map evidence. Move the
click to the measured New Game centre, require post-click pixel classification, and press
Escape before retrying any retained menu so a modal cannot poison the next bounded click.
The independent Load Game panel guard remains fail-closed.

Likewise, an empty `mod_dir` must never pass an existence check as the current repository
(`Path('')`). Before smoke, repair the runtime link whenever the mod path is empty/missing
or the configured user directory differs from `G:\endore_user_data`. This keeps one-at-a-
time behavior unchanged while preventing a deferred shared-lease run from later testing
the default C: user directory or vanilla state.

## 2026-08-01 — Let source-native relief replace redundant synthetic mountains

Reject v37 after exact smoke and a fresh HUD-proven Observer: it loads correctly, but its
hand axes, Gaussian pass flanks, and named-peak lobes still sit on top of Ardacraft's own
relief and create broad slabs/tablelands. Treat the 1280×1026 five-bit numeric field as the
physical range authority. Synthetic axes/flanks/peaks are opt-in fallbacks only when a
reviewed source gap exists; currently only Mindolluin and Irensaga require compact jagged
summits. Keep Arda Maps polygons as low footprint envelopes, not height plates.

Direct shared Ardacraft markers supersede least-squares Arda coordinates where available.
Move Erebor to the direct marker `(0.599699, 0.137606)` so the hold and Lonely Mountain
coincide, and align the Morannon pass to the direct fortification marker
`(0.609732, 0.529449)`. Retain Dunharrow as a low route below its source wall. Use a cubic
68,000-unit upper-arête response to collapse painted shoulders without lowering exact
crests; narrow Orodruin's apron/cone/crater instead of adding more amplitude to its mesa.

`m2_world.py` must generate controls as its first stage. The old chain regenerated every
downstream artefact while silently consuming committed control rasters after control-code
changes. Making the dependency explicit ensures write/check cannot mix relief revisions.

## 2026-08-01 - Reject v38 mesas; retain native relief without saturation

Accept v38 as clean load proof only. Its exact fingerprint passes paired smoke and a
fresh Observer start, but valid reset frames show that 1280x1026 five-bit samples become
renderer-scale caps. Relief modulation clipped high samples to 1.0, while Mount Doom
exceeded the generic final normalizer; both paths destroyed summit variation.

For v39 retain the pinned Ardacraft warm-rock numeric response at native 2500x2003 and
eight-bit precision. Store it as zlib/base85 numeric data rather than source art, and bind
both field and file hashes. Modulation may lower shoulders but may never raise or clip a
high source sample. Enforce a bounded 45k+ sample count and maximum flat-cap fraction.

Canonical summit points may receive compact final-resolution profiles because they bind
named peaks rather than invent range geometry. Erebor uses the direct Ardacraft marker
and remains isolated. Mount Doom receives its apron/cone/rim/crater after the generic
range transform. Around Morannon, expand only nonzero exact source samples and preserve
the low gate. Physical rock teeth remain; gameplay mountain-class fragments smaller than
eight control cells are absorbed so each cannot force a separate political location.

Mordor's ash material may not derive its silhouette from a blurred mountain proximity or
Mount Doom anchor. Rasterize the exact four source mountain polygons as a U-shaped wall,
seal only pixel-scale gaps, derive its two eastern endpoints from that raster, add one
narrow deterministic east transition, and flood-fill from Orodruin. Reject any fill that
touches the canvas or occupies outside 1–3% of it. This turns the former rounded two-lobed
blob into the actual Ered Lithui/Ephel Dúath/southern Mountains of Shadow enclosure.

## 2026-08-01 - Reconstruct continuous relief instead of color shelves

Reject v39 despite its exact smoke and fresh load proof. Installed vanilla terrain above
45k has predominantly continuous gradients (77% of samples below 512 units), whereas
v39's double-convex transform forced median/upper gradients of roughly 3,300/7,600 and
turned Ardacraft colour bands into vertical shelves. Static mountain validation must now
bind a vanilla-calibrated gradient interval as well as altitude and coverage; it must fail
both broad featureless hills and excessive cliff gradients.

The pinned Ardacraft warm-rock response remains the placement authority, but raw colour is
a crest locator rather than a height field. Reconstruct range bodies and shoulders from
4/12/18-pixel source-native convolutions while retaining 22% of the exact jagged core.
Apply only a restrained gamma at control scale and one gentle final altitude response.
This preserves source branches and intermediate relief without shipping source artwork.

At Morannon reconcile the few missing low-colour pixels with the Ardacraft drawing layer:
join the direct gate marker to the nearest unambiguous Ered Lithui and Ephel Duath source
crests using two narrow audited traces, then apply the existing oriented saddle carve.
This is a source reconciliation, not permission for a radial flank or relocated wall.

Do not stamp source-backed named peaks with range-sized radial bodies. Exact Arda Maps
summits may receive only a tiny final-resolution tooth; Gundabad is already owned by the
source junction, Erebor retains its specialized isolated massif, and only Mindolluin and
Irensaga retain larger source-gap profiles. Severe rock material follows reconstructed
source crests rather than the wider legacy hand axes.

## 2026-08-01 - Reject v40 hills; calibrate an intermediate half-canvas relief band

Treat v40 as clean load proof, not visual acceptance. Its installed-vanilla gradient
distribution was too low for ENDORË's 8192x4096 height source: exact ranges became grassy
uplands, Erebor a weak regional hill, and Morannon a low V. Do not restore v39's raw colour
shelves. Tighten the same pinned numeric field to a 3/8/15-pixel reconstruction, apply one
moderate gamma, and require the final upper-massif gradient distribution to lie between
the two rejected extremes.

Named-point reinforcement is allowed only as compact final-resolution crowns at the exact
audited coordinate. Narrow Erebor rather than raising its broad apron; restore Gundabad's
canonical prominence at its measured junction; keep Cirith Gorgor low while raising only
the two drawing-confirmed hinge arms. Terrain material must follow the new physical crests,
with bounded exposed/rock fractions so taller relief cannot recreate grey slabs.

## 2026-08-01 - Decode Ardacraft summit colour; remove synthetic point compensation

Reject v41 despite clean validation, smoke, and fresh load proof. Red-minus-green is not a
complete elevation proxy for Ardacraft: it retains brown mountain shoulders but discards
the pale neutral pixels used for the highest jagged spines. Decode both signals from the
same hash-pinned raster, with colour/water exclusions, before any convolution.

Remove the ruler-straight Morannon hinge traces and ordinary source-backed named-point
teeth. They compensated for the missing summit signal but visibly manufactured geometry:
straight walls at Cirith Gorgor and disconnected spikes near Dunharrow. Preserve only
specialized profiles whose source role is independently justified: isolated Erebor,
canonical Gundabad, and the Mindolluin/Irensaga source gaps.

## 2026-08-01 - Reject v42 shoulder mass; reserve height for true arêtes

Treat v42 as clean fresh-load proof, not visual acceptance. Its pale-summit decoder fixed
missing source information, but compositing a 1.18 gain after the control gamma still
promoted too much warm upper shoulder. Static source coverage therefore measured the top
8% of the response while live EU5 displayed broad rock carpets and rounded mounds.

For v43 define source core as the >=0.92 native response and translate the complete field
with an ungained 2.25 exponent. This preserves exact maxima while sharply lowering broad
shoulders. The source coordinates remain binding; neither hand ridge axes nor synthetic
Morannon lines return. A small radial theatre weight may amplify only pre-existing high
relief around Morannon, never create relief on a low source sample, so Cirith Gorgor stays
open and the two irregular source walls become taller.

Erebor is the exceptional de-duplication case: Ardacraft's painted mountain and direct
canonical marker encode one Lonely Mountain a few terrain samples apart. Suppress the
overlapping local raster body and author one compact final-resolution cone at the direct
marker. This is not permission to move or duplicate any other named summit.

## 2026-08-01 - Reject v43 smooth walls; serrate only inside source mass

Accept v43's single Erebor and compact Orodruin profiles, but reject its long-range live
presentation. A narrow two-dimensional source footprint does not guarantee readable
three-dimensional relief after EU5's shallow half-canvas projection and political tint.
The source-aligned walls still need stronger along-range summit/gully variation.

For v44 preserve the entire v43 horizontal model and increase only deterministic signed
folds and sparse positive summits multiplied by the existing mountain-strength field.
No noise term may create a mountain where the source model has no massif. Expand the
static upper-gradient ceiling only enough to admit the new 2,304/3,283 p75/p90 response;
keep it materially below v39's rejected 5,428/7,561 shelf distribution.

## 2026-08-01 - Reject v44 and calibrate against matched installed-vanilla views

Reject v44 despite complete regeneration, green validation, exact zero-new-line paired
smoke, and a fresh HUD-proven Observer. Increasing deterministic serration inside the
source footprint did not make the long ranges read as tall mountain chains; it mostly
added isolated exposed patches to the same broad low masses. Preserve the accepted single
Erebor and compact Orodruin profiles, and do not move any source-pinned coordinate.

Before changing v45's vertical or material response, capture representative installed
vanilla mountain systems in the same release-layout window and at the same camera tilt and
zoom steps used for ENDÓRË. Measure their visible range width relative to nearby location
cells, crest density, height contrast, and snow/rock exposure. Installed files and live
renderer evidence outrank guessed numeric targets; v45 must translate those measured
ratios onto the existing Arda geometry rather than amplify heights blindly.

## 2026-08-01 - Reject v45 native-frequency corrugation and threshold-wide material

Treat v45 as successful fresh-load proof and failed renderer calibration. Its
high-frequency signed height field improved static crest counts and Gundabad cap ratios,
but the real q64 renderer converted that signal into repeated terrace/facet bands around
Dunharrow. Its wider global exposure thresholds likewise satisfied bounded fractions
while producing disconnected rock blocks and a regional pale carpet at Gundabad. Static
gradient and local-fraction gates are necessary but not sufficient when spatial frequency
and material connectivity are unconstrained.

For v46 retain Gundabad's successful local shoulder contraction and the accepted Erebor
and Orodruin exclusions, but remove v45's native-frequency height field. Do not solve the
live rejection by raising the global ceiling, lowering cache precision, or broadening
altitude thresholds. Range arÃªtes must be smooth continuous source-aligned forms at a
frequency the q64 renderer can resolve; rock/snow must be feathered along those physical
forms and explicitly reject disconnected blocks and broad caps. Morannon may paint only
the source-backed physically high arms around the low canonical saddle.

## 2026-08-02 — Protect canonical forest density across every renderer LOD

Owner close-view review rejects the 2,038,645-transform renderer budget as visibly sparse
in Mirkwood and Lothlórien. The defect is not the source woodland boundary: both forests
already use the hash-pinned Arda Maps polygons. It is the derived object distribution.
The earlier generator protected a few forests only in the high-detail layer, gave
Mirkwood no named-zone contract, and allowed the ordinary river dilation to consume most
of narrow woodland polygons. Medium and low LODs therefore thinned abruptly at normal
camera distances even where the biome remained dense forest.

Use a bounded 3,057,385-transform budget with the release-safe 6,004-location topology.
This is 30% of the installed 10,193,212-transform population and remains below the
rejected 4,077,285-object/12,104-location pair. Increase high LOD by 25% and medium/low by
75%, then bind Mirkwood, Lothlórien, Fangorn, Old Forest, and Ithilien independently at
all three LODs. Preserve broad river readability globally, but narrow the extra bank
clearance inside named dense forests and retain only the authored channel clearance in
Ithilien's river-following strips. Source polygons, river pixels, political locations,
and gameplay vegetation remain unchanged.

Lothlórien must not inherit Mirkwood's conifer mixture. Reserve two installed vanilla
light-trunk, full-canopy oceanic tree meshes for every Lothlórien transform and exclude
pine there at all LODs; retain the exact four-object retail renderer ABI. This is a
spatial species assignment using shipped EU5 assets, not invented woodland geometry or a
new texture. Fresh live evidence and the next paired smoke remain mandatory before the
candidate can be accepted.

## 2026-08-02 — Replace nearest-seat political sprawl with audited source claims

Reject unrestricted nearest-capital allocation as the final political model. It made
Lothlórien cross into the Misty Mountains, expanded Dunland into a large rectangular
block, left the Iron Hills as a one-cell placeholder, and assigned ordinary Ithilien to
Mordor. Preserve nearest-seat scoring only inside each realm's reviewed regions and, for
well-attested realms, inside explicit equal-scale source-side envelopes derived from
Arda Maps, Ardacraft, and canonical physical frontiers.

Keep capitals, named realm anchors, and occupied TA 3018 operational sites pinned before
the wilderness mask. Make all other Ithilien cells deliberately wild. Expand the Iron
Hills candidate region only enough to form its source-side cluster. Generate a complete
5,200-land-location CSV ledger and JSON summary containing pre-correction exceptions,
final bounds, forced anchors, contract violations, distance, and connected components.
Validation must reject every envelope violation, any lower-confidence regional claim
beyond the anti-sprawl ceiling, and fragmentation of compact source-side realms.

Do not create small factions merely to consume neutral land. The existing 38-realm roster
already includes attested small powers and communities; future additions require a
distinct TA 3018 controller and a geographic improvement that can be defended in the
canon ledger.

## 2026-08-02 — Render the complete source drainage without fabricating parser graphs

Replace the flat 96-strength supplementary treatment with a reviewed hierarchy of named
branches, named tributaries, unnamed trunks, branches, and feeders. Every class retains
its exact hash-pinned Arda Maps linework but receives bounded incision and material width
below the engine-major threshold. Keep minor material growth nearly uniform because the
source's stored line direction is not consistently headwater-to-mouth; downstream palette
growth remains reserved for independently serialized major rivers.

Promote Lefnui and Serni to independent indexed EU5 channels because their exact source
courses reach source water with only sub-control-pixel coastline contact fixes. Do not
force Sirith or the three-part Lhûn Y into independent source-to-water lines: that would
require either a fabricated long extension or a custom junction layout already rejected
by installed build 24187685. Preserve Lhûn as one strong northern trunk plus its southern
source branch, Sirith as a strong named physical channel, and all eleven Ethir Anduin
parts as physical drainage. Remove the duplicate source copies of Harnen geometry 8,
Morgulduin geometry 14, and lower-Anduin geometry 71 parts 11–14.

The resulting contract is 102 non-duplicated controls, 76 terrain-only controls, 26
non-terrain controls, and 12 independent indexed channels. Validation binds every
river's source, the hierarchy balance, major widths, basin minima, independent-channel
count, exact Ethir coverage, and absence of duplicate source segments.

## 2026-08-02 - Make physical source overlap authoritative for woodland polities

Reject an axis-aligned envelope as sufficient political evidence wherever a controller is
defined by a canonical woodland. Retain envelopes only as coarse search limits. Assign
ordinary Lothlorien, Fangorn, Druadan, Woodland Realm, Woodmen, and Dol Guldur locations
only when the complete generated location substantially overlaps the corresponding
hash-pinned Arda Maps forest mask after a small renderer-independent contact tolerance.
Reject one-pixel tangencies, audit every forced exception, and require the compact result
to remain connected. Use a reviewed lowland polygon for Dunland because no single biome
mask defines it. An artificial internal region seam may not override the physical Mirkwood
polygon; southern source-overlap cells belong in Dol Guldur's candidate set.

Do not add a faction simply to smooth a border or consume wilderness. Mirkwood already has
distinct Woodland Realm, Woodmen, Dol Guldur, Rhosgobel, and Beorning controllers. A new
tag requires independent TA 3018 political evidence and must improve source fidelity.

## 2026-08-02 - Densify named forests by redistribution, not runtime inflation

Keep the proven 3,057,385-transform ceiling and the existing renderer ABI. Increase the
relative all-LOD weights of Mirkwood and Lothlorien while simultaneously preserving hard
Fangorn, Old Forest, Ithilien, and named-zone floors. Bind the final per-LOD census so a
future global-count-preserving change cannot make either owner-rejected forest sparse
again. Lothlorien continues to exclude every pine and generic billboard variant.

## 2026-08-02 - Separate climate materials from vegetation eligibility

Treat tundra as an open climate surface, not a forest class. Keep biome 5 eligible for a
small deterministic population of installed arctic conifers, but enforce per-LOD minimum
and maximum bounds across the complete tundra envelope. Preserve the fixed global object
budget so removing false northern woodland increases detail in source-authored forests.

Reject both attempted Harad material redistributions on installed build 24187685. Live
v44 evidence resolves earth/sand as green ground with pale islands; live v45 evidence
resolves rock/sand masks as enormous dark blotches. Restore the complete proven v43
material cache and source with no surviving diff. Future Harad/Forodwaith material work
requires a materially different renderer mechanism, not another binary broad-noise mask.
Do not alter source climate polygons or horizontal relief to solve a material-channel
defect.

## 2026-08-02 - Reject native square carriers for sub-location lakes

Keep the systematic ten-key material-pond policy. The retail lake object is technically
mod-addressable, but two fresh live variants prove that its unit plane exposes a blue
rectangle instead of conforming to the exact source basin. Lowering its relative height
from 0.42 to 0.10 and tightening its coverage does not change that geometric limitation.
Remove every experimental transform and restore the exact Earth-object quarantine. A
future lake presentation route must supply polygonal water without turning a complete
runtime location into engine water; another scale/offset probe is not materially new.

## 2026-08-02 - Keep only source-clipped sparse rocks from the climate-scenery probe

Activate the exact retail `generic_rock_generator_{high,medium,low}.txt` renderer layers
with 16,000/10,000/10,000 Arda-authored `sm_rock_a_01_mesh` transforms. Every placement
must remain inside source climate biomes 8, 9, or 10, every biome must retain at least
five percent of each LOD population, and generated records must keep locality-preserving
serialization. Live Mordor/Harad evidence shows this layer as sparse, unobtrusive grey
stone rather than a new terrain blanket.

Reject and quarantine the simultaneously audited palm and grass families. Zero-palm and
zero-grass fresh-game A/Bs prove that the repeated southern green clumps came from the
retail grass-test family, while the sparse palm layer added no readable localized value.
Remove both sets of bins and make stale-output detection enforce their absence. This
decision changes renderer detail only; it does not alter any source climate polygon,
height, coast, river, location, or political assignment.

## 2026-08-02 - Disposition every detached political component

Upgrade the complete 5,200-land-location ownership audit to schema 3. Every political
component beyond a realm's primary connected body must now be either anchored by an
attested forced site or match an exact reviewed member set with a physical explanation.
Any new or changed unclassified component fails validation. Do not use generic border
smoothing: it would erase real islands, divided coasts, mountain fastnesses, and hidden
valleys along with actual allocator specks.

Apply sixteen explicit cell repairs found by the full-raster review: two Shire outliers
become wild; two south-of-White-Mountains Rohan cells return to Gondor; one Belfalas coast
cell joins Dol Amroth; one Long Lake cell joins Esgaroth; two Beorning/Goblin groups are
put on their correct vale/mountain sides; three southwest Rhûn cells join contiguous
Dorwinion; three stranded Lindon mountain cells join the Blue Mountain holds; and one
unattested remote Lindon island becomes wild. Preserve the separate Gondorian Tolfalas
component and every other recorded barrier split. Add no faction without distinct TA
3018 sovereignty evidence.

## 2026-08-02 - Replace proof-era eastern climate envelopes with source-native biomes

Reduce the hash-pinned Ardacraft biome atlas into detailed Brown Lands, Rhûn steppe, Near
Harad scrub/woodland, and Far Harad arid control components. Ship only transformed and
simplified numeric rings plus provenance and conformance counts; keep the downloaded
atlas quarantined. Continue Rhûn and Harad through ENDÓRË's crop edges only with explicit
organic judgement polygons. Apply Mordor ash last so the source-enclosed basin remains
authoritative. Reject any return to the old eight/seventeen-vertex proof polygons, oval
climate masks, or straight artificial climate edge.

## 2026-08-02 - Bind political repairs to physical witnesses, not generated IDs alone

A generated location key is insufficient evidence after any density or topology change.
Each reviewed political repair must also bind the expected source region, a tight
normalized coordinate window, and—unless becoming wilderness—the destination realm's
authored claim contract. Validation fails immediately if any witness moves. Re-audit and
replace all component member sets after a legitimate reseed; never carry an obsolete
allowlist forward, disable the component gate, or smooth every detached component.

## 2026-08-02 - Raise the forest budget only on the proven 6,004-location topology

The fresh v79 close audit overrides the earlier fixed 3,093,385-object presentation
budget: Mirkwood still reads as a loose park at ordinary play zoom. Raise the complete
corpus to 3,493,385 transforms, still below the rejected 4,077,285-object experiment,
while retaining the release-safe 6,004-location world. Increase installed-tree canopy
scale and named-forest interior weighting at all LODs; do not change a source forest
boundary, river corridor, terrain material, or political cell to fake density. Preserve
independent Fangorn, Old Forest, Ithilien, Mirkwood, and Lothlorien census floors and the
light-trunk-only Lothlorien species contract. Fresh-game and performance evidence remain
mandatory before acceptance.

The first v80 real-game calibration rejects the wide-canopy oceanic variants for
Lothlorien: density improved, but their crown mass remained too dark and generic. Keep
the same deterministic positions and counts, but use the installed slimmer light-trunk
oceanic variants for Lothlorien only. Mirkwood retains its mixed conifer/broadleaf mesh
population. This is a shipped-EU5 mesh selection, not a new asset or source-boundary
change.

## 2026-08-02 - Contract every realm and leave unattested land wild

Reject the remaining free-sprawl political allocator. Every realm must have a source
forest, irregular polygon, or reviewed physical envelope in addition to its region and
capital. Intersect woodland source masks with separate internal theatre partitions for
Lothlorien, Woodland Realm, Woodmen, and Dol Guldur. Replace wall-to-wall Harnendor,
Harad, Khand, and Rhun expansion with conservative irregular envelopes around their
attested or explicitly invented seats. Prefer wilderness buffers to invented cadastral
certainty. Keep the 38-realm roster unchanged: smaller factions are welcome only when a
distinct TA 3018 controller improves lore fidelity, never as a device for consuming
neutral cells. Validation must continue to reject every contract violation and every
undispositioned political component.

## 2026-08-02 - Use dedicated native-material channels for continuous climate

Keep the single `endore_dynamic_land_biome` across every playable land location; it is the
proven protection against hard location-cell climate seams. Repurpose its otherwise-unused
palette slots 8 and 9 as installed `sediment_dark_01` tundra and
`sediment_orange_01` steppe, and use installed `sand_rocks_variation_01` for Far Harad's
arid core. Feather only the source-envelope boundaries by distance. Reject random binary
mixtures, per-location biome templates, and any return to v44/v45's green/pale islands or
large dark blotches. Mordor ash keeps final material precedence. This is a renderer
presentation decision; it does not alter the pinned Ardacraft climate geometry, coast,
rivers, relief, or political ownership.

## 2026-08-02 - Protect Old Forest density without enlarging it

The v81 live audit proves that the prior Old Forest transform floor is visually
insufficient. Reweight the fixed global tree corpus inside the exact naturalized Old
Forest source polygon at every LOD and preserve all unrelated random streams with a stable
placement seed version. Do not enlarge the forest mask, change nearby ownership, or infer
that Bucklebury's fields and roadward edge should be continuous canopy. Acceptance depends
on both the complete named-mask census and source-core live evidence.

## 2026-08-02 - Strengthen physical drainage without reopening the rejected parser graph

Keep all 102 non-duplicated Arda Maps courses and the installed-safe 12 independent water
channels. Do not promote the 14 joined named tributaries or 76 other physical courses by
repeating the custom affluent graph already rejected by build 24187685. Instead, make
terrain-only drainage hierarchy-aware in the material cache: named courses receive a
0.82/four-pixel calibration and unnamed courses 0.72/three pixels, while actual engine
rivers retain 0.62/two pixels. This preserves exact source geometry and load safety while
improving regional legibility. Treat rocky physical incision as an interim honest renderer
distinction, not as completion of the river system or permission to close M2.

## 2026-08-02 - Represent sub-location lakes with one exact terrain channel

Keep Mirrormere and the nine other source lakes below the 64-pixel engine-water threshold
as continuous physical land, because engine-water host locations and the installed square
lake carrier both visibly destroy their authored outlines. Reserve one otherwise-unused
dynamic-biome channel for a cool still-water material derived deterministically from the
hash-pinned installed `dirt_ponds_01` diffuse, paired with vanilla's unmasked level normal
and glossy properties. Paint only the exact lake-biome cores, restore their precedence
after river composition, and retain the feathered bank. Reject the first muddy live colour
calibration and keep the cooler second calibration proven by the irregular Nindalf island
cluster. This is a supported 2D terrain-material treatment, not a new mesh or a claim that
tiny ponds have gained engine-water simulation.

## 2026-08-02 - Bind strategic regions to physical frontiers

Replace the remaining broad coordinate strips at four proven seams. Mordor follows a
reviewed irregular ring inside the source-pinned Ered Lithui/Ephel Duath enclosure;
Minas Morgul remains geographically in Ithilien and Morannon on the Brown Lands hinge,
while Barad-dur, Orodruin, Gorgoroth, Lithlad, and Nurn belong to Mordor. The Misty crest
bends between Rivendell and the Angle instead of using one vertical cut. Dale, Esgaroth,
and the isolated Erebor theatre resolve before the Grey Mountains. Rohan ends north of
the White Mountains, placing Erech on Gondor's side. Bind these distinctions to named
anchor assertions and fail on every undispositioned political component.

Erebor no longer claims the Grey Mountains merely because its capital previously fell
into that technical strip. One east-of-crest cell beyond compact Goblin-town is
deliberately wild rather than retained as a one-cell political island. Keep the 38-realm
roster unchanged absent distinct TA 3018 control evidence.

## 2026-08-02 - Isolate smoke graphics from the player profile

The smoke harness may continue using its fast terrain-disabled profile, but it must
snapshot and restore the player's `pdx_settings.json` around the complete leased smoke
transaction. Provide a separate `gamedriver.py profile visual` command that restores
3D terrain and visual-map quality without overwriting personal audio, display-mode, or UI
choices. A running EU5 process normally blocks profile mutation because the game can
overwrite the file on exit.

## 2026-08-02 - Render the complete source drainage as nested water cores

Keep the installed-safe river graph at twelve independent channels; build 24187685 has
already rejected the custom affluent endpoint grammar. Advance upper and lower Anduin
through palette widths 4, 5, 11, and the installed maximum 15 earlier in their courses,
but retain every other source-backed affluent outside that parser graph.

All 102 non-duplicated Arda Maps courses retain their exact incised height paths. Render
each course with a narrow nested `endore_still_water` core derived from pinned vanilla
terrain assets: roughly two to three source pixels for ordinary trunks, branches, and
feeders, growing to five or six for the Great River. Reject v49/v50 whole-band water and
v51's attempted outer blend because live A/B tests prove that any river-material bit is
rendered as dominant full water rather than a soft wet bank. The surrounding source
valley remains dry physical terrain, which keeps both banks readable.

These additional physical water cores are terrain presentation only. They do not claim
navigability or engine river-graph simulation for the joined courses, distributaries,
and tributaries that the safe twelve-channel raster cannot serialize.

## 2026-08-03 - Bind evidence cameras to localized source anchors

Never use raw generator placeholders such as `Land 4390` as finder evidence after
localization. Resolve every camera query against the actual committed map localization,
then bind the resolved location key to its expected normalized source coordinate and
strategic region. A finder success alone is not evidence: build 24187685 can silently
center an unrelated first result for a stale query.

Keep the full-map hard reset after establishing finder context. Frame Mordor with
Morannon as the regional anchor and Barad-dur as the close anchor so the next atlas shows
both the northern gate theatre and the ash interior without treating camera direction as
terrain geometry.

## 2026-08-03 - Bind drainage evidence to courses and finder-relative zoom

Require every hydrology camera to lie within 0.010 normalized units of the exact
source-backed river it names, in addition to the localized location, coordinate, and
strategic-region contract. The former Field of Celebrant target actually lay on the
Limlight; retain it as a Limlight view and use Westbank Heights for the true Celebrant.

Build 24187685's finder establishes a maximum-close 3D camera as a side effect. Treat a
six-detent zoom-out as political/regional orientation and a one-detent zoom-out as the
binding close 3D terrain view. Do not hard-reset to the full map after finder focus when
capturing physical close evidence. Preserve selective exact-slug reruns so a single
feature can be recalibrated without repeating the whole atlas.

## 2026-08-03 - Render river cores at native virtual-texture resolution

Keep the general material source at its release-safe 8,192×4,096 resolution and preserve
every reviewed river width and source course. Its nearest sampling onto EU5's
65,536×32,768 virtual surface expands each binary river pixel into an 8×8 block, producing
visible tooth-like banks. Generate only the one-bit river core at the full virtual
resolution and replace the coarse channel-6 bit in mip levels 0–3 during tile baking.

Retain the underlying dry material below the coarse river bit so refined edges expose
valid terrain rather than empty cache pixels. Preserve exact still-water pond precedence.
This is a sampling-resolution correction, not permission to widen rivers, add uncited
courses, alter height incision, or promote physical affluents into the rejected engine
river graph.

## 2026-08-03 - Bind physical evidence to feature-specific cameras

Do not use one generic finder-relative zoom pair as visual evidence for every physical
layer. In build 24187685, forest objects disappear one detent before the finder-created
maximum-close camera even though terrain relief and river material remain visible. Keep
regional frames as orientation evidence, use maximum close for Old Forest and Mirkwood
objects, and retain one-detent close views for relief, materials, coasts, and rivers.

Replace the inconclusive Dol Amroth sea-cell camera with the unique localized Edhellond
land location. Replace the Mordor interior close camera with the exact Orodruin landmark,
while Morannon remains the regional gate anchor. Every replacement stays bound to its
committed location coordinate and strategic region. Reject v91 frames whose camera scale
hid the feature under judgment; do not reinterpret them as a terrain regression.

## 2026-08-03 - Freeze the source-complete river hierarchy after v92 review

Treat the 102-course Arda Maps control as the complete current hydrology scope. The v90
native-bank correction and v89c/v91/v92 close physical evidence show a massive lower and
upper Anduin, substantial named trunks, narrower tributaries, and source-connected feeder
systems. Retain the current relative widths rather than widening every watercourse in
response to older pre-v52 impressions.

Do not invent decorative rivers merely to increase visible density. Every future river
change must identify the named or source-indexed course, bind the camera to that course,
and demonstrate a path, width, bank, confluence, or visibility mismatch against the
pinned Third Age source. Joined courses that cannot be safely represented in build
24187685's twelve-channel parser remain incised physical drainage with still-water cores;
this renderer distinction is not evidence that they are absent.

The apparent gap at the upper Lhûn Y is not a geometry defect: `lhun` and
`source_lhun_84_02` share the exact projected endpoint `[0.316589, 0.114628]`. Treat the
finder marker and camera occlusion as presentation unless a source-bound close view proves
otherwise.

## 2026-08-03 - Let direct owner scale review supersede v92 for Anduin only

Keep v92's conclusion that the 102-course Arda Maps network is source-complete, but
supersede its conservative Anduin visual-width judgment. Direct owner review is binding
for the reopened visual gate and found that the Great River still did not read as massive
in live play.

Generator v54 increases only the native-resolution still-water core scale from 0.22 to
0.46 on the upper Anduin and 0.44 on the lower Anduin. It does not change either source
axis, the authored control width, downstream growth, height incision, wet-bank envelope,
tributary course, confluence, or engine graph. The wider core remains materially inside
the accepted bank mask and therefore cannot restore v49-v50's whole-band inland water.

Accept the calibration only on same-camera Caras Galadhon and Osgiliath evidence: both
reaches must read as a Great River, their affluents must remain visibly subordinate, and
the fresh Observer session must retain clean playback and logs. Do not infer permission
to widen unrelated courses or add uncited drainage.

## 2026-08-03 - Reopen rendered hydrology after v93 owner review

Direct owner review rejects v93 as a final visual calibration: Anduin still reads too
small in ordinary player zoom and the network lacks sufficient visible rivers, affluents,
and feeder branches. Retain v54 as the minimum technical baseline but reopen the visible
core scale and the completeness of the source-extraction pass.

The next pass must reconcile both accepted map sources and may add a course only when it
is source-traced or otherwise lore-attested, with a bound confluence and close evidence.
The earlier prohibition on decorative drainage remains. Source completeness in a control
ledger is not a substitute for player-scale visibility.

## 2026-08-03 - Contract Isengard to Nan Curunir

Replace Isengard's rectangular 38-location envelope with an eight-vertex physical polygon
around Orthanc and Nan Curunir. The source-bound Isengard anchor remains inside; the Fords
of Isen lie south of the claim and may never be owned by ISE. The resulting 13-location
claim is connected, while the released Gap cells return to Rohan, Dunland, Fangorn, or
deliberately unclaimed land through their existing contracts.

Bind the reviewed silhouette to normalized coordinates and a range of 8..18 locations,
not generated IDs. Keep the positive ownership of the Fords open to later Rohan/Dunland
frontier evidence; only their exclusion from Saruman's compact ring-domain is permanent.

## 2026-08-03 - Curate Ardacraft affluents as connected graph paths

Use the hash-pinned Ardacraft V2 drainage overlay only as a numeric source for unnamed
physical affluents around the 102 reviewed Arda Maps courses. Do not ship the published
raster and do not add these paths to build 24187685's load-sensitive twelve-channel river
graph.

Reject v95's nearest-neighbour enlargement, v96's thresholded bilinear enlargement, and
v97's broadly pruned raster as presentation mechanisms. Although all three loaded and
ticked cleanly, they exposed source pixels as blocks, right-angle stubs, combs, and small
lattices. A technically valid cache is not sufficient visual evidence.

The durable v98 reduction uses the reviewed atlas as its seed, retains only opened and
axis-connected source drainage within a bounded 24-pixel geodesic reach, thins it, prunes
terminal noise, then keeps only a direct affluent path when it begins within four source
pixels of a reviewed course, extends at least twenty pixels from it, and contains at least
sixteen samples. Reconnect each survivor to the exact reviewed axis. The resulting 61
source paths/2,060 binary samples are reconstructed as corner-safe graph edges, simplified
to remove raster stairs, and rounded with endpoint-preserving Chaikin passes. Use the same
paths for shallow incision, narrow vegetation clearance, wet bank, and full-resolution
water core so close zoom cannot reveal a second geometry.

Increase upper/lower Anduin core scales to 0.72/0.68 and retain stronger but subordinate
class scales for reviewed trunks, branches, tributaries, and feeders. The wet-bank nesting
contract remains mandatory. This is renderer-scale hierarchy, not a claim about measured
river miles, canon names for the new paths, navigability, or engine-river status.

## 2026-08-03 - Make focused physical proofs part of the default M2 atlas

The continental nine-theatre set remains necessary but is insufficient for mechanisms
whose visibility is highly camera-scale dependent. Every default full atlas must also
capture maximum-close Lothlorien canopy and small-water views at Mirrormere and Nindalf,
plus source-bound close relief views for Gundabad and isolated Erebor. Keep these in the
same fresh renderer session and exact fingerprint as the continental pairs.

Use unique localized Coldpoint Heights for the Gundabad finder because the literal name
also matches a generated southern `Gundabad Heights`; bind the resolved location to the
audited Mount Gundabad coordinate instead of trusting finder text. Treat regional frames
as orientation only. Terrain conclusions require the corresponding close physical frame.
An unchanged payload that passes this stronger atlas should be frozen unless a named,
source-demonstrated defect appears; evidence expansion alone is not permission to churn
accepted terrain or mark the owner gate green.

## 2026-08-03 - Contract Erebor to the Lonely Mountain

Replace Erebor's elongated thirteen-location strip with a nine-vertex claim centred on
the exact Lonely Mountain source coordinate. Bind the silhouette to seven through twelve
connected locations and normalized bounds `x=0.585..0.614`, `y=0.118..0.148`. This keeps
the kingdom visually distinct from Dale, the Woodland Realm, the Grey Mountains, and the
Iron Hills while preserving the isolated physical summit already accepted in live review.

The resulting claim owns nine connected locations. Release exactly `me_land_1935`,
`me_land_4163`, `me_land_4241`, and `me_land_4950` from ERE to deliberate wild land; do
not infer a replacement owner without source evidence. Regenerate the downstream people,
census, localization, templates, and setup deterministically. Two camera labels may move
when the naming allocation is regenerated, but their bound Celduin and Carnen coordinates
must not move.

Accept this correction only with a fresh no-debug Observer view centred on Erebor, clean
maximum-speed playback, full validation, and exact-fingerprint paired smoke. Keep M2 red
for direct owner acceptance after the correction.

## 2026-08-03 - Make Mordor share the strategic mountain enclosure

Remove Mordor's independent rectangular political envelope as the effective frontier and
bind M3 allocation to `worldgen.MORDOR_REGION_POLYGON`, the same nine-vertex ring already
accepted for the strategic region. A single source-reviewed enclosure must govern both
systems so later edits cannot make the political map leak east toward Khand or west into
Ithilien while the hierarchy claims otherwise.

The correction changes 143 generated locations, all inside `me_mordor_region`: 133 move
from MOR to deliberate wild land and ten previously wild holes inside the ring move to
MOR. The final realm has 296 locations: 291 polygon-eligible cells plus five forced
fortress/approach anchors outside the simplified ring. Preserve all nine forced Mordor
anchors, including Minas Morgul and Morannon. Treat `me_land_4703` as the exact reviewed
southeastern Nurn barrier-split component; no generic disconnected-component allowance is
permitted.

Bind the player-scale silhouette to 260..310 locations and normalized bounds
`x=0.595..0.716`, `y=0.505..0.731`. Accept only after a fresh regional/close Mordor pair,
clean maximum-speed playback, full validation, and exact-fingerprint paired smoke. This
political correction does not reopen the accepted mountain, Orodruin, ash, or hydrology
mechanisms, and does not green M2 without direct owner acceptance.

## 2026-08-03 - Present Mount Gram as an Angmar remnant, not a restored state

Replace ANG's broad 55-location rectangular envelope with a nine-vertex polygon around
the exact Mount Gram source coordinate. Retain Carn Dûm only as its existing forced,
barrier-separated fastness. The resulting polity must own 16..22 locations inside
normalized bounds `x=0.425..0.470`, `y=0.060..0.168`, with exactly one compact main
component and the exact one-location forced Carn Dûm component.

The v102 allocator yields 18 locations: 17 around Mount Gram and Carn Dûm. Exactly 37
former ANG cells return to deliberate wild land, 28 in `me_north_arnor_region` and nine
in `me_angmar_region`; no other ownership changes. This is a political-presentation and
lore correction. It does not move the Mount Gram/Carn Dûm anchors, strategic regions,
rivers, or any other realm.

The first exact close frame proved a second defect in the same named feature: Mount Gram
was physically flat beneath the corrected holding. Arda Maps omits it from `point_mount`,
so add one explicit `source_gap_peak` at the existing `(0.448, 0.145)` reviewed landmark,
radius `0.0038`, strength `0.92`, citing *The Lord of the Rings*, Book I, Chapter 1. The
cartography audit permits exactly this one synthetic fallback and binds its complete
profile and projection hash. It changes no range axis or pass. Generated local relief
reaches 62,820/65,535 with a compact 44×44 high-resolution core; the exact summit is
exposed earth rather than forest, pending like-for-like live review before any broader
rock-material response is justified.

Treat every `synthetic_peak_required` control as relief-only for location topology.
Generate the political biome/density mask from the otherwise identical modulated ridge
field with those peaks omitted, while retaining them in elevation and native materials.
The first full validation correctly exposed the coupling when Mount Gram shifted a
reviewed Belfalas cell into Enedwaith. The corrected generator restores `biomes.png` and
`density.png` byte-for-byte to v101, keeps the summit elevation, and makes the existing
political repair pass without weakening it. Future local relief corrections therefore
cannot silently reroll world locations.

Add Mount Gram to the default focused M2 evidence atlas and keep the target bound to its
exact localized location and normalized coordinate. Accept the combined political and
physical v102 only after a fresh regional/close pair, clean Observer playback, full
validation, and exact-fingerprint paired smoke. A busy shared EU5 lease defers that
runtime gate without reverting or weakening the statically green candidate.

## 2026-08-03 - Make Anduin dominant and expand only source-connected affluents

Supersede v102's 61-path Ardacraft affluent reduction with the conservative result of the
recorded filter sweep: keep the join distance at four source pixels, reduce required
distance from the reviewed axis from twenty to sixteen pixels, and reduce minimum path
length from sixteen to twelve samples. This yields exactly 104 direct affluent paths and
3,075 centreline samples. Do not use the tested 116- or 179-path alternatives; their
looser join gaps are more likely to revive the blocky/comb-like v95-v97 failure mode.

Increase the upper/lower Anduin native water-core scales from `0.72/0.68` to `1.10/1.15`
and their wet-bank scales from `0.92/1.05` to `1.35/1.50`. Leave all 102 Arda Maps axes,
nominal course widths, tributary class widths, and the twelve-channel parser graph
unchanged. The larger core is a rendering hierarchy correction, not altered geography.

Accept the v103 candidate only if the established eight-pair hydrology atlas shows both
Anduin reaches dominating subordinate rivers without square blocks, equal-width clutter,
or artificial meshes. The fresh exact-fingerprint frames pass that review across upper
and lower Anduin, Celebrant, Entwash, Baranduin, Greyflood, Celduin, and Harnen; playback
runs 45 seconds at maximum speed with zero recovery and the normal 1,486-byte log.

Treat vegetation as a mandatory downstream artifact of every water-mask change. The first
full v103 validation exposed that all 39 authored transform bins still encoded v102 river
clearance. Regenerate them from the v103 controls while preserving the exact 3,493,385
transform budget and all forest/species contracts; never waive or baseline this mismatch.

## 2026-08-03 - Bind named frontier ownership by source reference

Add exact required-owner contracts for Osgiliath and Rammas Echor (`GON`) and exact
required-wilderness contracts for Amon Lhaw and the Barrow-downs. Resolve them through the
stable cartography reference map rather than generated location IDs, apply them after the
nearest-seat allocation, and emit each ruling and rationale in the generated ownership
audit. This corrects four demonstrated source/frontier contradictions without widening a
realm polygon, moving physical geography, or turning empty ruins into populated places.

Keep ordinary Ithilien wild, Henneth Annûn and Cair Andros Gondorian, Mordor's occupied
gateworks unchanged, west-bank Amon Hen in Rohan, and the existing 38-realm roster. The
result must preserve compact-realm connectivity and all M4/M5 totals.

## 2026-08-03 - Replace painted rivers with vanilla indexed drainage trees

Reject v103's visual conclusion after direct owner close-zoom review. Its enlarged
channel-6 material cores made blue ground beside a still-thin indexed river; a technically
clean load does not make that a river. Preserve the source-aligned height incision, but
remove every terrain-only course and nominal-width multiplier from water-material paint.

Follow the installed Jomini grammar instead: one green source per connected drainage
system, red terminal pixels for incoming tributaries, yellow only for later reviewed
distributaries, and vanilla flow indices 4/5/11/15 for width progression. Join Langwell,
upper Anduin, and the corrected lower Anduin ordering into one continuous Great River;
join Mitheithel and Greyflood into one continuous trunk. Encode only source- and lore-
reviewed affluents, leaving ambiguous or crossing lines as dry valley controls.

Terrain-cache generator v58 must derive channel 6 directly and exclusively from
`in_game/map_data/rivers.png` at nearest-neighbour scale. No other water-looking terrain
band is permitted. Accept the redesign only after a fresh game proves all red junctions
parse, close views show no blue shoulders, Anduin uses the widest vanilla class, playback
is stable, full validation passes, and paired smoke covers the exact fingerprint.

## 2026-08-03 - Promote only topology-safe source tributaries

Use the live-proven v105 red-junction grammar for thirteen additional unlabelled Arda
Maps feeders whose receiving endpoint is source-exact or safely reconciled and whose
headwater does not touch another channel. This raises the graph from 37 to 50 genuine
engine courses and from 25 to 38 red junctions without changing any accepted river axis, name,
nominal width, height incision, coast, location, or political boundary.

Reject `source_unnamed_05_00` after native-raster generation finds two unrelated contacts.
Reject source controls 35/37/38/39 from engine water after their first fresh live candidate
renders as four short, near-parallel strokes around Greyflood/Glanduin. Preserve those
controls as dry source-backed valley incision; do not cosmetically reroute them.
Keep all braids and deltas out of this batch: they require yellow outgoing markers, not a
red incoming endpoint. Rebuild channel 6 exclusively from the new indexed raster and
require the normal full static, paired-smoke, and close live confluence gates.

## 2026-08-03 - Promote complete source-to-lake networks as independent roots

Promote source controls 02/09/10/11, which terminate in the Sea of Núrnen. Encode each as
an independent green-source network with no red parent marker. Orient source storage
toward the unique water endpoint while preserving every authored point; accept both an
endpoint inside water and a final land cell orthogonally touching water as the vanilla
mouth contract.

Do not invent names, receiving rivers, or cosmetic mouth extensions for these courses.
Keep the separate parent and root allowlists audit-bound so later source promotion cannot
silently change hydrological meaning. Require source-bound Núrnen live views, paired smoke,
maximum-speed playback, and full deterministic validation.

The first candidate also promoted Eriador source controls 27/29. Reject both after a fresh
Hobbiton close view shows their receiving ponds as conspicuous rectangular water blocks.
Preserve their source-backed dry valleys; do not accept a valid graph whose receiving
surface visibly fails the map-quality bar.

## 2026-08-04 - Encode the first Ethir arm as a vanilla outgoing branch

Implement distributaries as acyclic river-tree branches with a yellow index-2 marker on
the first outgoing pixel beside the degree-three split. Reject the tempting Arda Maps
part-0 braid because it touches the Anduin twice and would create a cycle, a structure not
present in any of the 693 installed vanilla river components.

Use the exact composite of `line_river` 71 parts 6 and 4 for the first southern Ethir
arm: part 6 connects Anduin to the source's internal delta junction and part 4 continues
from that junction to engine water. Preserve part 6 as an independent dry source audit
control, but remove part 4 from terrain-only water presentation. Do not promote the other
Ethir or Mouths of Entwash arms until each can be serialized as a source-exact acyclic
tree without invented connectors.

Require zero graph cycles, exactly one green source per connected system, a degree-two
yellow marker adjacent to exactly one degree-three split, a real engine-water mouth, an
exact raster-derived material footprint, full validation, paired smoke, a bound Ethir
close view, and fresh Observer playback before accepting the mechanism. The v108 evidence
passes every gate; accept the mechanism and this first arm. Treat the second exact mouth
at the internal part-6 junction as the next bounded candidate, not as part of this proof.

## 2026-08-04 - Add the second Ethir mouth as a nested split

Promote Arda Maps `line_river` 71 part 5 as a yellow outgoing branch from the proven
part-6/part-4 composite. It shares the source's exact internal junction and reaches engine
water independently, so no connector, name, or altered coast is required. Keep part 4 as
the continuation and part 5 as the marked branch; the resulting component remains an
acyclic degree-three tree.

Accept the nested split after paired smoke, an identical-camera v108/v109 close comparison,
and playback. The second mouth forms a compact coastal Y without blue terrain shoulders.
Do not promote parts 10/8/7 from the Anduin junction: part 6 already occupies the only
available outgoing edge there, and a second source-exact arm would create degree four.

## 2026-08-04 - Use the v110 complete physical atlas as the M2 review baseline

Capture all nine continental theatres, the four primary hydrology views, and the six
focused physical views in one fresh Observer session on the published v109 fingerprint.
The completed 45-second maximum-speed playback and normal log bind the review to one
stable runtime, not a mix of stale screenshots.

The atlas confirms that rivers are engine-indexed water rather than painted material:
the upper/lower Anduin, Celebrant, Entwash, Old Forest confluences, and Ethir descendants
all render with live water cores and source-connected junctions. It also confirms dense
Mirkwood/Lothlórien canopy, 3D range relief, and custom ground/coasts at close zoom.

Do not enlarge Erebor from its close screenshot. The source coordinate is an exact
61,926-unit isolated summit; its settlement/army overlay masks the pixel-level crown in
that particular composition. Any future evidence camera must frame the source marker from
an offset rather than altering a canon-pinned physical landmark to compensate for HUD.

## 2026-08-04 - Bind Rohan to the White Mountains' northern side

The oblique political camera makes Rohan's southern edge look close to the sea. Full
location-adjacency inspection disproves a coast claim: Rohan has 192 land locations and
zero direct sea adjacencies. Its southernmost cells remain north of the exact source-pinned
White Mountains centreline, with Gondor/wild impassable cells separating the realms.

Add a regression contract using the same seven source coordinates as the physical ridge:
no Rohan land location may cross south of that interpolated axis, and none may acquire a
direct sea adjacency. This preserves the current source-faithful ownership without making
an unnecessary cosmetic reallocation.

## 2026-08-05 - Make M2 camera evidence key-bound and realm arms collision-free

The native Finder's automated text/result route has twice failed closed after a strategic
zoom and can emit repeated `pdx_gui_data_model` diagnostics. Replace it for evidence only
with a debug-console generated-key-bound `Camera.SetTransform` route. Resolve the
player-facing source-bound label to exactly one generated key and audited control
coordinate first, require a measured camera delta after the command, and retain the
existing static coordinate/region/river contracts. This is a materially different engine
route, not a relaxed Finder retry; ordinary player Finder behaviour is not changed.

Prefix generated realm coat-of-arms keys with `me_coa_` and point every generated flag at
that namespace. Short country tags such as `ANG` and `ISE` collide with installed arm keys,
whereas the prefix preserves the same realm tags, colours, and vanilla emblem references
without sharing installed identifiers. Require a fresh deep-load log to prove that the
earlier `NCoatOfArms::SCoatOfArmsSpriteWrapper` diagnostic is gone before accepting M2.

## 2026-08-06 - Use native Terrain binding and calibrated physical depth for M2 evidence

Retire `mapmode terrain` from the evidence runner: it is accepted by the debug console as
text but is not the retail GUI data-model action and did not alter the strategic overlay.
The installed input profile defines Ctrl+Q as the first pinned Terrain-slot binding, so the
runner restores that exact scan-code route and captures its result. Set the isolated visual
profile's installed `Map.flatmap_mode` to `never`; this is required to prevent the paper
flatmap fallback from masking a valid custom 3D world.

Treat the generated-key camera transform as a source-exact orientation baseline, not proof
of maximum-close detail. The exact Old Forest live calibration proves sixteen wheel-in
detents reach dense physical canopy. Atlas close frames initially used that depth, with the
existing zero/one per-theatre value retained only as a documented context backoff. Do not
change terrain assets or accept M2 from this calibration alone; the complete non-debug
atlas and deep log remain required.

## 2026-08-06 - Separate maximum-detail proof from atlas review framing

The live maximum-close Old Forest capture establishes an important renderer fact, but it
is not a sound general atlas camera: at sixteen wheel-in detents it crops Erebor and river
courses so tightly that their physical form and source context become harder to judge.
The exact-key context probes show that eight detents retain actual canopy, relief, ground
material, and native water while making an isolated summit and its surroundings legible.

Use eight detents as the capture runner's binding close-review baseline; retain sixteen
only for explicit maximum-detail probes. A theatre's existing zero/one close value stays a
one-detent contextual backoff from the eight-detent review scale. This is an evidence
calibration decision, not a claim that physical geography is complete or an authorization
to green M2.


## 2026-09-10 — Earth formables must be unavailable, not merely reference-valid

The Linux live probe showed Hindustan and subsequently rejected `tag GON` as
invalid. The generated `HIN_f` overlay explains the failure: geography rewriting
pointed its required subcontinent at Gondor while leaving potential and allow
empty. Reference validity alone therefore enabled an Earth nation in Middle-earth.

Disable both potential and allow on every retail formable, including entries
that omit either field, while preserving registry keys and original condition
references behind an unconditional false guard. Removing the original condition
bodies caused three unused-variable errors in fresh smoke; preserving their
read dependencies is necessary for the retail script graph. This implements the plan's M2 geography
quarantine requirement. It creates no Middle-earth formables; those remain
locked to their planned content milestones. Static validation must reject an
ambiguous or permissive formable, and a live conditional test must prove Gondor
cannot form Hindustan. No baseline errors are accepted to enable this change.
