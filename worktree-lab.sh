#!/bin/sh
# Two Git tasks in one temporary repository. Requires Git 2.28+ and a POSIX shell.
# Read the companion guide at https://darkapi.ai/guides/parallel-worktrees.html
set -eu
umask 077
# Always isolate the demo from the caller's repository, config and identity.
demo=$(mktemp -d /tmp/dark-worktrees.XXXXXXXX)
cleanup_demo() {
  case "$demo" in
    /tmp/dark-worktrees.????????) rm -rf -- "$demo" ;;
  esac
}
trap cleanup_demo EXIT
trap 'exit 1' HUP INT TERM
mkdir "$demo/home" "$demo/repo" "$demo/empty"
cd "$demo/repo"
demo_git() {
  env -i HOME="$demo/home" PATH="$PATH" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null \
    git -c core.hooksPath=/dev/null -c user.name='Local example' -c user.email='demo@example.invalid' "$@"
}
demo_git init -q --template="$demo/empty" -b main
printf 'Search results\n' > search.txt
printf 'Quick start\n' > guide.txt
demo_git add -- search.txt guide.txt
demo_git commit -q -m 'Create sample files'
demo_git worktree add -q -b fix/search ../search HEAD
demo_git worktree add -q -b docs/guide ../guide HEAD
printf 'Sort by relevance\n' >> ../search/search.txt
printf 'Add a first-run example\n' >> ../guide/guide.txt
printf 'Git worktrees for two independent edits\n\n'
for folder in repo search guide; do
  printf '%s/\n' "$folder"
  demo_git -C "../$folder" status --short --branch
done
test -z "$(demo_git status --porcelain)"
test "$(demo_git -C ../search diff --name-only)" = 'search.txt'
test "$(demo_git -C ../guide diff --name-only)" = 'guide.txt'
test "$(demo_git -C ../search branch --show-current)" = 'fix/search'
test "$(demo_git -C ../guide branch --show-current)" = 'docs/guide'
printf '\nThe two edits stayed in their own folders. The main branch is clean.\n'
printf 'The temporary demo is removed on exit.\n'
