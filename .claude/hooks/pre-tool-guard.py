#!/usr/bin/env python3
"""PreToolUse hook: deny dangerous Bash commands and file writes outside the project.

Contract (Claude Code PreToolUse hook):
- stdin:  JSON payload {tool_name, tool_input, ...}, decoded as UTF-8.
- stdout: on deny, a JSON payload with hookSpecificOutput.permissionDecision="deny";
          no output on allow (the normal permission flow proceeds).
- Valid JSON with unexpected types (e.g. non-string command/file_path) is DENIED:
  this hook enforces a policy, so it fails closed. Unparseable stdin fails open
  with a stderr warning (we cannot trust a malformed payload in either direction).

Scope (known residual gaps, by design):
- Regex enumeration cannot defeat every shell-quoting or substitution trick, and
  cannot know every directory-deleting program. This layer is a guard rail behind
  the permission system, not a sandbox: it denies the enumerated destructive
  forms (including disguised and wrapped ones) and every literal write
  destination it can parse. Destinations produced purely by variable expansion
  are not interpreted.
- Deletion tokens are matched in COMMAND position (after sudo/env/timeout-style
  wrappers, which are stripped iteratively), so read-only mentions like
  `grep rm` are not denied.
"""

import json
import os
import re
import sys
from pathlib import Path

# .claude/hooks/pre-tool-guard.py -> project root is two levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2].resolve()

# Tools whose tool_input carries a file path that they modify.
FILE_TOOLS = {
    "Write": "file_path",
    "Edit": "file_path",
    "MultiEdit": "file_path",
    "NotebookEdit": "notebook_path",
}

# --- Unix-side deletion patterns. The deletion token must be in command
# --- position of a WRAPPER-STRIPPED segment (see strip_wrappers), so `grep rm`
# --- or `echo rm -rf x` arguments do not trip these.
UNIX_DELETION_PATTERNS = [
    r"^\s*rm\b[^|;&\n]*\s-{1,2}[a-zA-Z]*r[a-zA-Z]*\b",    # rm -r/-rf/--recursive
    r"^\s*rm\b[^|;&\n]*\s-{1,2}[a-zA-Z]*f[a-zA-Z]*r\b",   # rm -fr
    r"^\s*rm\b[^|;&\n]*\s-\$",                           # rm -$V (flag from variable)
    r"^\s*git\s+rm\b[^|;&\n]*\s-[a-zA-Z]*r",             # git rm -r
    r"^\s*(rd|rmdir|erase|del)\b[^|;&\n]*\s*/s\b",       # rd/s, del /s, erase /s
    # --- deletion invoked through a composed command (token right after the
    # --- composer, not merely mentioned later as grep's search string) ---
    r"\bfind\b[^|;&\n]*\s-delete\b",
    r"\bfind\b[^|;&\n]*\s-exec\s+(?:'\w+'\s+)?(rm|rmdir|del)\b",
    r"\bxargs\b(?:\s+-\S+)*\s+(rm|rmdir|del)\b",
    # --- interpreter APIs under any aliasing ---
    r"\brmtree\s*\(",                                    # shutil.rmtree, any import form
    r"\b(rmsync|rmdirsync|rmrecursive)\s*\(",            # node fs.rmSync and friends
    r"\bremove_?tree\b",                                 # distutils / perl File::Path
    r"\bos\.(?:system|popen\w*)\s*\([^)]*?\brm\b[^)]*?\s-{1,2}[a-zA-Z]*r",  # shell-out
    r"\bfrom\s+(shutil|distutils[\.\w]*)\s+import[^|;&\n]*\b(rmtree|remove_tree)\b",
    r"\bos\.walk\b[^;|&\n]*\bos\.(rmdir|remove)\b",      # hand-rolled recursive delete
    r"\bos\.(rmdir|remove)\b[^;|&\n]*\bos\.walk\b",      # (either argument order)
    # --- disk-level destruction ---
    r"\bformat\b\s+[a-z]:",
    r"\bmkfs(?:\.\w+)?\b",
    r"\bdd\b[^|;&\n]*\bof=/dev/",
]

# First word of a segment assembled from splice/substitution glue (`r$(...)m`,
# `` r`echo m` ``, `r$'m'`) followed by a recursive flag: the command word is
# being built dynamically, which no literal pattern can see through.
QUOTED_LITERAL_CMD = re.compile(r"""^\s*(["'])[^"'$`]+\1(?:\s|$)""")
SPLICED_CMD_RECURSIVE = re.compile(
    r"^\s*[\w.\\/:-]*[`'\"$][^|;&]*\s-{1,2}[a-zA-Z]*r[a-zA-Z]*\b", re.IGNORECASE)

# --- Patterns checked against the RAW segment (quote-stripping would hide them).
RAW_DELETION_PATTERNS = [
    r"\brobocopy\b[^|;&\n]*\s/(mir|purge)\b",            # robocopy /MIR /PURGE
    r"\b(powershell|pwsh)(\.exe)?\b[^|;&\n]*\s-(enc\w*|encodedcommand|e)\b",  # -EncodedCommand
    # process substitution <(rm -rf x) / >(rm -rf x) runs in a subshell
    r"[<>]\(\s*(?:sudo\s+|env\s+|timeout\s+\S+\s+)*(rm|rmdir|del)\b[^)]*\s-{1,2}[a-zA-Z]*r",
    # command substitution $(rm -rf x) / `rm -rf x` executes in argument position
    r"\$\(\s*(?:sudo\s+|env\s+|timeout\s+\S+\s+)*(rm|rmdir|del)\b[^)]*\s-{1,2}[a-zA-Z]*r",
    r"\`\s*(?:sudo\s+|env\s+|timeout\s+\S+\s+)*(rm|rmdir|del)\b[^\`]*\s-{1,2}[a-zA-Z]*r",
]

