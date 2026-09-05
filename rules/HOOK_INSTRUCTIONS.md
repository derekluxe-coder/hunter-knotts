# HOOK INSTRUCTIONS — wiring `rules_gate.py` into `publish.py` stage [3b]

Written 4 Sep 2026 by the rule-compiler session. Per RESUME rule 8, the
compiler session did NOT edit `publish.py`; the main session applies this diff,
and reports it to Derek in the turn it is applied, with what/why/data-touched.

Both changes are additive, gate-strengthening only. Neither weakens or removes
any existing check (rule 12). Neither touches record data: `rules_gate.py`
reads `record/rules.json` and the `rules/` fixtures and writes nothing.

## Change 1 — run the rules gate at [3b]

Location: `publish.py`, section `[3b] INTEGRITY`, immediately AFTER the
no-guess audit block (the line reading
`    fail("no-guess audit FAILED — a skip without proof is a guess; nothing publishes")`)
and BEFORE the `# VERIFICATION GATE` comment. Insert exactly:

```python
# RULES GATE (RESUME rule 12, 4 Sep 2026): record/rules.json fully stamped
# and the three fixture-proven checks fire + pass clean, or nothing publishes.
_rg = subprocess.run([sys.executable, os.path.join(BUILD, "rules_gate.py")], capture_output=True, text=True)
print(_rg.stdout, end="")
if _rg.returncode:
    fail("rules_gate FAILED — an unstamped rule is prose, and prose is not a rule")
```

## Change 2 — put rules_gate.py on the tool-change ledger

Location: `publish.py`, the `_tools = [...]` list at the top of section [0].
Append `"rules_gate.py"` to the list so any future edit to it prints under
`[0] TOOL CHANGES SINCE LAST RUN` (rule 8's machine half):

```python
_tools = ["build.py", "publish.py", "integrity.py", "netlify.py", "view.py",
          "completion.py", "audit.py", "no_guess_audit.py", "bootstrap.py", "verify.py", "generate.py", "harvest.py", "rules_gate.py"]
```

## Notes for the applying session (report, do not silently absorb)

1. `record/rules.json` is a new file inside `record/`: section [3] syncs it to
   both deploy trees automatically (`.json` filter) and the byte-identity gate
   covers it from the first publish. `rules/` (checks + fixtures) stays at the
   workspace root and is NOT deployed — it is tooling, not record.
2. `rules_gate.py` prints the full inventory table on every publish (~70
   lines). If that is too loud for every run, the applying session may add a
   `--quiet` flag to rules_gate.py that suppresses the inventory and prints
   only counts + failures — but the fixture re-runs must ALWAYS execute
   (rule 24: prove itself in the same run). Any such edit is itself a tool
   change and must be reported.
3. Residual debt flagged inside `record/rules.json` that Derek should see:
   the `_tools` ledger still does not cover `crop.py`, `sweep.py`, `arith.py`,
   `look.py`, `tworead.py`, `htr.py`, `glyph.py`, `ocrcheck.py` (entry R8);
   there is no standalone blind-folder purity audit (entry R26a);
   `record/claims.jsonl` (R-YAHOO) is check-proven but not yet adopted as a
   live ledger.
4. After applying: run `python publish.py` (dry run) — it must still reach
   `[6] READY` with the new gate green. Then report per rule 8.
