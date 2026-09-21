"""Set one vault credential from STDIN, so the secret is never a process argument.

Contains no secret itself. Reads exactly two lines: username, then password.
Uses vault.py's own helpers so the stored shape is identical to the interactive
`vault.py set` path (service key, username key, and the service-name registry).

Written 20 Sep 2026 because the interactive getpass path cannot be driven from a
non-interactive shell. The discreet path in vault.py's docstring is still the
right one for a human at a terminal; this exists only so a credential that has
ALREADY been disclosed can be stored without being spread any further.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import vault  # noqa: E402

name = "familysearch"
user = sys.stdin.readline().strip()
pw = sys.stdin.readline().rstrip("\n")

if not user or not pw:
    print("REFUSED: need username on line 1 and password on line 2")
    sys.exit(2)

vault.keyring.set_password(vault._svc(name), user, pw)
vault.keyring.set_password(vault._svc(name) + ":username", "", user)
vault._remember(name)

# Read it straight back out of the OS store and confirm by comparison, never by echo.
u2, p2 = vault.fetch(name)
print(f"stored service : {name}")
print(f"username       : {u2}")
print(f"password       : {'set, %d chars, round-trips correctly' % len(p2) if p2 == pw else 'MISMATCH — NOT STORED CORRECTLY'}")