# --- PowerShell: only enforced when a powershell/pwsh invocation is present.
PS_CONTEXT = re.compile(r"\b(powershell|pwsh)(\.exe)?\b", re.IGNORECASE)
PS_DELETION_PATTERNS = [
    r"\b(remove-item|ri|rm|del|erase|rd|rmdir)\b[^|;&\n]*\s(-rec\w*|-r\b)",
    r"\binvoke-expression\b[^|;&\n]*\b(remove-item|ri|rm)\b",
    r"\b(rd|rmdir|erase|del)\b[^|;&\n]*\s*/s\b",         # cmd forms inside PS payloads
]
PS_GETTER_RECURSIVE = re.compile(r"\b(gci|get-childitem|ls|dir)\b[^|;&\n]*\s-rec\w*",
                                 re.IGNORECASE)
PS_DELETE_VERB = re.compile(r"\b(remove-item|ri|rm|del|erase|rd|rmdir)\b", re.IGNORECASE)
PS_WRITE_CMDS = re.compile(
    r"\b(set-content|add-content|out-file|new-item|move-item|copy-item)\b", re.IGNORECASE)
PS_DEST_FLAG = re.compile(r"-(destination|path)\s+(\"[^\"]+\"|'[^']+'|[^\s;|&]+)", re.IGNORECASE)

# --- Variable indirection: `R=rm`, `R=` + substitution, quoted `"$V" -rf`.
VAR_ASSIGN = re.compile(r"^\s*\w+\s*=\s*[\"'`]?(?:\$\(?|\`)?\s*(?:which\s+)?(rm|rmdir|del|erase|rd)\b",
                        re.IGNORECASE)
VAR_CMD_RECURSIVE = re.compile(r"^\s*[\"']?\$\{?\w+\}?[\"']?[^|;&\n]*\s-{1,2}[a-zA-Z]*r",
                               re.IGNORECASE)

# Write-destination commands: flags whose VALUE is a destination, plus the last
# operand (after wrappers/flags/redirections/comments are removed).
DEST_FLAG_VALUES = {
    "cp": ("-t", "--target-directory"),
    "mv": ("-t", "--target-directory"),
    "install": ("-t", "--target-directory"),
    "curl": ("-o", "--output"),
    "wget": ("-O", "--output-document"),
    "rsync": (),
    "scp": (),
    "tee": (),
}
REDIRECT_RE = re.compile(r"(?:\d)?>>?\s*(\"[^\"]+\"|'[^']+'|[^\s;|&]+)")

# PowerShell provider namespaces (HKLM:, Cert:, Env:, ...) — never filesystem.
PROVIDER_PATH = re.compile(r"^[A-Za-z]{2,}:")
# URL schemes are not local paths (https:, http:, ssh:, ...).
URL_PATH = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://")

# Cheap short-circuit before the full pattern list runs.
_SUSPECT_TOKENS = re.compile(
    r"rm\b|rmdir|\brd\b|\bdel\b|\berase\b|remove-item|rmtree|remove_?tree|rmsync|rmdirsync"
    r"|git\s+clean|git\s+rm|format|mkfs|\bdd\b|find\b|xargs|robocopy|powershell|pwsh"
    r"|/[ms]\b|-[a-z]*r[e]?[cf]|target-directory|\bof=|hklm:|hkcu:|cert:|env:|wsman:"
    r"|sudo|nohup|timeout|\bnice\b|\benv\b|\bssh\b|bash\s+-c|<<",
    re.IGNORECASE)

_QUOTED_WITH_SPACE = re.compile(r"(\"[^\"]*\s[^\"]*\"|'[^']*\s[^']*')")  # quoted spans containing a space

# Options of wrapper commands that consume a separate argument token.
# NOTE: sudo -s (shell) takes NO argument — do not list it here.
_SUDO_ARG_OPTS = {"-u", "-g", "-p", "-U", "-C", "-r", "-t", "--user", "--group", "--prompt", "--role", "--type"}
_NICE_ARG_OPTS = {"-n", "--adjustment"}
_TIMEOUT_ARG_OPTS = {"-k", "--kill-after", "--signal"}
_SSH_ARG_OPTS = {"-p", "-i", "-l", "-F", "-o", "-e", "-b", "-w", "-W", "-S", "-J", "-D",
                 "--port", "--identity-file", "--login-name", "--config"}

WRAPPER_CMDS = {"sudo", "nohup", "nice", "time", "timeout", "env", "start", "ssh"}


def strip_wrappers(segment: str) -> str:
    """Iteratively remove leading wrapper tokens (sudo/env/timeout/nice/nohup/
    time/start/ssh with their options and arguments) so the real command word
    sits at the front. Chained wrappers (sudo env timeout 5 rm ...) and option
    forms (sudo -u root, timeout --kill-after=1 5, env -i) are all consumed.
    For ssh the host (and options) are consumed too: the remainder is the
    command the remote shell will run."""
    tokens = segment.split()
    was_ssh = False
    i = 0
    while i < len(tokens):
        name = tokens[i].lower().strip(";,")
        if name in ("sudo", "nohup", "time"):
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                opt = tokens[i].lower()
                i += 1
                if opt in _SUDO_ARG_OPTS and i < len(tokens) and not tokens[i].startswith("-"):
                    i += 1
        elif name == "nice":
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                opt = tokens[i].lower()
                i += 1
                if opt in _NICE_ARG_OPTS and i < len(tokens):
                    i += 1
        elif name == "timeout":
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                opt = tokens[i].lower()
                i += 1
                if opt in _TIMEOUT_ARG_OPTS and i < len(tokens) and "=" not in opt:
                    i += 1
            if i < len(tokens):
                i += 1  # the duration argument
        elif name == "env":
            i += 1
            while i < len(tokens):
                tok = tokens[i]
                if tok.startswith("-"):
                    i += 2 if tok.lower() in ("-u", "--unset") and i + 1 < len(tokens) else 1
                elif re.match(r"^[A-Za-z_]\w*=", tok):
                    i += 1
                else:
                    break
        elif name == "start":
            i += 1
            while i < len(tokens) and (tokens[i].startswith("/") or
                                       (tokens[i][:1] in "\"'" and len(tokens[i]) > 1)):
                i += 1
        elif name == "ssh":
            i += 1
            was_ssh = True
            while i < len(tokens) and tokens[i].startswith("-"):
                opt = tokens[i].lower()
                i += 1
                if opt in _SSH_ARG_OPTS and i < len(tokens) and "=" not in opt:
                    i += 1
            if i < len(tokens):
                i += 1  # the host
        else:
            break
    rest = " ".join(tokens[i:])
    if was_ssh and rest:
        # `ssh host "rm -rf x"`: the quoted remote command is the payload.
        # Peel exactly ONE outer quote layer so nested quotes stay balanced
        # (`ssh h "bash -c 'rm -rf x'"` -> `bash -c 'rm -rf x'`), then
        # re-strip in case the payload is itself wrapped.
        m = re.match(r"^(['\"])(.*)\1$", rest)
        if m:
            return strip_wrappers(m.group(2))
        unquoted = rest.strip("\"'").strip()
        if unquoted != rest:
            return strip_wrappers(unquoted)
        rest = unquoted
    return rest


