"""Break-test the life_span placeholder fix, both directions.

Must prove BOTH halves, because a fix that only stops the bad case would
silently delete six deliberate words:
  1. a pure placeholder ("? - ?") no longer outranks a derived death year
  2. a deliberate word ("candidate") is STILL returned, unchanged
  3. a real legacy year string ("1793-1876") is still returned
"""
import sys

sys.path.insert(0, ".")
import generate  # noqa: E402

results = []


def check(name, got, want):
    ok = got == want
    results.append((name, ok))
    print(("PASS" if ok else "FAIL"), "| %-52s got %r want %r" % (name, got, want))


# 1. the bug being fixed: a placeholder must not hide a registered death
check("placeholder '? - ?' falls through to the derived date",
      generate.life_span({"page": {"yr": "? – ?"},
                          "death": {"date": "1917-06-03"}}),
      "d. 1917")

check("placeholder with both dates known",
      generate.life_span({"page": {"yr": "? – ?"},
                          "birth": {"date": "1851-04-19"},
                          "death": {"date": "1917-06-03"}}),
      "1851 – 1917")

# 2. the promise that must not break: a deliberate word is kept
check("deliberate word 'candidate' is kept",
      generate.life_span({"page": {"yr": "candidate"}}), "candidate")

check("deliberate word wins even over a derived date",
      generate.life_span({"page": {"yr": "candidate"},
                          "death": {"date": "1876-01-01"}}), "candidate")

check("deliberate phrase 'two candidates' is kept",
      generate.life_span({"page": {"yr": "two candidates"}}), "two candidates")

# 3. ordinary legacy year strings still win, as before
check("legacy year string is kept",
      generate.life_span({"page": {"yr": "1793-1876"}}), "1793-1876")

# 4. with no page.yr at all, nothing changed
check("no page.yr, death only", generate.life_span({"death": {"date": "1900"}}),
      "d. 1900")
check("no page.yr, nothing known", generate.life_span({}),
      "dates not yet established")
check("placeholder and nothing else known still says so",
      generate.life_span({"page": {"yr": "? – ?"}}),
      "dates not yet established")

bad = [n for n, ok in results if not ok]
print("\nLIFE_SPAN BREAK-TEST PASS" if not bad
      else "\nLIFE_SPAN BREAK-TEST: %d FAILURE(S)" % len(bad))
sys.exit(1 if bad else 0)
