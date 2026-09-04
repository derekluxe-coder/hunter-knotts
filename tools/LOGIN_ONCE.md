# ONE-TIME SETUP — the research browser (~5 minutes, once, ever)

The Chrome window that just opened (labeled by its "about:blank" start tab)
is the PROJECT's browser: a separate profile that exists only for research.
Your personal Chrome is never touched. Log into each site you pay for, in
THAT window, by hand:

  1. FamilySearch   — the sign-in page is already open. Sign in once.
  2. Ancestry       — ancestry.com/signin
  3. Fold3          — fold3.com/login
  4. Newspapers.com — newspapers.com (if subscribed)
  5. Anything else you pay for — same drill.

Check "remember me"/stay-signed-in where offered. Sessions last weeks.
When done, you can leave the window open or close it — the profile
remembers. The tools relaunch it any time (reading server: browser_start).

## Optional but better: the self-healing vault
So a dead session overnight heals itself without you, store each login in
Windows Credential Manager (OS-encrypted; passwords never touch the chat,
never appear in any AI context, never sit in project files). In YOUR
terminal, run per site:

  cd C:\Users\derek\hunter-knotts\tools
  venv\Scripts\python.exe vault.py set familysearch
  venv\Scripts\python.exe vault.py set ancestry
  venv\Scripts\python.exe vault.py set fold3

Type the username/password when prompted (hidden input). Delete any time:
  venv\Scripts\python.exe vault.py del fold3

## Optional, the clean API route for FamilySearch
Register a free developer key at familysearch.org/developers — say the word
and the pipeline gets a proper API client (better than website driving).

## After the one-time setup
Tell the session "profile is logged in" — first actions: verify each
site's signed-in state, calibrate the remaining login recipes, then the
overnight queue runs unattended.