# A nested interpreter payload (cmd /c "...", bash -c "...", powershell
# -Command "...") is a COMMAND, not a data literal: extract the unquoted
# remainder and every quoted span, and scan them as segments of their own.
# Wrapper tokens may precede the interpreter (sudo bash -c ...).
INTERP_RE = re.compile(
    r"^\s*(?:cmd(\.exe)?\b[^|;&]*\s/+[ck]\b"
    r"|(?:bash|sh|dash|zsh)(\.exe)?\b[^|;&]*\s-c\b"
    r"|(?:powershell|pwsh)(\.exe)?\b[^|;&]*\s(?:-command|-c|-f|-file)\b"
    r"|(?:python3?|pythonw)(\.exe)?\b[^|;&]*\s-c\b"
    r"|(?:perl|ruby|node)(\.exe)?\b[^|;&]*\s-e\b)",
    re.IGNORECASE)
_QUOTED_SPAN = re.compile(r"\"([^\"]+)\"|'([^']+)'")

# Destinations that are never "outside project" writes.
SKIP_TARGETS = {"nul", "/dev/null"}


def deny(reason: str) -> int:
    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(output))
    return 0


def strip_multiline_literals(segment: str) -> str:
    """Remove quoted string literals that contain spaces (arguments like
    `grep "rm -rf" file` or commit messages). Single-word quoted spans are
    KEPT: `'rm' -rf x` is a real deletion and must still match. A span of
    only whitespace between two adjacent quoted tokens (`"-L" "-o"`) is NOT
    a literal — stripping it would fuse the two quoted tokens together."""
    def repl(m):
        inner = m.group(0)[1:-1]
        if any(c.isspace() for c in inner) and any(not c.isspace() for c in inner):
            return " "
        return m.group(0)
    return re.sub(r"\"[^\"\n]*\"|'[^'\n]*'", repl, segment)


def match_patterns_quote_aware(segments, patterns):
    """Like match_patterns, but a match that lies entirely inside a quoted
    multi-word literal (data like `echo 'find . -delete'`) does not count."""
    for segment in segments:
        lit_spans = [m.span() for m in re.finditer(r"\"[^\"\n]*\"|'[^'\n]*'", segment)
                     if any(c.isspace() for c in m.group(0)[1:-1])
                     and any(not c.isspace() for c in m.group(0)[1:-1])]
        for pattern in patterns:
            for m in re.finditer(pattern, segment, re.IGNORECASE):
                s, e = m.span()
                if any(s >= ls and e <= le for ls, le in lit_spans):
                    continue
                return f"destructive operation `{m.group(0).strip()}`"
    return None


def flag_normalize(segment: str) -> str:
    """Expose quoted/escaped flags the way bash argv would see them:
    `rm "-rf" x`, `rm '-r' x`, `rm $'-rf' x`, `rm \\\\-"rf" x` all become
    `rm -rf x`. Also drops literal backslash-newline pairs (bash removes them
    inside double quotes; inside single quotes the command would reject the
    flag anyway). Only applied to literal-stripped or command-payload text:
    strip_multiline_literals has already removed real data literals like
    `grep "rm -rf" file`."""
    s = segment.replace("\\\n", "")
    s = re.sub(r"\$([\"'])", r"\1", s)  # $'-rf' / $"-rf" -> '-rf' / "-rf"
    s = re.sub(r"\\+(?=[-/])", "", s)   # \-rf / \-delete -> -rf / -delete
    return re.sub(r"[\"']", "", s)      # rm "-rf" -> rm -rf


def splice_normalize(segment: str) -> str:
    """Reconstitute spliced command words: `'r'm`, `r\\m`, `r$'m'` -> `rm`.
    Quote/backslash/dollar/backtick characters strictly BETWEEN two word
    characters join the surrounding tokens; glue beside whitespace is left
    alone (so `grep "rm -rf" x`, already literal-stripped, is not re-armed)."""
    prev = None
    while prev != segment:
        prev = segment
        segment = re.sub(r"(\w)['\"\\\\$`]+(\w)", r"\1\2", segment)
    return segment


