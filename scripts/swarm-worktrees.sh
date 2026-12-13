#!/usr/bin/env bash
# swarm 用に git worktree をエージェント数ぶん作成・一覧・削除する。
#
#   scripts/swarm-worktrees.sh create <N> [base-ref]   # N 個作成（base-ref 省略時は現在の HEAD）
#   scripts/swarm-worktrees.sh list                    # swarm 用 worktree の一覧
#   scripts/swarm-worktrees.sh clean [--force]         # swarm 用 worktree とブランチを削除
#
# 作成先: <repo>/.worktrees/swarm-<i>  ブランチ: <現在のブランチ>-swarm-<i>
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
DIR="$ROOT/.worktrees"
cd "$ROOT"

base_branch() { git rev-parse --abbrev-ref HEAD; }

case "${1:-}" in
  create)
    n="${2:?使い方: $0 create <N> [base-ref]}"
    [[ "$n" =~ ^[1-9][0-9]*$ ]] || { echo "N は正の整数で指定してください" >&2; exit 1; }
    ref="${3:-HEAD}"
    prefix="$(base_branch)-swarm"
    mkdir -p "$DIR"
    for i in $(seq 1 "$n"); do
      path="$DIR/swarm-$i"; br="$prefix-$i"
      if [ -e "$path" ]; then echo "skip: $path は既に存在"; continue; fi
      if git show-ref --verify --quiet "refs/heads/$br"; then
        git worktree add "$path" "$br"
      else
        git worktree add -b "$br" "$path" "$ref"
      fi
    done
    git worktree list
    ;;
  list)
    git worktree list | grep "/.worktrees/swarm-" || echo "swarm 用 worktree はありません"
    ;;
  clean)
    force=""; [ "${2:-}" = "--force" ] && force="--force"
    for path in "$DIR"/swarm-*; do
      [ -d "$path" ] || continue
      br="$(git -C "$path" rev-parse --abbrev-ref HEAD)"
      git worktree remove $force "$path"
      git branch -D "$br" >/dev/null && echo "removed: $path ($br)"
    done
    git worktree prune
    ;;
  *)
    sed -n '2,8p' "$0"; exit 1 ;;
esac
