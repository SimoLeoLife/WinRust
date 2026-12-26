# Tools for keeping the Italian (it) translation branch in sync

Helper scripts for the `i18n-italian` branch of this fork (WinRust PR: Italian UI language). They are not part of WinRust.

They expect this layout:

- `/home/claude/winrust`: a clone of the fork, with the branch being rebuilt checked out
- `/home/claude/old`: the tree of the last good `i18n-italian` commit (`git archive i18n-italian | tar -x -C /home/claude/old`)
- `/home/claude/tools`: these scripts
- `/home/claude/tr/extra.json`: `{"English text": "Italian text"}` for texts that are new since the last good commit
- `/home/claude/harness`: an empty folder for the generated Rust check

Scripts:

- `rsi18n.py`: finds every `t!` / `tf!` call and where an `it:` arm goes
- `maps.py`: reads the existing Italian texts back from `/home/claude/old`
- `fill.py`: adds the missing `it:` arms; prints `MISS` for English texts that have no Italian yet
- `harness.py`: writes `/home/claude/harness/main.rs`, which compiles every Italian `tf!` template as `format!`
  (`rustc --edition 2024 main.rs`)