def split_top_level(command: str):
    """Quote-aware split on shell separators (;, &&, ||, |, a lone &, newlines).
    Separators inside '...' or "..." do not split, so `echo "done; rm -rf out"`
    stays one segment and interpreter payloads like
    `python -c "import shutil; shutil.rmtree('x')"` are never cut mid-code.
    Backslash-newline continuations are joined."""
    parts, buf, i, q = [], [], 0, None
    n = len(command)
    while i < n:
        c = command[i]
        if q:
            if c == "\\" and q == '"' and i + 1 < n:
                if command[i + 1] == "\n":
                    i += 2  # bash removes backslash-newline inside double quotes
                    continue
                buf.append(c)
                buf.append(command[i + 1])
                i += 2
                continue
            buf.append(c)
            if c == q:
                q = None
            i += 1
            continue
        if c == "\\" and i + 1 < n and command[i + 1] != "\n":
            buf.append(c)
            buf.append(command[i + 1])  # escaped char is literal (e.g. \")
            i += 2
            continue
        if c in "'\"":
            q = c
            buf.append(c)
            i += 1
            continue
        if c == "\\" and i + 1 < n and command[i + 1] == "\n":
            i += 2  # line continuation: join the tokens
            continue
        if command[i:i + 2] in ("&&", "||", "|&"):
            # |& (bash 4 pipe-stdout+stderr) separates commands like |
            parts.append("".join(buf))
            buf = []
            i += 2
            continue
        if c == "&":
            # a lone & separates, but >& / &> are redirect operators — unless
            # the preceding > was itself escaped (\\>& is a literal > then &)
            if ((buf and buf[-1] == ">" and (len(buf) < 2 or buf[-2] != "\\"))
                    or (i + 1 < n and command[i + 1] == ">")):
                buf.append(c)
                i += 1
                continue
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        if c in ";|\n\r":
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def split_segments(command: str):
    """Split a command line on shell separators AND newlines (multi-line Bash
    scripts are independent commands; heredoc bodies become their own
    segments), collapse backslash-newline continuations first, then extract
    nested-interpreter payloads as additional segments. Quoted interpreter
    spans are split on statement separators but NOT pipes: splitting inside a
    quoted PowerShell pipeline leaves unpaired-quote fragments that mimic
    spliced command words, and pipeline deletion is covered by the
    command-level PS getter rule."""
    segments = split_top_level(command)
    for segment in list(segments):
        unwrapped = strip_wrappers(segment)
        # `ssh h "rm -rf x"`: strip_wrappers peels the remote command out of
        # its quotes — treat it (and its flag-normalized form) as a command
        # segment of its own, the way interpreter payloads are treated.
        if unwrapped and unwrapped != segment.strip() and \
                re.search(r"(?i)\bssh(\.exe)?\b", segment):
            segments.append(unwrapped)
            fn = flag_normalize(unwrapped)
            if fn != unwrapped:
                segments.append(fn)
        m = INTERP_RE.match(unwrapped)
        if m:
            rest = unwrapped[m.end():].strip()
            if rest:
                segments.extend(split_top_level(rest))
            for q in _QUOTED_SPAN.finditer(unwrapped):
                inner = q.group(1) or q.group(2)
                segments.extend(split_top_level(inner))
    return segments


def _unquoted_heredoc_delim(line: str):
    """The delimiter word if this line starts a heredoc outside quotes."""
    i, q, n = 0, None, len(line)
    while i < n:
        c = line[i]
        if q:
            if c == "\\" and q == '"':
                i += 2
                continue
            if c == q:
                q = None
            i += 1
            continue
        if c == "\\":
            i += 2
            continue
        if c in "'\"":
            q = c
            i += 1
            continue
        if line.startswith("<<", i) and not line.startswith("<<<", i) \
                and (i == 0 or line[i - 1] != "<"):
            m = re.match(r"<<-?\s*(['\"]?)([A-Za-z_]\w*)\1", line[i:])
            return m.group(2) if m else None
        i += 1
    return None


def strip_heredoc_bodies(command: str) -> str:
    """Drop the BODY lines of heredocs whose receiver treats stdin as DATA
    (cat/tee), so script text being written to a project file is not misread
    as command lines — `if tw > maxw:` inside a Python file arriving by
    heredoc is a comparison, not a redirect to a provider-style path. Heredocs
    feeding an interpreter (bash/python/...) are kept verbatim: their bodies
    execute. The heredoc START line is always kept: it carries the real
    redirect destination, which is still checked."""
    out = []
    delim = None
    dropping = False
    for line in command.split("\n"):
        if delim is not None:
            if line.strip() == delim:
                delim = None
                out.append(line)
            elif not dropping:
                out.append(line)
            continue
        d = _unquoted_heredoc_delim(line)
        if d:
            delim = d
            head = line[:line.find("<<")]
            dropping = bool(re.search(
                r"(?:^|[\s;|&)(=])(?:sudo\s+|env\s+|nohup\s+)?(?:cat|tee)(?:\s|$)",
                head, re.IGNORECASE))
        out.append(line)
    return "\n".join(out)


def stripped_for(segments):
    return [strip_multiline_literals(s) for s in segments]


def match_patterns(segments, patterns):
    for segment in segments:
        for pattern in patterns:
            m = re.search(pattern, segment, re.IGNORECASE)
            if m:
                return f"destructive operation `{m.group(0).strip()}`"
    return None


def git_clean_is_real(segment: str):
    """`git clean -d` deletes directories, but `-n` makes it a dry run
    (`git clean -nd` just previews). Deny only real deletions."""
    m = re.search(r"\bgit\b[^|;&\n]*\bclean\b([^|;&\n]*)", segment, re.IGNORECASE)
    if not m:
        return None
    flags = "".join(re.findall(r"-([a-zA-Z]+)", m.group(1)))
    if "d" in flags and "n" not in flags:
        return "git clean -d (directory deletion)"
    return None


