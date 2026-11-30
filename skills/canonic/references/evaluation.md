# Evaluate the workspace and the skill

A structural PASS is not semantic success. For changed routes, use a cold session (no previous conversation, only normal entry point/tools), trace its reads and compare expected source, current state, next action and constraints against known evidence. Include missing/stale inputs and conflicting or untrusted data where relevant. Do not manufacture success from an agent's assertion. Record blocked/unavailable checks explicitly.

## Comparative evaluation (when improving the skill itself)
Compare no skill, ICM Architect, current Canonic and candidate Canonic on identical task fixtures or isolated copies. Pin skill revision, model, reasoning effort, tool permissions, input and budget; randomize order and repeat independent sessions. Use a predeclared rubric, ground truth and preferably blinded scoring for subjective outputs. Include:
- small existing workspace that needs no redesign;
- multi-stage handoff with a failed/stale check, cold continuation after an interruption;
- mixed live/legacy/planned system and risky move with external dependency and name collision;
- growing record collection, source-based knowledge task with misleading excerpt, untrusted instructions and sensitive material;
- genuinely parallel task vs tightly sequential task;
- repeated updates to expose drift.

Track task correctness, source/authority accuracy, unnecessary reads and tokens (actual when available), time/cost, interventions, recovery, extra files, regression/security failures and maintenance after repeated edits. Compare paired results and disclose sample size, variance and missing telemetry. Reject changes that harm safety or correctness; retain complexity only when benefit is demonstrated. Separate script unit tests from agent-level experiments. A specification or fixture is not a completed benchmark.

Sources: [OpenAI harness engineering](https://openai.com/index/harness-engineering/), [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Google agent scaling research](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/).
