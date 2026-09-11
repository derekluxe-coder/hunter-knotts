#!/bin/sh
# install the commit-msg policy hook into .git/hooks (run from repo root)
cp tools/git-hooks/commit-msg .git/hooks/commit-msg
chmod +x .git/hooks/commit-msg 2>/dev/null
echo "commit-msg policy hook installed"