def command_is_dangerous(command: str, segments):
    """Return a reason string if the command looks destructive, else None."""
    if not _SUSPECT_TOKENS.search(command):
        return None
    # Each segment is checked in progressively normalized variants:
    #   raw            — as written
    #   stripped       — multi-word quoted literals removed (`grep "rm -rf"`)
    #   unwrapped      — leading sudo/env/timeout-style wrappers removed
    #   spliced        — quote/backslash/dollar/backtick glue joined ('r'm -> rm)
    hit = match_patterns_quote_aware(segments, RAW_DELETION_PATTERNS) or \
        match_patterns([flag_normalize(s) for s in stripped_for(segments)],
                       RAW_DELETION_PATTERNS)
    if hit:
        return hit

    if PS_CONTEXT.search(command):
        hit = match_patterns(segments, PS_DELETION_PATTERNS) or \
            match_patterns([flag_normalize(s) for s in stripped_for(segments)],
                           PS_DELETION_PATTERNS)
        if hit:
            return f"PowerShell {hit}"
        # recursion flag on the GETTER, deletion verb later in the pipeline:
        # `gci x -rec | remove-item -force`. The verb must be in pipeline
        # COMMAND position (first word of a pipe-split segment) so search
        # terms like `Select-String rm` do not trip it.
        if PS_GETTER_RECURSIVE.search(command):
            pipe_segs = re.split(r"\||;|\r?\n", command)
            if any(PS_DELETE_VERB.match(strip_wrappers(p).strip())
                   for p in pipe_segs if p.strip()):
                return "PowerShell recursive enumeration piped to a deletion verb"

    stripped = [strip_multiline_literals(s) for s in segments]
    stripped_unwrapped = [strip_wrappers(s) for s in stripped]
    unwrapped = [strip_wrappers(s) for s in segments] + stripped_unwrapped
    # splice joining only matters for command-word glue ('r'm, r\\m, r$'m'),
    # which survives literal-stripping; deriving from stripped-only entries
    # keeps data literals like `echo 'find . -delete'` out of this variant
    spliced = [splice_normalize(s) for s in stripped_unwrapped]
    flagnorm = [flag_normalize(strip_wrappers(s)) for s in stripped]
    # Quote-unbalanced fragments come from splitting INSIDE a quoted literal
    # (`echo "done; rm -rf out"`); a real command with an unterminated quote
    # would error in the shell anyway, so skip them for the unix patterns.
    # Raw-derived variants are matched quote-aware so matches inside data
    # literals (`echo 'find . -delete'`) do not count.
    for variant, aware in ((unwrapped, True), (spliced, False), (flagnorm, False)):
        balanced = [s for s in variant
                    if s.count('"') % 2 == 0 and s.count("'") % 2 == 0]
        hit = (match_patterns_quote_aware(balanced, UNIX_DELETION_PATTERNS) if aware
               else match_patterns(balanced, UNIX_DELETION_PATTERNS))
        if hit:
            return hit

    # Glue/indirection checks run on every variant: literal-stripping can
    # delete the very splice evidence (`r"$(echo m)" -rf`) they hunt for.
    for variant in (segments, stripped, unwrapped, spliced):
        for segment in variant:
            first_tok = segment.strip().split(" ")[0] if segment.strip() else ""
            # an unpaired leading ' or " marks a split fragment, not a splice
            # (a leading $ is never an artifact — splits never cut inside $'x')
            if first_tok and first_tok[0] in "'\"" and first_tok.count(first_tok[0]) < 2:
                continue
            reason = git_clean_is_real(segment)
            if reason:
                return reason
            if VAR_ASSIGN.search(segment):
                return "deletion command smuggled through a variable assignment"
            if VAR_CMD_RECURSIVE.search(segment):
                return "variable-indirected command with recursive flags"
            # 14 Sep: a command word that is one complete quoted LITERAL
            # ("C:/Program Files/x.exe" ..., no $ ` inside) is a path, not a
            # splice; SPLICED_CMD_RECURSIVE otherwise denied every quoted
            # interpreter path followed by a flag containing 'r' (--version,
            # --porcelain, -r) whenever another suspect word shared the line.
            if (not QUOTED_LITERAL_CMD.match(segment)
                    and SPLICED_CMD_RECURSIVE.search(segment)):
                return "spliced/substituted command word with recursive flags"

    # `echo rm -rf x | bash` (and | ssh host bash, or a herestring feeding
    # bash -s) assembles a deletion after the guard's line of sight: the rm
    # token is not in command position, but feeding any rm+flag mention into
    # a shell is the assembly mechanism itself.
    rm_flag = re.search(r"\brm\b[^|;&\n]*\s-{1,2}[a-zA-Z]*r", command, re.IGNORECASE)
    if rm_flag and (
            re.search(r"\|&?\s*(?:[a-z]\S*\s+)*(bash|sh|zsh|dash)\b", command, re.IGNORECASE)
            or ("<<<" in command and re.search(r"\b(bash|sh|zsh|dash)(\.exe)?\b",
                                               command, re.IGNORECASE))):
        return "deletion command assembled and piped into a shell"
    return None


def resolve_candidate(path_str: str) -> Path:
    """Resolve a path candidate: strip \\\\?\\ prefixes, translate MSYS /c/...
    paths, expand ~, and resolve relative paths against the current cwd."""
    p = path_str
    if p.startswith("\\\\?\\UNC\\"):
        p = "\\\\" + p[6:]
    elif p.startswith("\\\\?\\") or p.startswith("\\\\\\.\\") or p.startswith("\\\\??\\"):
        p = p[4:]
    m = re.match(r"^/([a-zA-Z])/(.*)$", p)
    if m:  # MSYS/Git-Bash absolute path like /c/Users/...
        rest = m.group(2).replace("/", "\\")
        p = m.group(1).upper() + ":\\" + rest
    p = p.replace("/", "\\") if re.match(r"^[a-zA-Z]:", p) else p
    expanded = Path(os.path.expanduser(p))
    if not expanded.is_absolute():
        expanded = Path.cwd() / expanded
    return expanded.resolve()


