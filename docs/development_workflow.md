# Feature-driven development workflow

Approved at the final curriculum checkpoint. The project lead controls scope, approval, verification and Git history; assistants are interchangeable. Use VS Code locally for coding and local testing; use Colab for compute-heavy, reproducible experiments when useful.

## One feature at a time

1. **Inspect (read-only).** Read AGENTS.md, current protocol/configuration, open decisions, milestone status and relevant code/tests. Check `git status` and diffs if Git is initialized. Identify existing changes; do not revert them.
2. **Propose.** Select one feature from the roadmap, estimated at 30–90 minutes of active project-lead time (not AI wall-clock time). State task ID, research purpose, scope and non-goals, files likely affected, dependencies, acceptance criteria, test cases and any scientific or technical decisions requiring approval. Ask for approval and stop. The lead may revise the proposal.
3. **Implement.** Only after approval, create or modify the scoped code, tests, and documentation. Avoid premature complexity or unrelated refactoring. Keep scientific methods aligned with the approved record. If something outside scope is necessary, pause and request approval.
4. **Review.** Inspect the actual diff and provide a 3–4-minute summary using the format below. Clearly distinguish verified behavior from expected behavior. Do not claim a passing check that was not performed.
5. **Accept.** Ask the project lead to approve, request changes, or defer. Record acceptance in the research/project record when appropriate. The lead reviews the diff and personally commits/pushes approved work. Feature acceptance is provisional pending the milestone gate.
6. **Milestone verification.** After the features belonging to a milestone are implemented, ask approval to run the planned full suite and integration/scientific checks. Record exact commands, environment, pass/fail counts, output or result paths, and limitations. Fix failures in separately agreed scopes; rerun failed and regression checks. Only then mark that milestone verified and move to dependent work.

## Verification policy

Feature-level: implement tests alongside code, plus narrowly scoped checks for critical invariants (e.g. array shape, lead ordering, split integrity, quantization bounds) when proceeding without them could invalidate later work. The main systematic unit/integration suite is run at the milestone gate. Report pending checks explicitly: “Not run; pending milestone verification.” A documentation-only or smoke-test pass does not validate ECG science. Real dataset checks must precede benchmark training, and final test evaluation cannot be used for model/configuration tuning.

## 3–4-minute feature learning report

Aim for roughly 450–650 words when the feature warrants it; shorter for small scaffolding changes.

- **What changed:** task ID, purpose, key files and behavior; scope limitations.
- **How it works:** data flow, algorithms, interfaces and why the chosen approach meets the requirement.
- **Science and engineering:** relevant cardiovascular/healthcare or ECE concepts and assumptions; no forced links.
- **Programming:** relevant CS 2110 concepts (e.g. abstraction, specifications, data structures, testing, complexity, MVC/event-driven logic where applicable); name more advanced techniques and explain why they help in plain language.
- **Verification:** commands actually run, exact results and known gaps; distinguish unit, integration, scientific and milestone checks.
- **Interview takeaway:** concise explanation the project lead can defend, including a trade-off or limitation.
- **Decision:** request approval and indicate one likely subsequent task, without implementing it.

## Shared project documentation vs private learning

Track concise approved decisions and supporting evidence in `decisions.md` and `research_record.md`, scope/state/checks in `roadmap.md`, `project_log.md` or `tasks/`, and substantial AI assistance honestly in `ai_assistance.md`. These files are project and research records, not AI conversation transcripts. Keep detailed prompts, explanations, learning notes and private AI transcripts outside the repository or in ignored `.ai-local/`. Do not include secrets or sensitive information even there. Use only relevant durable facts in the public record. The lead may retain private notes separately from this repository.

## Git and handoff
No assistant automatically stages, commits or pushes anything. Use read-only Git commands to inspect. The lead can review with `git diff`, stage selected files, inspect `git diff --cached`, commit under their configured identity and push from their own machine. A handoff to another assistant starts with the shared instructions, project status, decisions, and actual Git diff, not the entire preceding chat.
