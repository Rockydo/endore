# M2 — prevent Earth formables replacing Middle-earth realms

Status: implementation complete; fresh smoke and live conditional verification pending.

The recovered geography sweep changed Hindustan's required subcontinent to
`me_gondor_subcontinent` and left `HIN_f` with empty potential and allow blocks.
The Linux exploration then showed Hindustan and rejected `tag GON` as invalid.
The sweep had made the references valid without disabling the Earth gameplay.

The corrected generator retains all 151 retail formable keys in their original
order. Every entry has both visibility and formation conditions guarded by
`always = no`, including entries that originally lacked one of those fields.
The original condition bodies remain under a nested `AND`, preserving the
variable consumers required by retail scripts. The three relevant examples are
the Latin Empire formation discount, the Thessalonica formation discount, and
the Guelph Italy formation flag. These condition references remain inert.

The static gate independently rejects missing, repeated, or permissive predicates
in the generated files. Regression fixtures cover the observed empty-predicate
failure, omitted fields, inline syntax, nested conditions, comments, quoted braces,
variable references, and malformed input. Custom Middle-earth formables are not
authored by this change; they remain at their planned milestones.

The live verifier starts a fresh game and centers Minas Tirith. Before and after
a bounded Observer interval, it requires a structured engine assertion that:

- Gondor exists.
- Hindustan does not exist.
- Gondor fails the engine's `can_form = formable_country:HIN_f` condition.

The verifier also rejects unexpected script errors and any game-file change
during the test. Debug input diagnostics remain explicitly recorded separately
from the clean non-debug gate; no new baseline errors are accepted.

Reproduction:

```sh
make validate
make smoke
.venv/bin/python tools/verify_formable_quarantine.py --seconds 120
```

This fixes a demonstrated M2 quarantine leak. Full physical-map acceptance and
the later content/stability milestones remain open.