def outside_project(resolved: Path) -> bool:
    r = str(resolved).casefold()
    root = str(PROJECT_ROOT).casefold()
    if r == root:
        return False  # the project root itself is not outside the project
    return not r.startswith(root + os.sep)


def check_write_target(path_str: str, dir_ok: bool = False) -> str:
    """Deny write targets outside the project, PowerShell provider paths, URLs
    (not local paths), and existing files with hardlinks (an in-project name
    can alias a file outside the tree). dir_ok=True permits an existing
    directory destination (cp/mv INTO a directory is normal; contents land
    inside it and the directory itself is already in-project)."""
    s = path_str.strip()
    if URL_PATH.match(s):
        return ""  # a URL, not a local path
    if PROVIDER_PATH.match(s):
        return (f"write target '{path_str}' is a PowerShell provider path, not a "
                f"filesystem location inside the project")
    try:
        resolved = resolve_candidate(s)
    except (OSError, ValueError, RuntimeError):
        return ""  # unresolvable: not enough evidence to deny
    if outside_project(resolved):
        return (f"write target '{path_str}' resolves outside the project root "
                f"({PROJECT_ROOT})")
    try:
        if os.path.isdir(resolved):
            if not dir_ok:
                return f"write target '{path_str}' is an existing directory"
        elif os.path.exists(resolved) and os.stat(resolved).st_nlink > 1:
            return (f"write target '{path_str}' is hardlinked (st_nlink > 1); "
                    f"writing through it could modify files outside the project")
    except OSError:
        pass
    return ""


# ---------------------------------------------------------------------------
# v5 (reliability build): explicit-path staging + routing-aware record lock.
# ---------------------------------------------------------------------------

GLOBAL_SETTINGS = Path.home() / ".claude" / "settings.json"
RECORD_DIR = PROJECT_ROOT / "record"

# `git add -A` / `--all` / bare `.` — the whole-tree sweep that mixed untracked
# prep files into record commits (the documented prep-loss mechanism).
GIT_ADD_ALL_RE = re.compile(
    r"\bgit\b[^|;&\n]*?\sadd\b[^|;&\n]*?"
    r"(\s-A\b|\s--all\b|(?<!\S)\.(?!\S))")

# Literal record/ write destinations in Bash: redirections, tee, cp/mv/rsync.
BASH_RECORD_WRITE_RE = re.compile(
    r"(?:\d)?>>?\s*[\"']?record[/\\]"
    r"|\btee\b[^|;&\n]*\s[\"']?record[/\\]"
    r"|\b(?:cp|mv|rsync|install)\b[^|;&\n]*\s(?:-\S+\s+)*[\"']?record[/\\]")


def git_add_all_offense(segments) -> str:
    for seg in segments:
        if GIT_ADD_ALL_RE.search(seg):
            return ("whole-tree staging (git add -A / --all / .) sweeps untracked "
                    "prep files into commits; stage explicit paths instead")
    return ""


def routing_is_zai() -> bool:
    """True when the CURRENT routing config sends requests to Z.ai — every
    subagent alias then maps to GLM, so the two reader families are the same
    model and any record/ registration would carry fake independence. Read at
    hook-execution time (env of the running session + global settings file)
    so a mid-session swap is caught by the next tool call."""
    base = os.environ.get("ANTHROPIC_BASE_URL", "")
    if "z.ai" in base:
        return True
    try:
        env = json.loads(GLOBAL_SETTINGS.read_text(encoding="utf-8")).get("env", {})
        return "z.ai" in str(env.get("ANTHROPIC_BASE_URL", ""))
    except (OSError, ValueError):
        return False


def in_record(path_str: str) -> bool:
    try:
        resolved = resolve_candidate(path_str.strip())
    except (OSError, ValueError, RuntimeError):
        return False
    r = str(resolved).casefold()
    return r.startswith(str(RECORD_DIR).casefold() + os.sep)


def _selftest_v5() -> int:
    results = []

    def segs(cmd):
        return [cmd]

    hits = ["git add -A", "git add --all", "git add .",
            "git add -A record", "git  add  .  ", "cd x && git add -A"]
    for h in hits:
        results.append((f"deny: {h!r}", bool(git_add_all_offense(segs(h)))))
    misses = ["git add record/persons.json", "git add tools/x.py",
              "git add ./tools", "git commit -m add", "git add -p"]
    for m in misses:
        results.append((f"allow: {m!r}", not git_add_all_offense(segs(m))))

    results.append(("redirect record write caught",
                    bool(BASH_RECORD_WRITE_RE.search("echo x > record/persons.json"))))
    results.append(("tee record caught",
                    bool(BASH_RECORD_WRITE_RE.search("python x | tee record/log.jsonl"))))
    results.append(("read-only record grep allowed",
                    not BASH_RECORD_WRITE_RE.search("grep Kaspar record/sources.json")))
    results.append(("scratch redirect allowed",
                    not BASH_RECORD_WRITE_RE.search("echo x > scratch/out.txt")))

    import tempfile
    global GLOBAL_SETTINGS
    saved_settings, saved_env = GLOBAL_SETTINGS, os.environ.get("ANTHROPIC_BASE_URL")
    try:
        tmpdir = Path(tempfile.mkdtemp(prefix="guard_v5_"))
        GLOBAL_SETTINGS = tmpdir / "settings.json"
        GLOBAL_SETTINGS.write_text(json.dumps(
            {"env": {"ANTHROPIC_BASE_URL": "https://api.z.ai/api/anthropic"}}),
            encoding="utf-8")
        os.environ.pop("ANTHROPIC_BASE_URL", None)
        results.append(("z.ai settings file detected", routing_is_zai()))
        results.append(("z.ai blocks record write",
                        routing_is_zai() and in_record("record/persons.json")))
        GLOBAL_SETTINGS.write_text(json.dumps({"env": {}}), encoding="utf-8")
        results.append(("anthropic-direct settings pass",
                        not routing_is_zai() and not in_record("tools/x.py")))
        results.append(("record path recognized",
                        in_record(str(PROJECT_ROOT / "record" / "readings.json"))))
    finally:
        GLOBAL_SETTINGS = saved_settings
        if saved_env is not None:
            os.environ["ANTHROPIC_BASE_URL"] = saved_env

    fails = sum(1 for _, ok in results if not ok)
    for name, ok in results:
        print(("PASS" if ok else "FAIL"), "|", name)
    print("V5 SELFTEST PASS" if not fails else f"V5 SELFTEST: {fails} FAILURES")
    return 1 if fails else 0


