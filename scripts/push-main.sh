#!/bin/sh
set -eu
expected=https://github.com/ometere123/concord-.git
test "$(git branch --show-current)" = main
test "$(git remote get-url --all origin)" = "$expected"
test "$(git remote get-url --push --all origin)" = "$expected"
test -z "$(git status --porcelain)"
printf 'Verified destination %s on main\n' "$expected"
git ls-remote --heads origin
git push -u origin refs/heads/main:refs/heads/main
