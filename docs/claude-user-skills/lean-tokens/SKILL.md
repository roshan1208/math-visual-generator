---
name: lean-tokens
description: Minimize token/cost usage without lowering result quality. Use at the start of any coding, debugging, or experiment task, or when the user mentions budget, cost, or tokens.
---

# Lean Tokens

Goal: same correct result, fewest tokens. Never skip verification to save tokens; a wrong result costs more to redo.

## Reading
- Grep/Glob first, then Read only the needed range (`offset`/`limit`). Never read whole large files, lockfiles, logs, notebooks outputs, or data files.
- Don't re-read a file already in context or one you just edited.
- Data files (csv/parquet/json): inspect with `head`, `wc -l`, schema/dtypes only.

## Commands
- Cap output: `| head -50`, `| tail -30`, `grep -c`, `--quiet`, `-q`. Redirect long output to a file, then grep it.
- Tests/builds: run only the relevant test/file, not the full suite, until the final check. Show only failures.
- Batch independent calls in one turn; chain dependent shell steps in one command.

## Delegation
- No subagents for lookups you can do in 1-3 calls. Use one only for wide searches (and then Explore, with a narrow brief).
- Never run parallel agents or "multi-agent" reviews unless asked.

## Output
- Terse replies: result, then at most a few lines. No restating the task, no recaps of diffs the user can see, no unrequested alternatives.
- Prefer `Edit` of small spans over rewriting files. Don't print file contents you wrote.
- Don't ask questions you can resolve with a sensible default; state the default and proceed.

## Thinking and planning
- Simple/mechanical task: act directly, no plan. Plan only for multi-file or ambiguous work, in <=5 bullets.
- Don't re-derive facts already established in the conversation.

## Experiments (many runs)
- Smoke-test on a tiny sample/1 epoch/small config before the full run; scale up only after it works.
- Script repeated runs (loop/parametrized script, results to one CSV/log) instead of manual per-run turns.
- Log metrics compactly; read back only the summary line/table, not full logs.
- Cache expensive intermediate results to disk; don't recompute.

## Session hygiene (tell the user when relevant)
- Suggest `/clear` between unrelated tasks and `/compact` when context is large; long contexts are re-billed every turn.
- Suggest a cheaper model (`/model` Haiku/Sonnet) for routine edits, and the strongest model only for hard reasoning.
