# Model execution order and postponed model sequence

Moved verbatim from the README on 2026-12-08 to keep the overview readable; the run matrix and current status remain in the [README](../README.md#run-matrix). Links are rewritten relative to `docs/`.

## Model execution order

This is the current [exploratory execution plan](../reports/plan.md), including the
GPU model transitions. **At this documentation milestone, the previous baseline
and its queue remain postponed. The smaller setup passed its maximum-length
backward check and, after the published compact-output repair, its save/resume
check with the 2B judge loaded. Ordinary and prompted primary generation are complete.** The saved
pilot adapters are retained as execution evidence and excluded from comparisons.
The feasibility evidence is published; follow this sequence from the unmodified base.
The first theory-bonus attempt subsequently stopped on allocator-cache growth.
Complete the registered runtime diagnostic before activating amended comparative
training; preserve the interrupted run and start comparative adapters fresh.
Live progress belongs in the dashboard and timestamped logs; this publication
snapshot is not a liveness check. CLI commands execute individual phases.

1. **Ordinary baseline:** load the unmodified Qwen policy on the GPU and generate
   the 400 primary-test answers with the ordinary solve-and-explain prompt. No
   weights change and neither judge is needed. Save each answer for later scoring.
2. **Prompted baseline:** use the same base weights, problems and decoding settings,
   adding the rising-sea instruction to develop justified frameworks, reusable
   consequences and valid nonstandard connections. The comparison measures
   prompting alone. Start after confirming all ordinary baseline answers were saved.
3. **Theory-bonus training, seed 42:** load a fresh policy adapter on the GPU and
   start frozen quantized Qwen3.5-2B on the same GPU. Sample four completions per training prompt,
   verify final answers, judge only correct responses, aggregate the composite
   reward in code and perform GRPO updates. The judge uses the quoted rubric and
   fixed conventional references. Calls are sequential: one accepted assessment
   per correct solution, with exact cache reuse and at most three attempts for
   contract/transport failures. Valid unfavorable judgments are never rerolled.
4. **Correctness-only training, seed 42:** restart from the original base with a
   fresh adapter. Use the same training prompts, task order and budgets, but
   reward only verified correctness; no LLM judge is called. Both training arms
   use ordinary policy prompts, so the theory arm's additional incentive comes
   from its reward. Save and publish each completed training milestone.
5. **Frozen comparison generation:** load the ordinary base, prompted base,
   theory-seed42 adapter and correctness-seed42 adapter separately. Reuse saved
   baseline outputs and generate missing primary outputs, each configuration's
   200 OOD answers, and reusable notes on the 100 isolated transfer sources.
   Source-note prompts contain no target problems or target answers. No weights
   change; the 4B evaluator stays unloaded during policy generation.
6. **Independent scoring:** unload the policy, stop the Qwen judge and load frozen
   Qwen3.5-4B fully on GPU. Verify each saved primary/OOD final answer before
   judging correct responses with the frozen single-call rubric. The evaluator does not
   receive Qwen's scores. Compute accuracy, correctness-weighted theory/novelty,
   response lengths and the registered uncertainty estimates; publish the results.
7. **Frozen-recipient transfer:** unload the evaluator and reload the original 0.8B Qwen base
   without an adapter. Solve four fresh targets per source with no notes, related
   notes, or unrelated notes matched in token length, including baseline-generated
   notes. The note limit is 1,024 tokens. Verify recipient answers without an LLM
   judge or training updates. Freeze the source-run list before this phase;
   extending it later requires a separate amended transfer identity.
8. **Remaining seeds and controls:** continue through the training order below
   after the initial seed-42 comparisons. Generate and independently evaluate
   each resulting checkpoint, publishing each milestone. The shuffled control
   permutes bonuses among correct completions within a reward batch. The
   rubric-only control keeps the rubric while removing quotations and persona.

## Postponed model sequence

After the current small-model comparisons, the intended progression is to revisit
the saved larger setup, then investigate **10B+ → 100B+ → 1T+** model scales.
These phases are deferred; exact checkpoints, quantization and hardware for the
larger scales have not been selected. Vary policy and judge size separately where
feasible, using Qwen/Gemma models and local inference.

| Deferred stage | Policy to train or infer | Frozen judges and execution |
|---|---|---|
| Revisit the saved larger setup | Qwen3.5-2B, BF16 language LoRA; unmodified base for baselines and recipient transfer | Qwen3.5-9B Q4_K_M training judge; Gemma 4 12B UD-Q4_K_XL evaluator |
| Larger-scale studies | Candidate Qwen/Gemma policies at 10B+, then 100B+, then 1T+; checkpoints and training configurations unselected | Candidate larger judges, chosen separately from policy size; quantization, hardware and feasibility to be specified |
| Advanced research | Models to be selected under separate protocols | Agentic RL, Lean and more explicit programmatic rewards; details in the [deferred roadmap](future-research.md) |

The [saved larger-model configuration](../configs/history/exploratory-single-v2/models.lock.json)
used the 9B training judge on CPU and Gemma evaluation with partial GPU offload,
loaded separately from the policy. Reassess placement and throughput before
resuming that setup; these are not the current GPU judges. Its
[runtime configuration](../configs/history/exploratory-single-v2/judge-runtime.json)
and prior outcomes remain archived.

**Qwen3-1.7B FP8 is a legacy fallback only.** It remains in the model lock for
reproducibility, is not selected or scheduled, and requires a dated feasibility
amendment before use. The smaller Qwen3.5 experiment has no automatic model switch.
