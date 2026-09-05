"""vault — credentials in Windows Credential Manager (OS-encrypted at rest).

THE DISCREET PATH: Derek runs this HIMSELF in his own terminal. Passwords are
prompted with getpass (never echoed, never on the command line, never in the
ZCode chat or any AI context, never in a project file). The reading server and
login recipes read them at runtime only, by service name.

  tools/venv/Scripts/python.exe tools/vault.py set familysearch
  tools/venv/Scripts/python.exe tools/vault.py set ancestry
  tools/venv/Scripts/python.exe tools/vault.py set fold3
  tools/venv/Scripts/python.exe tools/vault.py set newspapers
  tools/venv/Scripts/python.exe tools/vault.py get ancestry     # username + presence only
  tools/venv/Scripts/python.exe tools/vault.py del ancestry
  tools/venv/Scripts/python.exe tools/vault.py dump-names       # service names only

Service names are free-form (any paid resource). Login recipes reference them.
Storage shape: hunter-knotts:<name> / <username> -> password,
plus hunter-knotts:<name>:username / "" -> username (for listing without scans).
"""
from __future__ import annotations

import getpass
import json
import os
import sys

import keyring

SERVICE_PREFIX = "hunter-knotts:"
_NAMES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vault_services.json")


def _svc(name: str) -> str:
    return SERVICE_PREFIX + name.strip().lower()


def _names() -> list:
    if os.path.exists(_NAMES_PATH):
        return json.load(open(_NAMES_PATH))
    return []


def _remember(name: str):
    n = _names()
    if name not in n:
        n.append(name)
        json.dump(sorted(n), open(_NAMES_PATH, "w"))


def fetch(name: str):
    """Runtime read for login recipes / reading server. Returns (user, pw) or (None, None)."""
    try:
        user = keyring.get_password(_svc(name) + ":username", "")
        if not user:
            return None, None
        return user, keyring.get_password(_svc(name), user)
    except Exception:
        return None, None


def cmd_set(name: str):
    user = input(f"{name} username: ").strip()
    pw = getpass.getpass(f"{name} password (input hidden): ")
    if not user or not pw:
        print("empty username/password — nothing stored"); sys.exit(1)
    keyring.set_password(_svc(name), user, pw)
    keyring.set_password(_svc(name) + ":username", "", user)
    _remember(name)
    print(f"stored: {name} (username '{user}') in Windows Credential Manager")


def cmd_get(name: str):
    user, pw = fetch(name)
    if user is None:
        print(f"{name}: NOT STORED")
    else:
        print(f"{name}: username={user}, password={'present' if pw else 'MISSING'}")


def cmd_del(name: str):
    try:
        user, _ = fetch(name)
        if user:
            keyring.delete_password(_svc(name), user)
        keyring.delete_password(_svc(name) + ":username", "")
        n = [x for x in _names() if x != name]
        json.dump(n, open(_NAMES_PATH, "w"))
        print(f"deleted: {name}")
    except Exception as e:
        print(f"delete failed: {e}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in {"set", "get", "del", "dump-names"} or (sys.argv[1] != "dump-names" and len(sys.argv) < 3):
        print(__doc__)
        sys.exit(2)
    op = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else ""
    if op == "set":
        cmd_set(name.strip().lower())
    elif op == "get":
        cmd_get(name.strip().lower())
    elif op == "del":
        cmd_del(name.strip().lower())
    else:
        print("registered service names:", ", ".join(_names()) or "(none)")


if __name__ == "__main__":
    main()
