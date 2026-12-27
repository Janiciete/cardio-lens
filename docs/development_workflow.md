# Feature-driven development workflow

Approved at the final curriculum checkpoint. The project lead controls scope, approval, verification and Git history; assistants are interchangeable. Use VS Code locally for coding and local testing; use Colab for compute-heavy, reproducible experiments when useful.

## One feature at a time

1. **Inspect (read-only).** Start with the [README](../README.md), [research protocol](research_protocol.md), [configuration](../configs/mvp.json), [decisions](decisions.md), [roadmap](roadmap.md), [project log](project_log.md) and relevant code and tests. Check `git status` and diffs. Preserve existing changes.
2. **Propose.** Select one feature from the roadmap, estimated at 30–90 minutes of active project-lead time. State task ID, research purpose, scope and non-goals, files likely affected, dependencies, acceptance criteria, test cases and any scientific or technical decisions requiring approval. Include the [service assessment](#service-assessment). Ask for approval and stop. The lead may revise the proposal.
3. **Implement.** Only after approval, create or modify the scoped code, tests, and documentation. Avoid premature complexity or unrelated refactoring. Keep scientific methods aligned with the approved record. If something outside scope is necessary, pause and request approval.
4. **Review.** Inspect the actual diff and provide a 3–4-minute summary using the format below. Clearly distinguish verified behavior from expected behavior. Do not claim a passing check that was not performed.
5. **Accept.** Ask the project lead to decide on the technical evidence. Record approval, requested changes or deferral. After acceptance, provide the manual Git handoff. The lead reviews the diff and personally commits and pushes approved work. Feature acceptance remains provisional pending the milestone gate. [Learning assessment](#learning-assessment-after-publication) takes place separately.
6. **Milestone verification.** After the features belonging to a milestone are implemented, ask approval to run the planned full suite and integration/scientific checks. Record exact commands, environment, pass/fail counts, output or result paths, and limitations. Fix failures in separately agreed scopes; rerun failed and regression checks. Only then mark that milestone verified and move to dependent work.

## AI fluency in practice

- **Delegation.** Agree on what the assistant will draft, implement or check. Reserve scientific choices, scope, acceptance, service approvals and Git writes for the lead. Identify a calculation, diagnostic or design trade-off for the lead to explain independently.
- **Description.** Define inputs, constraints, outputs and a measurable pass condition before implementation. Include a case that should fail.
- **Discernment.** Check proposed code against its specification and research claims against evidence. Ask what else could explain a result and how to distinguish those explanations.
- **Diligence.** Record versions, commands, outcomes, uncertainties and actual contributions. Protect private material and patient separation. Distinguish a passing software check from a scientific finding.

## Service assessment

For every feature, compare relevant available resources with the existing local and Colab workflow. If the baseline is adequate, say why in one sentence. Favor research quality, reproducibility, maintainability, simplicity and total cost. A discount alone cannot justify adoption.

For each proposed service, answer these questions before requesting approval.

1. What specific problem or measured bottleneck would it solve?
2. Where does the local or Colab workflow fall short?
3. What technical benefit is expected and how would it be measured?
4. What usage, credits and out-of-pocket costs are likely, including after expiry? State assumptions, unknowns and a spending limit.
5. What data would leave the project? Address privacy, licensing, security, retention, access control and how a result could be reproduced without the provider.
6. What simpler alternative exists, and what trade-off favors adoption or deferral?

Obtain explicit lead approval for each applicable action before redeeming an offer, activating a service, creating infrastructure, incurring costs or adding a provider. Approval to implement a feature does not grant those permissions. Never disclose keys, credentials, redemption codes, private account information or restricted biomedical data.

## Verification policy

Feature-level: implement tests alongside code, plus narrowly scoped checks for critical invariants (e.g. array shape, lead ordering, split integrity, quantization bounds) when proceeding without them could invalidate later work. The main systematic unit/integration suite is run at the milestone gate. Report pending checks explicitly: “Not run; pending milestone verification.” A documentation-only or smoke-test pass does not validate ECG science. Real dataset checks must precede benchmark training, and final test evaluation cannot be used for model/configuration tuning.

## 3–4-minute feature and milestone learning report

Deliver this report in the conversation for each feature and milestone. Aim for roughly 450–650 words when warranted. Keep small changes shorter. Append a dated entry to the lead's private learning journal and maintain its contents list. Preserve earlier entries and distinguish the lead's work from assisted work and unknowns.

- **What changed:** task ID, purpose, key files and behavior; scope limitations.
- **How it works:** data flow, algorithms, interfaces and why the chosen approach meets the requirement.
- **Science and engineering:** relevant cardiovascular/healthcare or ECE concepts and assumptions; no forced links.
- **Programming:** relevant CS 2110 concepts (e.g. abstraction, specifications, data structures, testing, complexity, MVC/event-driven logic where applicable); name more advanced techniques and explain why they help in plain language.
- **Verification:** commands actually run, exact results and known gaps; distinguish unit, integration, scientific and milestone checks.
- **Interview takeaway:** concise explanation the project lead can defend, including a trade-off or limitation.
- **Decision:** request approval and indicate one likely subsequent task, without implementing it.

## Learning assessment after publication

Keep the technical report and dated private journal entry for each feature. Prepare multiple-choice assessment topics based on the completed work, covering programming, engineering, research methodology, troubleshooting and technical decisions. Record the assessment as pending. No quiz responses are required in Codex for acceptance or publication.

After personally committing and pushing the feature, the lead requests a repository review in a separate ChatGPT conversation. ChatGPT verifies the published changes before administering the assessment. Keep the assessment pending until the lead supplies results. Then append the reported results, misconceptions and recommended study topics to the private journal. Limit any claims about understanding to what the assessment supports. Keep personal assessment records out of the public repository.

## Shared project documentation vs private learning

Track approved decisions and evidence in `decisions.md` and `research_record.md`. Record scope, status and checks in `roadmap.md`, `project_log.md` or `tasks/`. Acknowledge substantial AI assistance in the public project record. Keep local assistant instructions, detailed prompts, learning notes and transcripts private. Contributors can follow this workflow using the published files alone. Keep secrets and sensitive information out of all notes.

## Git and handoff

Only the lead executes Git writes, including staging, committing, tagging and publishing. Assistants may inspect status, history, branches, refs and diffs, review correctness and privacy, draft commands and verify the resulting state read-only. This boundary applies to tools and automation too. A prior publication grants no future permission.

After each approved feature and milestone, provide a manual handoff with five parts.

1. Summarize what is ready for publication, the checks performed and any remaining limitations.
2. List the exact repository-relative paths to stage. Exclude private records, environments, secrets, raw data and generated models.
3. Propose a descriptive commit message. For a verified milestone, recommend an annotated tag for the reviewed commit.
4. Give terminal-ready commands for the lead in separate blocks for staging explicit paths, reviewing the entire staged diff and file list, committing, and pushing the intended branch. Never stage the whole tree. Stop for review if unrelated changes are already staged. Keep any milestone tag creation and tag push separate.
5. Provide post-push checks for the local commit, live remote branch, working tree and, when applicable, the annotated tag's target. Report only verified results.

Feature acceptance remains provisional until its milestone passes. The lead chooses when to publish. If there are no public changes to publish, say so and omit write commands. For a tool handoff, start from this workflow, project status, decisions and actual diff.