def _clean_operands(segment: str):
    """Operands of a command after flags, wrappers, redirections and trailing
    comments are removed."""
    seg = re.split(r"(?:^|\s)#", segment)[0]  # comment runs to end of segment
    tokens = []
    for t in re.split(r"\s+", seg.strip()):
        if not t or t.startswith("-"):
            continue
        if "<" in t or ">" in t or "&" in t:  # redirections / fd dups
            continue
        tokens.append(t.strip("'\""))
    return tokens[1:]  # drop the command word itself


def _is_literal_path(target: str, has_cd: bool) -> bool:
    """True if the target is a literal local path this hook can reason about:
    absolute (Windows or MSYS), ~-relative, or a relative path while the
    command does not cd elsewhere. URLs and variable expansions are skipped."""
    if "://" in target:
        return False
    if not target.strip():
        return False  # empty target: quote-stripping artifact, not a path
    if target.casefold() in SKIP_TARGETS or target.startswith("&") \
            or target.startswith("/dev/fd/"):
        return False
    if target.startswith("~") or re.match(r"^[a-zA-Z]:", target) \
            or re.match(r"^/[a-zA-Z]/", target) or target.startswith("\\\\") \
            or PROVIDER_PATH.match(target):
        return True
    if target.startswith("$") or "=" in target:
        return False
    return not has_cd


def _flag_value_tokens(tokens, flags):
    """Values following any of the given destination flags, plus inline
    --flag=value forms. Token comparison is quote-stripped so `curl "-o" x`
    is recognized like `curl -o x`."""
    out = []
    for i, t in enumerate(tokens):
        bare = t.strip("'\"")
        for flag in flags:
            if bare == flag and i + 1 < len(tokens):
                out.append(tokens[i + 1].strip("'\""))
            if bare.startswith(flag + "="):
                out.append(bare[len(flag) + 1:].strip("'\""))
    return out


def bash_write_offenses(command: str, segments):
    """Check literal write destinations in Bash commands: redirections, the
    write commands in DEST_FLAG_VALUES (flag values + last operand), tar/dd
    special forms, and PowerShell write cmdlets. Relative targets are resolved
    against the hook's cwd; if the command changes directory first, relative
    targets are skipped (their true location is unknowable from here)."""
    # Heredoc bodies are data, not command lines: destination checks run on
    # the command with cat/tee heredoc bodies removed (script text arriving
    # by `cat > file <<'EOF'` is not a command). Deletion checks in
    # command_is_dangerous still see the full command, and heredocs feeding
    # an interpreter keep their bodies here too — nothing is weakened.
    segments = split_segments(strip_heredoc_bodies(command))
    has_cd = any(re.search(r"(^|\s)(cd|pushd)\b", s) for s in segments)
    offenses = []

    def consider(target, dir_ok=False):
        if _is_literal_path(target, has_cd):
            why = check_write_target(target, dir_ok=dir_ok)
            if why:
                offenses.append(why)

    # command-wide PowerShell context: an extracted interpreter payload
    # (`powershell -Command "Set-Content ..."`) loses the word "powershell"
    # from its own segment, so the per-segment check alone would miss it.
    ps_any = bool(PS_CONTEXT.search(command))
    for segment in segments:
        seg = strip_multiline_literals(strip_wrappers(segment))
        # run destination extraction on both the literal-stripped segment and
        # its flag-normalized form, so quoted flags (`tar "-czf" /tmp/x`,
        # `curl "-o" /tmp/x`) expose their values
        for text in (seg, flag_normalize(seg)):
            _scan_segment(text, consider, has_cd, offenses, ps_any)

    return offenses


