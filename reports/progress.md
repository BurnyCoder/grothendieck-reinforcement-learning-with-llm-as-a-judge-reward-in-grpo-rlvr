# Research status

Updated 26 November 2026. The [independent audit](reviews/2026-11-26-scientific-audit.md) reports paired accuracy for the two saved prompts, reconciles the partial runtime diagnostic and documents the judge calibration failures. The [results summary](summary.md) and [machine-readable records](../results/scientific-audit/) contain the numerical results.

The registered trained-policy comparison and frozen-recipient transfer lack outcomes. The original cross-family judge also lacks the required qualification. No training or inference was part of this audit. The [plan](plan.md) preserves the earlier experiment sequence and its open prerequisites. Completion dates for those experiments are unknown.

A clean checkout reproduced the scored answers and publication figures from the pinned public inputs. The [comparison receipt](../results/scientific-audit/reproduction.json) lists the artifacts, their hashes and the treatment of export timestamps and PDF text.

Updated 8 December 2026. The [README](../README.md) now follows the research-summary format. It adds a summary image, a conference poster, an animated walkthrough, baseline outputs beside the locked reference answers and a per-stratum comparison; all of these are generated from saved records by `report`. The step-by-step execution order moved verbatim to [docs/execution-order.md](../docs/execution-order.md). A fresh clone of that branch replayed the audit from the same pinned inputs and matched every compared artifact; the receipt above was refreshed to cover the new README and figures. No new training, inference or scoring results were produced.
