# CardioLens research record

A chronological research notebook documenting the human-led engineering and scientific process. Use decision IDs from decisions.md for rationale; do not paste AI transcripts. Distinguish planned methods, observed measurements, verified results, and unresolved questions.

## Discovery and protocol (previously approved)
- Motivation: investigate resource/performance trade-offs for ECG acquisition, particularly for remote or resource-constrained healthcare settings; no hardware or clinical validation claimed.
- Focused literature review explored PTB-XL, ECG benchmarking, reduced leads, sampling and ADC approaches. References and limits are recorded in research_protocol.md.
- Scope selected: multi-label five-superclass classification; software-only virtual acquisition; fixed ADC range to be checked with training data; RF baseline required with CNN optional; local + Colab; Streamlit before design. Decisions D-001–D-018 capture approved scope and planned methods.
- Evidence: approved written scope/protocol, not empirical results. No data or code experiments performed in the original scaffold.

## Curriculum and final workflow checkpoint (2026-12-26)
- Completed and approved all 15 lessons across science, programming and development workflow.
- Project lead approved unweighted and class-weighted baselines; deferred synthetic training data (D-010).
- Approved interchangeable AI tooling, Codex in VS Code initially, feature-level approval, 30–90 min tasks, milestone testing, public repository from the start, private detailed AI notes, and a flexible 42-hour remaining target (D-019–D-023).
- Total active time reported by the lead: 6 hours. Breakdown unavailable.
- Starter revision prepared: shared agent rules, research decision register, workflow and roadmap. No actual ECG dataset loaded, model trained, or website deployed.
- Verification to be recorded in project_log.md, including starter config tests actually run and environments not yet checked.

## Append a research session
- Date / session ID:
- Research question or engineering objective:
- Decision IDs and associated reasons (include alternatives, trade-offs, approval):
- Methods and inputs (dataset version, split, configuration, code version, environment and seed as applicable):
- Actual observations, units and checks; exact command/result paths:
- Interpretation, limitations and potential confounders:
- Deviations and why (new decision ID if methodology changed):
- Open questions / next proposed action:
- Active time reported by lead:

Do not enter estimated results as observations. Keep experiment manifests and compact result files under results/ when produced. Link evidence by relative path or commit after the lead creates it; no fabricated commit IDs.
