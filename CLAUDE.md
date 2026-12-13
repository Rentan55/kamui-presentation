# CLAUDE.md

## swarm（複数エージェント並列実行）時のルール

swarm を使うときは、**起動する前に必ず swarm 数ぶんの git worktree を作成**し、各エージェントに 1 つずつ専用の worktree を割り当てること。エージェント同士で同じ作業ディレクトリを共有しない。

```bash
scripts/swarm-worktrees.sh create <swarm数>   # .worktrees/swarm-1 … swarm-N を作成
scripts/swarm-worktrees.sh list
scripts/swarm-worktrees.sh clean              # 作業完了・統合後に削除
```

- 各 worktree のブランチ名は `<現在のブランチ>-swarm-<i>`（ローカル専用、push しない）。
- 各エージェントには担当 worktree の絶対パス（例: `/home/user/kamui-presentation/.worktrees/swarm-1`）を渡し、その中だけで編集・コミットさせる。
- 全員の作業が終わったら、元のブランチに戻って各 `*-swarm-<i>` ブランチを merge（または cherry-pick）し、元のブランチだけを push する。
- 統合後に `clean` で worktree とブランチを片付ける。