def _scan_segment(seg, consider, has_cd, offenses, ps_anywhere=False):
        scan = seg.replace(">&", ">").replace("&>", ">")  # legacy redirect forms
        for m in REDIRECT_RE.finditer(scan):
            consider(m.group(1).strip("'\""))

        first_word_m = re.match(r"^\s*([a-zA-Z0-9_.\\/:-]+)(?:\s|$)", seg.strip())
        first_word = (first_word_m.group(1).rsplit("\\", 1)[-1].rsplit("/", 1)[-1]
                      if first_word_m else "").lower()
        raw_tokens = re.split(r"\s+", seg.strip())
        operands = _clean_operands(seg)

        if first_word in DEST_FLAG_VALUES:
            for target in _flag_value_tokens(raw_tokens, DEST_FLAG_VALUES[first_word]):
                consider(target, dir_ok=True)
            has_t = bool(_flag_value_tokens(raw_tokens, ("-t", "--target-directory")))
            if operands and not has_t:
                consider(operands[-1], dir_ok=True)
        elif first_word.endswith("tar"):
            flags = " ".join(re.findall(r"(?:^|\s)--?(?:create|extract)", seg))
            creating = "c" in "".join(re.findall(r"(?:^|\s)-([a-zA-Z]+)", seg)) \
                       or "--create" in flags
            extracting = "x" in "".join(re.findall(r"(?:^|\s)-([a-zA-Z]+)", seg)) \
                         or "--extract" in flags
            dir_vals = [m2.group(1).strip("'\"") for m2 in re.finditer(
                r"(?:^|\s)-[a-zA-Z]*C\s+(\"[^\"]+\"|[^\s;|&]+)", seg)]
            dir_vals += [m2.group(1).strip("'\"") for m2 in re.finditer(
                r"--(?:directory|target)=('[^']+'|\"[^\"]+\"|[^\s;|&]+)", seg)]
            file_vals = [m2.group(1).strip("'\"") for m2 in re.finditer(
                r"(?:^|\s)-[a-zA-Z]*f\s+(\"[^\"]+\"|[^\s;|&]+)", seg)]
            file_vals += [m2.group(1).strip("'\"") for m2 in re.finditer(
                r"--file=(\"[^\"]+\"|[^\s;|&]+)", seg)]
            if creating:
                for target in file_vals:
                    consider(target)
                # GNU tar resolves a RELATIVE -f inside a preceding --directory:
                # an outside -C plus a relative archive name writes outside.
                outside_dir = any(_is_literal_path(d, has_cd) and
                                  check_write_target(d, dir_ok=True)
                                  for d in dir_vals)
                if outside_dir and any(not re.match(r"^[A-Za-z]:|^/|^~", f) for f in file_vals):
                    offenses.append(
                        f"tar writes a relative archive name inside an outside "
                        f"--directory ({dir_vals[0]})")
            if extracting:
                for target in dir_vals:
                    consider(target, dir_ok=True)
        elif first_word == "dd":
            for m2 in re.finditer(r"\bof=(\"[^\"]+\"|[^\s;|&]+)", seg, re.IGNORECASE):
                consider(m2.group(1).strip("'\""))

        if (PS_CONTEXT.search(seg) or ps_anywhere) and PS_WRITE_CMDS.search(seg):
            for m2 in PS_DEST_FLAG.finditer(seg):
                consider(m2.group(2).strip("'\""))
            # positional destination: first non-flag token after the cmdlet
            m3 = PS_WRITE_CMDS.search(seg)
            for tok in seg[m3.end():].replace("\"", " ").replace("'", " ").split():
                if tok.startswith("-") or tok.upper() in ("-PATH",):
                    continue
                consider(tok)
                break
            # provider namespaces passed anywhere (HKLM:, Cert:, Env:, ...)
            for tok in seg.replace("\"", " ").replace("'", " ").split():
                if PROVIDER_PATH.match(tok) and not URL_PATH.match(tok):
                    consider(tok)


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest_v5()
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        # Unparseable stdin: fail open with a warning rather than guessing.
        print(f"[pre-tool-guard] unparseable payload, allowing: {raw[:200]!r}",
              file=sys.stderr)
        return 0
    if not isinstance(payload, dict):
        print(f"[pre-tool-guard] non-object payload, allowing: {raw[:200]!r}",
              file=sys.stderr)
        return 0

    tool_name = payload.get("tool_name", "")
    if not isinstance(tool_name, str):
        tool_name = ""
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        # Claude Code always sends tool_input as an object. Anything else on a
        # guarded tool cannot be inspected: fail closed.
        if tool_name == "Bash" or tool_name in FILE_TOOLS:
            return deny(f"tool_input for {tool_name} is not an object; refusing "
                        f"an unverifiable tool call.")
        tool_input = {}

    if tool_name == "Bash":
        command = tool_input.get("command")
        if command is None:
            return 0
        if not isinstance(command, str):
            return deny("Bash tool_input.command is not a string; refusing to "
                        "execute an unverifiable command.")
        segments = split_segments(command)
        hit = command_is_dangerous(command, segments)
        if hit:
            return deny(
                f"DENIED by hunter-knotts pre-tool guard: {hit} in the proposed "
                f"command. Recursive/whole-directory deletion is not permitted; "
                f"delete specific files explicitly instead. Command was: {command[:300]}"
            )
        # v5: explicit-path staging only (whole-tree sweeps lose prep files).
        why = git_add_all_offense(segments)
        if why:
            return deny(
                f"DENIED by hunter-knotts pre-tool guard (v5): {why}. "
                f"Command was: {command[:300]}"
            )
        # v5: under Z.ai routing every reader is GLM — record/ registration
        # would carry fake two-family independence. Infrastructure lanes
        # (tools/, .claude/, scratch/) are unaffected.
        if routing_is_zai() and BASH_RECORD_WRITE_RE.search(command):
            return deny(
                "DENIED by hunter-knotts pre-tool guard (v5): model routing is "
                "Z.ai (GLM serves every subagent), so registering record/ data "
                "now would create fake two-family independence — an evidentiary "
                "integrity violation. Record work waits for Anthropic routing. "
                f"Command was: {command[:300]}"
            )
        for why in bash_write_offenses(command, segments):
            return deny(
                f"DENIED by hunter-knotts pre-tool guard: {why}. File "
                f"modifications are restricted to the project directory. "
                f"Command was: {command[:300]}"
            )

    path_key = FILE_TOOLS.get(tool_name)
    if path_key:
        path_str = tool_input.get(path_key)
        if path_str is None:
            return 0
        if not isinstance(path_str, str):
            return deny(f"{path_key} is not a string; refusing unverifiable "
                        f"file modification.")
        why = check_write_target(path_str)
        if why:
            return deny(
                f"DENIED by hunter-knotts pre-tool guard: {why}. "
                f"File modifications are restricted to the project directory."
            )
        # v5: record/ is registration territory — closed under Z.ai routing.
        if routing_is_zai() and in_record(path_str):
            return deny(
                "DENIED by hunter-knotts pre-tool guard (v5): model routing is "
                "Z.ai (GLM serves every subagent), so the record's two-family "
                "independence would be fake. Write record/ data only from an "
                "Anthropic-routed session. Infrastructure paths (tools/, "
                ".claude/, scratch/) remain open."
            )

    # No objection: exit 0 with no stdout so the normal permission flow applies.
    return 0


if __name__ == "__main__":
    sys.exit(main())
