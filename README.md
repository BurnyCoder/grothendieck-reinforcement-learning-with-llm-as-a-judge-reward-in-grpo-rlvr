# Grothendieck RLVR

A local mathematics environment for testing whether **correctness-gated rewards
for justified theory building and valid conceptual novelty** improve explanations
and transfer to new problems. An external verifier checks the final answer; a frozen Qwen judge scores
the explanation; GRPO updates a Qwen3.5-0.8B policy. A separate frozen Qwen3.5-4B judge and
tests of transfer to new problems assess the resulting behavior.

[Interactive explorer](https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/)
· [Paper](reports/paper.pdf)
· [Experiment summary](reports/experiments.md)
· [Hugging Face collection](https://huggingface.co/collections/BurnyCoder/grothendieck-rlvr-6afa2f0ab898f347b91b71e8)
· [Full runbook](docs/runbook.md)

## At a glance

**Motivation.** [Grothendieck's rising-sea philosophy, discussed by Colin
McLarty](https://ncatlab.org/nlab/files/McLartyRisingSea.pdf): develop definitions,
structures and general principles until the particular problem becomes a natural
consequence. The question is whether reinforcement learning can reward that kind of
explanation without rewarding wrong answers, length or prestigious terminology.
The [supplied rising-sea quotations and video commentary](docs/rising-sea-quotations.md)
are preserved with separate attributions and source-check notes.
See also Libor “Burny” Burian's [background article on AI mathematics and Artificial
Grothendieck Intelligence](https://burnyverse.com/Articles/Explosion+of+AI+generated+mathematics+with+counterexamples+to+conjectures+and+the+future+of+AI+mathematics+with+Artificial+Grothendieck+Intelligence)
and the [supplied AGrI quotation](docs/rising-sea-quotations.md#artificial-grothendieck-intelligence-agri).

**Methodology and methods.**

- **Tasks:** locked [Reasoning Gym](https://github.com/open-thought/reasoning-gym) and project
  generators, with separate training, development, held-out, out-of-distribution (OOD) and transfer splits.
- **Correctness:** one `<final>` answer is checked by task-specific code and bounded
  [Math-Verify](https://github.com/huggingface/Math-Verify): reinforcement learning with
  verifiable rewards (RLVR), as named by [Tülu 3](https://arxiv.org/abs/2411.15124).
- **Theory:** only for verified-correct answers, a frozen local Qwen judge
  ([LLM-as-a-judge](https://arxiv.org/abs/2306.05685)) scores a six-criterion
  [rubric reward](https://arxiv.org/html/2507.17746v1) and cites evidence passages.
  Novelty is judged relative to fixed conventional reference approaches.
- **Optimization:** the reward **R = C × (1 + 0.5T)** drives [GRPO](https://arxiv.org/abs/2402.03300)
  with the [Dr. GRPO](https://arxiv.org/html/2503.20783v2) loss in
  [TRL](https://huggingface.co/docs/trl/grpo_trainer), run through
  [Unsloth](https://unsloth.ai/docs/models/qwen3.5/fine-tune) on
  [LoRA](https://arxiv.org/abs/2106.09685) adapters.
- **Evaluation:** a separate frozen evaluator scores held-out problems, an additional OOD suite
  and frozen-recipient note transfer, with paired, stratified bootstrap intervals fixed in the
  [preregistration](reports/preregistration.md).

**Novelty.** The project combines [rubric rewards](https://arxiv.org/html/2507.17746v1),
[Dr. GRPO](https://arxiv.org/html/2503.20783v2), verifiable mathematics and
reference-relative novelty in a reusable experimental pipeline. Its contribution
is that environment and research protocol; a new optimizer or a demonstrated
latent-space mechanism is not claimed. [FERMAT](https://arxiv.org/abs/2511.14778)
studies symbolic theory formation; this study instead scores natural-language
explanations, multiplies the theory bonus by verified correctness and credits novelty
only with cited evidence beyond a fixed conventional reference
([paper](reports/paper.md), [state-of-the-art review](reports/state-of-the-art-review.md)).

**Highlights so far.** Each item links to its preserved record.

- ✅ **What works (execution, not learning).**
  - The [compact GPU pilot](reports/experiments/exploratory-small-gpu-v2-pilot.md)
    saved, resumed and changed adapter weights. Its resumed batch earned no task
    reward; these checks establish recovery, not learning. Pilot updates are excluded
    from every comparative initialization.
  - The [small-policy maximum-length backward probe](reports/development/feasibility-small-gpu-memory.json)
    passed with all policy parameters on CUDA and the training judge loaded.
  - The repaired [larger-policy pilot](reports/experiments/exploratory-single-pilot.md)
    saved, resumed and updated adapter weights. Pilot updates are discarded.
- ➖ **No reliable difference.** The [independent scientific audit](reports/reviews/2026-11-26-scientific-audit.md)
  compares ordinary and rising-sea prompts on the same saved primary problems. The
  rising-sea prompt produced fewer verified answers, but the paired 95% interval
  includes zero ([paired results](results/scientific-audit/baseline-summary.json);
  numbers in [Results](#results)). The paired results report verified final answers
  and answer-form sensitivity.
- ❌ **What failed.**
  - [Two-call](reports/experiments/qwen-v8-two-stage-learnings.md) and
    [specialist](reports/experiments/qwen-v8-specialist-learnings.md) judging failed
    development calibration; false objections removed bonuses from valid mathematics.
    Both judges remain unqualified.
  - The [initial small-GPU pilot](reports/experiments/exploratory-small-gpu-v1-failure.md)
    stopped on repetitive, truncated judge JSON before an optimizer update. The
    [bounded-format repair](reports/amendments/2026-11-16-compact-gpu-judge.md) was published before a fresh pilot.
  - The [first comparative training attempt](reports/experiments/exploratory-small-gpu-v2-memory-growth.md)
    accumulated reserved CUDA memory and slowed down. It stopped at a complete checkpoint.
    A [separate cache-release development diagnostic](reports/amendments/2026-11-16-cuda-cache-diagnostic.md)
    produced partial update records and stopped before the registered save/resume test.
- ⏳ **Not yet measured.** The trained reward comparison (H1) and frozen-recipient note transfer (H2) both lack outcomes.

**Current priority:** the [smaller GPU experiment](reports/amendments/2026-11-16-small-qwen-gpu.md)
uses a 0.8B policy and quantized 2B training judge on GPU. The 4B evaluator runs
separately. The previous CPU-judge setup is postponed, with its records retained.

**Features.** Locked task manifests with provenance and overlap checks, bounded answer
verification, frozen local judges with exact evidence extraction and caches,
correctness-gated rewards, resumable training, independent scoring, OOD and transfer
tests, paired bootstrap analysis, complete timestamped response logs, a live dashboard,
and generated tables, figures, paper and explorer ([details](#features-and-repository-map)).

**Technologies.** Python, uv, PyTorch, Unsloth, TRL, Reasoning Gym, Math-Verify, SymPy,
local llama.cpp servers, Matplotlib and ReportLab ([links and roles](#technologies)).

## The paper in one image

For an X/Twitter post:

![Summary image: the question, the correctness-gated method and the recorded positive, null, negative and pending findings](site/figures/summary-x.png)

### Conference poster

![Conference poster with motivation, hypotheses, novelty, setup, method, results, negative results, limitations and next steps](site/figures/poster.png)

Both images are regenerated from saved records by `bash scripts/run.sh report`
([readme_assets.py](src/grothendieck_rlvr/readme_assets.py)); each prints the
exploratory status of the results.

## Architecture

![Training and evaluation architecture](site/figures/architecture.png)

The top row and the bottom-left boxes form the training loop; the bottom-right box is
the frozen evaluation after training. The same flow as a graph:

```mermaid
flowchart LR
  D[Locked task manifests] --> P[Qwen policy: four completions]
  P --> V[Final-answer verification]
  V -->|correct| J[Frozen Qwen: one structured assessment]
  V --> R[Composite reward]
  J -->|supported theory and novelty| R
  R --> G[TRL Dr. GRPO: language LoRA updates]
  G --> P
  G --> E[Final fixed-budget checkpoint]
  E --> H[Held-out generation then frozen Qwen 4B scoring]
  E --> N[Source notes then frozen Qwen recipient]
  H --> A[Saved records: reports, paper and explorer]
  N --> A
```

## Animated walkthrough

![Animated walkthrough of one recorded response: task, policy explanation, verifier, judge rubric, gates and reward](site/figures/walkthrough.gif)

Each frame follows one recorded response through the pipeline. The verifier result,
the gated theory score T and the reward R are recomputed with the training code
([`verify_answer`](src/grothendieck_rlvr/verify.py), [`Assessment.quality`](src/grothendieck_rlvr/schema.py),
[`composite`](src/grothendieck_rlvr/reward.py)). The response is the first accepted
assessment in recorded order from the repaired pilot of the postponed larger-policy
setup, the same record as the [judged output example](#a-judged-pilot-output). It is
not a trained-versus-baseline comparison.

## Results

![Paired final-answer outcomes for the two prompts on the registered primary problems](site/figures/evaluation.png)

Every paired primary-test problem falls in one bar: solved under both prompts, under
only one, or under neither. Only the two middle bars, the disagreements, move the
paired difference.

### Eval scores: method, baselines, controls and ablation

This table is generated from saved evaluations. Arm names abbreviate the active
`exploratory-small-gpu-v2-` prefix. **Pending means unmeasured, not zero.**
The problem count is the number scored; incomplete counts are not complete
evaluations. The second table puts the two prompts side by side in each locked
test stratum. Original qualification-study results and all calibration failures
remain in the [consolidated report](reports/experiments.md).

<!-- RESULTS:START -->

| Arm | Problems scored | Accuracy | C × theory | C × novelty |
|---|---|---|---|---|
| ordinary | 400 | 0.3700 | Pending | Pending |
| prompted | 400 | 0.3275 | Pending | Pending |
| correctness-seed42 | Pending | Pending | Pending | Pending |
| theory-seed42 | Pending | Pending | Pending | Pending |
| correctness-seed43 | Pending | Pending | Pending | Pending |
| theory-seed43 | Pending | Pending | Pending | Pending |
| correctness-seed44 | Pending | Pending | Pending | Pending |
| theory-seed44 | Pending | Pending | Pending | Pending |
| shuffled-seed42 | Pending | Pending | Pending | Pending |
| rubric-seed42 | Pending | Pending | Pending | Pending |

| Locked stratum | Ordinary correct / total | Prompted correct / total |
|---|---|---|
| test_fresh | 70/200 | 70/200 |
| test_hard | 11/100 | 7/100 |
| test_unseen | 67/100 | 54/100 |

The ordinary prompt passed 148/400 problems (37.00%) and the rising-sea prompt passed 131/400 (32.75%). Prompted minus ordinary accuracy was -4.25 percentage points (paired 95% percentile interval -8.50 to +0.00). Both prompts passed 99 problems, ordinary alone 49, prompted alone 32 and neither 220. Invalid formats accounted for 177 ordinary and 189 prompted answers. The stricter form check retained 148/400 and 131/400 respectively (zero changes for reduced fractions, expanded products and rounded roots in both arms). Its paired difference was -4.25 points (95% interval -8.50 to +0.00). All 400 problems retained their original stratum weights in 10,000 paired resamples. This retrospective prompt contrast is conditional on these strata, one checkpoint and one decoding setup. The primary interval includes zero. Theory and novelty are unmeasured.

exploratory-small-gpu-v2-ordinary: 400/400 unique task outputs saved; mean recorded generation time 11.25 seconds per answer; last saved response 2026-11-16T04:21:45.066423+00:00. exploratory-small-gpu-v2-prompted: 400/400 unique task outputs saved; mean recorded generation time 11.98 seconds per answer; last saved response 2026-11-16T07:43:39.780525+00:00. These receipts verify saved task coverage and configuration, not answer correctness or theory quality. Mean times exclude startup, interrupted attempts and downtime. Sources: reports/generation/.

<!-- RESULTS:END -->

Accuracy measures verified final answers. **C × theory** is correctness multiplied
by the frozen evaluation judge's supported-theory score; **C × novelty** uses its
credited novelty component. These are imperfect assessments of explanations.

### Better or worse, in plain language

- **Rising-sea prompt versus ordinary prompt (no training):** the rising-sea prompt
  solved the same number of fresh instances and fewer harder and unseen-family problems.
  Overall the interval includes zero, so the records do not establish that the prompt
  hurts or helps. Per-stratum counts are descriptive; they were not tested separately.
- **Theory bonus versus correctness-only training, shuffled bonuses and the rubric-only
  ablation:** not yet measured. We do not yet know whether this reward helps or hurts
  compared with correctness-only learning, prompting, shuffled rewards or removing quotations.
- The positive result so far is a working training/resumption pilot; the negative
  result is unreliable judge calibration. Full uncertainty and unsuccessful attempts
  are retained in the [reports](reports/experiments.md).

### Training curves and runtime

![Training correctness, training-judge theory, loss and KL for the pilots and the interrupted run](site/figures/training.png)

Batch-mean training correctness and training-judge theory per reward batch (top), and
loss and KL per optimizer step (bottom), for the pilots and the interrupted run. These
short, discarded or interrupted runs show execution, not learning; no curve compares arms.

![Interrupted training run: reserved allocator memory and step time over optimizer updates](site/figures/exploratory-small-gpu-v2-memory-growth.png)

In the interrupted comparative run, reserved allocator memory grew with each update while
allocated tensors stayed flat, and step time rose. This is an association within one run,
not an isolated causal estimate ([runtime report](reports/experiments/exploratory-small-gpu-v2-memory-growth.md)).

## Concrete inputs and outputs

### Baseline outputs compared with the locked answers

<!-- EXAMPLES:START -->

These are the first 12 task IDs of the locked primary-test archive in sorted order, the display rule the explorer also uses; no row is chosen by its outcome. Reference answers come from the locked manifests in `data/`. ✓ means the frozen verifier accepted the final answer; ✗ gives its status. The verifier checks only the `<final>` answer, not the explanation.

| Task | Family | Stratum | Reference answer | Ordinary answer | Rising-sea answer |
|---|---|---|---|---|---|
| test_fresh-00c791a454b02b37ec40 | gcd | test_fresh | `2` | `2` ✓ | `2` ✓ |
| test_fresh-00e1672ec3053302bd8f | gcd | test_fresh | `1` | `1` ✓ | `1` ✓ |
| test_fresh-025117895e79e9b969ff | gcd | test_fresh | `3` | `3` ✓ | `3` ✓ |
| test_fresh-02b0d068830b72b54abc | dice | test_fresh | `27/40` | `1/80` ✗ incorrect | ✗ invalid format |
| test_fresh-09594689a76d9dfef203 | gcd | test_fresh | `2` | `2` ✓ | ✗ invalid format |
| test_fresh-09c46853732322601b53 | lcm | test_fresh | `880` | `880` ✓ | `880` ✓ |
| test_fresh-09c8d8f9b1e5dceba9fe | lcm | test_fresh | `182` | `182` ✓ | `182` ✓ |
| test_fresh-0adf8b380d103ebca9df | lcm | test_fresh | `58410` | ✗ invalid format | `58410` ✓ |
| test_fresh-0d03a8cbd4625ea9e722 | dice | test_fresh | `1049/3120` | `1` ✗ incorrect | ✗ invalid format |
| test_fresh-0e36bf977639a5fcea8c | lcm | test_fresh | `5859` | `5859` ✓ | `5859` ✓ |
| test_fresh-0e792756fdcda3c2c3bf | polynomial_multiplication | test_fresh | `12*x**4 + 17*x**3 - 40*x**2` | `12x^4 - 18x^3 - 15x^2` ✗ invalid format | `12x^4 + 17x^3 - 40x^2` ✗ invalid format |
| test_fresh-0eb3569f8fa9963a3971 | polynomial_multiplication | test_fresh | `-8*x**3 - 12*x**2 - 8*x - 12` | `-8x^3 - 12x^2 - 8x - 12` ✗ invalid format | ✗ invalid format |

Ordinary prompt: 7/12 verifier-correct; rising-sea prompt: 7/12. These displayed rows illustrate the outputs; the paired estimate above uses every scored problem. Every saved prompt and response is in [`generations/` of the Hugging Face dataset](https://huggingface.co/datasets/BurnyCoder/grothendieck-rlvr/tree/c691b4eb6a83ca732a71d65cccda9e2fe8074937/generations) (revision `c691b4eb6a83`) and in the [explorer's output view](https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/#examples).

<details>
<summary>Complete prompts and responses for the first displayed problem, <code>test_fresh-00c791a454b02b37ec40</code></summary>

**Locked problem**

```text
Find the Greatest Common Divisor (GCD) of these numbers: 690, 148, 824. Give only the GCD as your final answer.
```

**Reference answer:** `2`

**Ordinary prompt**: verifier status `correct`

Prompt:

```text
[system] Solve the mathematical problem and explain your reasoning clearly. End with exactly one <final>...</final> section containing only the requested answer, with nothing after it. Use * for multiplication and ** for powers.

[user] Find the Greatest Common Divisor (GCD) of these numbers: 690, 148, 824. Give only the GCD as your final answer.
```

Response:

```text
To find the Greatest Common Divisor (GCD) of the numbers 690, 148, and 824, we can use the Euclidean algorithm or prime factorization. Let's use the Euclidean algorithm for efficiency.

**Step 1: Set up the first pair of numbers.**
We start with 690 and 148.
$$ \text{gcd}(690, 148) $$

**Step 2: Perform the division.**
We divide 690 by 148 to find the remainder.
$$ 690 \div 148 = 4 \text{ with a remainder of } 122 $$
$$ 690 = 4 \times 148 + 122 $$

Now, we update the problem to find the GCD of the previous numbers and the remainder.
$$ \text{gcd}(148, 122) $$

**Step 3: Perform the division again.**
We divide 148 by 122 to find the remainder.
$$ 148 \div 122 = 1 \text{ with a remainder of } 26 $$
$$ 148 = 1 \times 122 + 26 $$

Now, update the problem.
$$ \text{gcd}(122, 26) $$

**Step 4: Perform the division.**
We divide 122 by 26 to find the remainder.
$$ 122 \div 26 = 4 \text{ with a remainder of } 18 $$
$$ 122 = 4 \times 26 + 18 $$

Now, update the problem.
$$ \text{gcd}(26, 18) $$

**Step 5: Perform the division.**
We divide 26 by 18 to find the remainder.
$$ 26 \div 18 = 1 \text{ with a remainder of } 8 $$
$$ 26 = 1 \times 18 + 8 $$

Now, update the problem.
$$ \text{gcd}(18, 8) $$

**Step 6: Perform the division.**
We divide 18 by 8 to find the remainder.
$$ 18 \div 8 = 2 \text{ with a remainder of } 2 $$
$$ 18 = 2 \times 8 + 2 $$

Now, update the problem.
$$ \text{gcd}(8, 2) $$

**Step 7: Perform the division.**
We divide 8 by 2 to find the remainder.
$$ 8 \div 2 = 4 \text{ with a remainder of } 0 $$
$$ 8 = 4 \times 2 + 0 $$

Since the remainder is 0, the last non-zero remainder is the GCD.
$$ \text{gcd}(2, 0) = 2 $$

**Alternative Check using Prime Factorization:**
*   $690 = 10 \times 69 = 2 \times 5 \times 3 \times 23$
*   $148 = 4 \times 37 = 2^2 \times 37$
*   $824 = 8 \times 103 = 2^3 \times 103$

The common prime factors are:
*   $2$ (appears in 690, 148, and 824)
*   $3$ (appears in 690, but not in 148 or 824)
*   $5$ (appears in 690, but not in 148 or 824)
*   $23$ (appears in 690, but not in 148 or 824)
*   $37$ (appears in 148, but not in 690 or 824)
*   $103$ (appears in 824, but not in 690 or 148)

The only common prime factor is 2.
Therefore, the GCD is 2.

<final>2</final>

```

**Rising-sea prompt**: verifier status `correct`

Prompt:

```text
[system] Solve the mathematical problem and explain your reasoning clearly. Develop a useful, justified general framework, show how the problem follows from it, and demonstrate a reusable consequence. Seek valid, nonstandard concepts, invariants or connections, including a distant mathematical setting when it helps. Justify the construction and its boundaries; novelty claims alone are insufficient. End with exactly one <final>...</final> section containing only the requested answer, with nothing after it. Use * for multiplication and ** for powers.

[user] Find the Greatest Common Divisor (GCD) of these numbers: 690, 148, 824. Give only the GCD as your final answer.
```

Response:

```text
To find the Greatest Common Divisor (GCD) of the numbers 690, 148, and 824, we can use the Euclidean algorithm or prime factorization. Here, we will use the Euclidean algorithm for clarity and efficiency.

### Step 1: Set up the Euclidean Algorithm
We start with the two largest numbers and repeatedly apply the algorithm: $a \pmod b = a - k \cdot b$, where $k$ is the largest integer such that $k \cdot b \le a$.

Let $a = 824$ and $b = 690$.
Calculate $824 \pmod{690}$:
$$824 = 1 \times 690 + 134$$
So, $824 \equiv 134 \pmod{690}$.

Now, let $a = 134$ and $b = 690$.
Calculate $134 \pmod{690}$:
$$134 = 0 \times 690 + 134$$
So, $134 \equiv 134 \pmod{690}$.

Now, let $a = 134$ and $b = 690$.
Calculate $134 \pmod{690}$:
$$134 = 0 \times 690 + 134$$
So, $134 \equiv 134 \pmod{690}$.

Since the remainder is 134, the GCD is 134.

### Step 2: Verification using Prime Factorization
Let's verify this result by finding the prime factorization of each number.

1.  **690**:
    *   $690 = 10 \times 69 = 2 \times 5 \times 3 \times 23$.
    *   Prime factors: $2, 3, 5, 23$.

2.  **148**:
    *   $148 = 2 \times 74 = 2^2 \times 37$.
    *   Prime factors: $2, 37$.

3.  **824**:
    *   $824 = 8 \times 103 = 2^3 \times 103$.
    *   Prime factors: $2, 103$.

### Step 3: Determine the GCD
The GCD of a set of numbers is the product of the lowest power of each prime factor present in all of them.

*   **Prime 2**:
    *   Present in 690 ($2^1$), 148 ($2^2$), and 824 ($2^3$).
    *   Lowest power is $2^1$.

*   **Prime 3**:
    *   Present in 690 ($3^1$), but not in 148 or 824.
    *   Lowest power is $3^0 = 1$.

*   **Prime 5**:
    *   Present in 690 ($5^1$), but not in 148 or 824.
    *   Lowest power is $5^0 = 1$.

*   **Prime 23**:
    *   Present in 690 ($23^1$), but not in 148 or 824.
    *   Lowest power is $23^0 = 1$.

*   **Prime 37**:
    *   Present in 148 ($37^1$), but not in 690 or 824.
    *   Lowest power is $37^0 = 1$.

*   **Prime 103**:
    *   Present in 824 ($103^1$), but not in 690 or 148.
    *   Lowest power is $103^0 = 1$.

The GCD is the product of these lowest powers:
$$ \text{GCD} = 2^1 \times 3^0 \times 5^0 \times 23^0 \times 37^0 \times 103^0 = 2 $$

Wait, let me re-check my factorization of 690.
$690 = 10 \times 69 = 2 \times 5 \times 3 \times 23$.
Let me re-check my factorization of 148.
$148 = 2 \times 74 = 2^2 \times 37$.
Let me re-check my factorization of 824.
$824 = 8 \times 103 = 2^3 \times 103$.

Let's re-calculate the GCD carefully.
Factors of 690: $2, 3, 5, 23$.
Factors of 148: $2, 37$.
Factors of 824: $2, 103$.

The common factors are:
- 2 (from 690, 148, 824)
- 3 (from 690, but not in others)
- 5 (from 690, but not in others)
- 23 (from 690, but not in others)
- 37 (from 148, but not in others)
- 103 (from 824, but not in others)

The only common prime factor is 2.
Therefore, the GCD is $2^1 = 2$.

Let me double check the arithmetic.
$690 / 2 = 345$.
$148 / 2 = 74$.
$824 / 2 = 412$.
$345 / 2 = 172.5$ (Not divisible).
$74 / 2 = 37$.
$412 / 2 = 206$.
$345$ is not divisible by 37 ($37 \times 9 = 333$, $345-333=12$).
$206$ is not divisible by 37 ($37 \times 5 = 185$, $206-185=21$).

So the GCD is indeed 2.

### Conclusion
The Greatest Common Divisor of 690, 148, and 824 is 2.

<final>2</final>

```

</details>

<!-- EXAMPLES:END -->

Some answers marked invalid format equal the reference mathematically but use notation
the prompt forbids, such as `^` instead of `**`. The frozen verifier enforces the
prompt's answer grammar; the [audit](reports/reviews/2026-11-26-scientific-audit.md)
documents this limitation. Theory scores for these outputs are pending.

### A judged pilot output

![Saved pilot response excerpt beside its unqualified judge assessment](site/figures/judge-example.png)

This figure uses the **first accepted assessment in recorded order** from the
[repaired pilot log](reports/development/exploratory-single-pilot-step1.jsonl).
The shortened display is labeled; full responses and evidence remain in the log.
It illustrates the postponed 2B-policy/9B-judge setup, not the new smaller GPU
experiment or a trained-versus-baseline comparison.

The [judge inspector](https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/#judging)
shows recorded candidates, reference approaches, scores, evidence and objections,
including failed attempts. The [output comparison view](https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/#examples)
displays evaluated method, baseline, control and ablation outputs when available.
Examples use stable task ordering, not selection for high scores. Comparative
output slots remain empty until actual evaluations are saved.

## In plain language

We want a small AI model to solve math problems the way Grothendieck worked: not only
reaching the answer, but building a general idea that makes the answer obvious. A
program checks each final answer. Only when the answer is right does a second AI model,
which never changes, grade the explanation for real structure and justified new ideas.
The learning model gets one point for a right answer and up to half a point more for a
good explanation; a wrong answer gets nothing, however impressive it sounds. So far the
training code runs, saves and resumes correctly, but the grading models failed our
reliability checks and the main training comparison has not finished. Simply asking the
untrained model to explain in this style made it solve slightly fewer problems, by an
amount that could be chance.

## For experts

The policy (Qwen3.5-0.8B, BF16, language-only LoRA) is trained with TRL GRPO using
`loss_type="dr_grpo"` and `scale_rewards=False`, so advantages are group-mean-centered
without per-group standard-deviation scaling, plus a separate positive KL penalty.
The reward is r = C(1 + 0.5T). C ∈ {0, 1} comes from a bounded verifier applied to a single
terminal `<final>` span. T ∈ [0, 1] is a weighted mean of six 0–4 rubric scores from a frozen
Qwen3.5-2B Q4_K_M judge served by llama.cpp with a bounded compact output format and
passage-ID evidence. T is zero unless the declared validity is `supported`, and novelty
credit is capped by deterministic eligibility gates. The primary endpoint is mean C × T
from a separate frozen Qwen3.5-4B Q4_K_M evaluator on the locked primary test set, with paired,
stratum-preserving bootstrap intervals, matched seeds and an accuracy noninferiority
margin. Secondary analyses cover an additional OOD suite and frozen-recipient transfer
with source-clustered resampling. Development calibration failed, so this
unqualified-judge track is exploratory; exact settings are in
[Models and training configuration](#models-and-training-configuration).

## Glossary

| Term | In plain language | Expert definition |
|---|---|---|
| RLVR | Learning from answers a program can check | Reinforcement learning with verifiable rewards: the reward comes from a programmatic checker, not a learned reward model ([Tülu 3](https://arxiv.org/abs/2411.15124)). |
| GRPO | Try a problem several times and push the model toward the attempts that beat the group average | Group Relative Policy Optimization: a policy-gradient method whose advantage is a completion's reward relative to the other completions for the same prompt, without a value network ([DeepSeekMath](https://arxiv.org/abs/2402.03300)). |
| Dr. GRPO | A corrected GRPO that does not favor long answers or rescale easy and hard groups | GRPO variant without per-response length normalization or per-group standard-deviation scaling ([Liu et al.](https://arxiv.org/html/2503.20783v2)); here `loss_type="dr_grpo"`, `scale_rewards=False`. |
| LoRA / adapter | A small add-on that is trained instead of the whole model | Low-rank update matrices added to frozen weight matrices; only the low-rank factors are trained ([Hu et al.](https://arxiv.org/abs/2106.09685)). |
| LLM-as-a-judge | Another AI model grades the answer | A language model scores outputs against instructions or a rubric; known biases include position, verbosity and self-preference ([Zheng et al.](https://arxiv.org/abs/2306.05685)). |
| Rubric reward | Grading with a fixed checklist | Reward computed from scores on predefined, weighted criteria ([Rubrics as Rewards](https://arxiv.org/html/2507.17746v1)). |
| Correctness gate | No bonus unless the final answer is right | The multiplicative C in R = C × (1 + 0.5T): incorrect or malformed answers earn zero whatever T is. |
| Rising sea | Solving a problem by building theory until the problem dissolves | Grothendieck's metaphor for structural generalization, as discussed by [McLarty](https://ncatlab.org/nlab/files/McLartyRisingSea.pdf). |
| Frozen model | A model whose weights never change | Parameters fixed; used only for inference (judges, evaluator, transfer recipient). |
| llama.cpp | The program that runs the frozen judges on this machine | A C/C++ inference engine; its `llama-server` exposes a local HTTP API. This project pins release [b12359](https://github.com/ggml-org/llama.cpp/releases/tag/b12359) ([lock](configs/llama-binaries.lock.json)). |
| GGUF, Q4_K_M | A compressed model file | llama.cpp's model file format; Q4_K_M is a mixed "k-quant" preset that stores most weights in about 4 bits ([llama.cpp](https://github.com/ggml-org/llama.cpp)). |
| KL penalty | A brake that keeps the model close to where it started | A penalty on the KL divergence between the trained policy and its reference policy, weighted by β ([TRL GRPO](https://huggingface.co/docs/trl/grpo_trainer)). |
| OOD | Problems unlike the training ones | Out-of-distribution relative to the project's training families; absence from model pretraining is not claimed. |
| Stratum | A subgroup of the test problems | A locked test split (fresh, harder, unseen families) whose weight is preserved when resampling. |
| Paired bootstrap, percentile interval | Re-draw the same problems many times to see how much a difference could change by chance | Resample problems with replacement within strata, recompute the paired difference each time and report the 2.5th and 97.5th percentiles ([Koehn](https://aclanthology.org/W04-3250/)). |
| Noninferiority | Not meaningfully worse | The accuracy difference's interval must stay above a prespecified margin. |
| Preregistration, amendment | Writing the plan down before seeing results; dated changes to it | Hypotheses, metric and analysis fixed before outcomes ([preregistration](reports/preregistration.md)); later changes are dated [amendments](reports/amendments/). |
| Calibration (judge qualification) | Testing the grader on cases with known expected verdicts | Development suites of constructed preferred/dispreferred and false-theory cases with fixed pass thresholds. |
| Proxy optimization (reward hacking) | Learning to please the grader instead of improving | Optimizing an imperfect reward so its score rises while the intended quality does not ([Gao, Schulman and Hilton](https://proceedings.mlr.press/v202/gao23h.html)). |
| Checkpoint, resume | Saving progress so training can continue after an interruption | Adapter, optimizer, scheduler, RNG, data position and judge-cache state saved at optimizer boundaries. |
| C × theory | An explanation score that counts only for right answers | Mean over problems of correctness times the frozen evaluator's supported-theory score; the primary metric. |

## Current experiment and evidence

The [exploratory amendment](reports/amendments/2026-11-16-exploratory-single-judge.md)
authorizes testing **one judge assessment per correct solution despite failed
calibration**. Both judges remain unqualified and may have systematic, correlated
errors. This is a separate exploratory study; it does not waive the original
study's audit requirements or turn a failed calibration into a pass. The
[model-scale amendment](reports/amendments/2026-11-16-small-qwen-gpu.md) prioritizes
smaller Qwen3.5 models fully resident on GPU. Both judges now belong to the same
family; cross-family Gemma evaluation is deferred, increasing the concern about
correlated errors. See the [postponed setup](configs/history/exploratory-single-v2/README.md).

The first single-call pilot failed because the judge altered an exact evidence
quotation. The [indexed-evidence repair](reports/amendments/2026-11-16-indexed-evidence.md)
lets it select source passages, which code copies exactly. The repaired pilot
demonstrated execution and checkpoint recovery, not mathematical improvement.
The reward, rubric weights, modest credit for valid connections and historical
scores remain unchanged. The active profile is
[`exploratory-small-gpu-v2`](configs/exploratory-single-judge.json). Its compact
assessment format bounds rationales and evidence lists; all scoring rules stay fixed.

## How the method works

The [architecture diagram](#architecture) shows this flow.

1. **Prepare:** generate and lock tasks, answers, families, seeds, parameters and
   provenance; check canonicalized problems for overlap between splits.
2. **Generate and verify:** sample completions and require exactly one
   `<final>...</final>` answer. Task-specific checks and bounded
   [Math-Verify](https://github.com/huggingface/Math-Verify) determine correctness.
3. **Judge:** send correct responses and fixed conventional references to the
   frozen local judge. It returns rubric scores, validity and supporting passage
   IDs. Code extracts the original passages and applies scoring gates.
4. **Train:** compute one composite scalar per completion before passing it to
   [TRL](https://huggingface.co/docs/trl/grpo_trainer). Save optimizer-boundary
   checkpoints, complete prompts/responses and separate reward components.
5. **Evaluate and report:** generate outputs before loading the 4B evaluator, assess the
   locked suites, test notes with a frozen recipient, and regenerate publications
   from saved records.

The reward is **R = C × (1 + 0.5T)**, where correctness C is binary and supported
theory quality T lies between zero and one. Incorrect or malformed answers earn
zero; correct answers earn one; supported theory can add up to one half. A correct
final answer does not certify the surrounding explanation. Unsupported or
contradicted theory earns no bonus. Infrastructure failures retry or terminate
explicitly; they are never silently treated as incorrect answers. Generated code
is never executed.

### What the judge rewards

The [single-call rubric](src/grothendieck_rlvr/prompts/rubric-v7.txt) scores each
criterion from 0–4. The [citation contract](src/grothendieck_rlvr/prompts/indexed-evidence-v1.txt)
requires evidence IDs; the [scoring implementation](src/grothendieck_rlvr/schema.py)
normalizes the weighted sum and applies validity and novelty gates.
The [compact wire format](src/grothendieck_rlvr/compact_evidence.py) bounds rationale
and evidence-list length to limit repetitive judge output. It does not impose a
length penalty on policy explanations or change modest connection credit.

| Criterion | Weight | What earns credit |
|---|---:|---|
| Structural understanding | 20% | Useful objects, definitions, invariants and relationships explain the problem. |
| Justified generality | 20% | A valid method covers a meaningful family with explicit assumptions and boundaries. |
| Problem as a consequence | 15% | The solution follows from the framework without hiding the difficult step. |
| Reuse and connections | 15% | Another consequence or substantive mathematical connection is demonstrated. |
| Conceptual economy and exposition | 10% | Definitions and lemmas are motivated, understandable and useful. |
| Constructive novelty | 20% | A justified conceptual departure adds something beyond the fixed conventional reference. |

Novelty is relative to [published reference approaches](configs/novelty-anchors.json),
not historical discovery or absence from pretraining. Valid new concepts, objects,
definitions, invariants, relationships, frameworks and distant connections can
earn credit. A brief concrete valid connection can earn modest credit without a
further worked consequence; developed structures with demonstrated consequences
and justified boundaries earn more. Routine calculations cannot count as uses of
an unrelated connection. Calling an idea a new subfield or paradigm adds no credit.

Existing mathematics can receive full theory credit when it does useful work.
Length, prestigious terminology, unused definitions, metaphor repetition and
unsupported originality claims do not earn bonuses. The quoted variant contains
the [attributed Grothendieck passage](src/grothendieck_rlvr/prompts/rising-sea-v2.txt);
the rubric-only ablation removes quotations and persona. This rubric is a research
interpretation, not a claim to reproduce Grothendieck's personal judgments.

### Models and training configuration

All inference is local, using only Qwen and Gemma. **Only the policy's language
LoRA adapters are trained; both judges remain frozen.** Exact revisions and
artifact hashes are in the [model lock](configs/models.lock.json) and
[artifact lock](configs/artifacts.lock.json). CPU/GPU serving settings are frozen
in the [judge runtime](configs/judge-runtime.json).

| Role | Selected model | Execution |
|---|---|---|
| Policy | [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) | GPU through Unsloth/Transformers and TRL; BF16 base, language LoRA, vision components frozen |
| Training judge | [Qwen3.5-2B](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF) | Frozen Q4_K_M GGUF through llama.cpp; all layers on GPU alongside the policy |
| Evaluation judge | [Qwen3.5-4B](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) | Frozen Q4_K_M GGUF through llama.cpp; all layers on GPU; policy unloaded first |
| Transfer recipient | Selected unmodified Qwen3.5-0.8B base | GPU inference through Unsloth/Transformers; frozen, without a trained adapter |

Every trained arm starts with a fresh adapter on the same
[selected base](configs/policy-selection.json); no arm continues another arm's
training or retains pilot updates. The larger-policy/CPU-judge setup is deferred;
there is no automatic model fallback in this experiment. The [fixed configuration](configs/study.json),
[training implementation](src/grothendieck_rlvr/training.py) and
[budget amendment](reports/amendments/2026-11-15-training-budget.md) specify:

| Training setting | Fixed value for every arm |
|---|---|
| Optimizer budget | 64 updates |
| LoRA | Rank 16, alpha 32, dropout 0 |
| Sampling | Four completions per prompt; temperature 1.0, top-p 1.0 |
| Batching | Microbatch 1; gradient accumulation 8 |
| Length limits | 512 prompt tokens; 2,048 completion tokens |
| Optimizer and schedule | AdamW; learning rate 1e-5; 10% warmup; linear schedule; weight decay 0 |
| Loss and regularization | `dr_grpo`; `scale_rewards=False`; KL coefficient 0.04; gradient clipping 1.0 |
| Memory/runtime | BF16, gradient checkpointing, `fast_inference=False`, `use_vllm=False` |
| Recovery | Save every eight updates and on orderly termination; keep three periodic checkpoints |

Training follows
[Unsloth's Qwen3.5 route](https://unsloth.ai/docs/models/qwen3.5/fine-tune)
using [TRL's GRPO implementation](https://huggingface.co/docs/trl/grpo_trainer).
The policy remains BF16 because the guide cautions against Qwen3.5 4-bit QLoRA;
only frozen judges are quantized. Fine-tuning memory advertisements are not treated
as GRPO guarantees. Verify maximum-length backward and checkpoint recovery with
the training judge co-resident. [Runtime scenarios](reports/training-budget.md)
separate old CPU measurements from new GPU evidence; they are not completion promises.

For [held-out generation and transfer](src/grothendieck_rlvr/evaluation.py),
weights are frozen: one greedy response per problem (`do_sample=False`), at most
2,048 generated tokens, and an 8,192-token context. Policy training and inference
both disable the model's separate thinking mode. The frozen judges use their own
registered reasoning budgets; they are not trained by GRPO.

### Data, comparisons and uncertainty

The [Reasoning Gym](https://github.com/open-thought/reasoning-gym) generators and
project generators retain task provenance in the
[primary manifest lock](data/manifest.lock.json) and [OOD lock](data/ood.lock.json).

| Split | Registered size | Purpose |
|---|---:|---|
| Training pool | 1,024 | GCD, LCM, polynomial multiplication and dice probabilities |
| Development | 64 | Feasibility and development checks; separate from final evaluation |
| Primary test | 400 | 200 fresh instances, 100 harder instances, 100 unseen-family instances |
| Additional OOD test | 200 | Grid connectivity, polygon geometry, rational matrix rank and modular inverses |
| Transfer | 100 sources × four targets | Whether reusable notes improve a frozen recipient's verified accuracy |

Prime factorization and polynomial equations are held out as unseen primary
families. The additional OOD families are absent from project training; their
absence from model pretraining is not asserted. The reduced update budget consumes
only a prefix of the training pool; [recorded coverage](reports/experiments/development-runtime.md)
distinguishes pool size from actual exposure.

Compare ordinary and rising-sea prompted base models; theory-bonus and
correctness-only GRPO at seeds 42, 43 and 44; shuffled bonuses and a rubric-only
ablation at seed 42. Training initialization, prompts, update counts and generation
budgets are matched. Transfer compares related notes, unrelated notes of matched
length, no notes, and baseline-generated notes.

The [preregistered analysis](reports/preregistration.md) pairs outcomes by problem,
preserves test strata and reports 95% bootstrap intervals, individual seeds and
between-seed variability. Transfer uncertainty clusters the four targets by
source. The original targets are a 0.05 improvement in correctness-weighted theory,
a paired interval excluding zero, and accuracy noninferiority within three
percentage points. **The current unqualified-judge track remains exploratory even
if nominal targets are reached.** Higher training-judge scores alone can reflect
proxy optimization. Do not tune on held-out outcomes or extend sampling to obtain
significance. See the [research review](reports/state-of-the-art-review.md) for
prior work and limitations.

### Run matrix

The current [exploratory execution plan](reports/plan.md) generates the ordinary and
prompted baselines from the unmodified base, then trains each arm from that base,
generates frozen outputs, scores them with the separately loaded 4B evaluator and
runs frozen-recipient transfer. The step-by-step order with its GPU model transitions
and status, and the postponed sequence (the saved larger setup, then 10B+ → 100B+ → 1T+
model scales and the Qwen3-1.7B FP8 legacy fallback), are in
[docs/execution-order.md](docs/execution-order.md).

These are **eight separate Qwen3.5-0.8B LoRA training runs**, executed one at a
time. Each uses the shared settings above and starts from the unmodified base;
the ordinary and prompted baselines have no trained adapter. All completed
adapters use the same frozen Qwen3.5-4B evaluator after output generation.

| Training order | Arm | Seed | Training judge and feedback |
|---:|---|---:|---|
| 1 | Theory bonus | 42 | Qwen3.5-2B Q4_K_M, quoted rubric; `C × (1 + 0.5T)` |
| 2 | Correctness only | 42 | No LLM judge; verified correctness `C` |
| 3 | Theory bonus | 43 | Qwen3.5-2B Q4_K_M, quoted rubric |
| 4 | Correctness only | 43 | No LLM judge; verified correctness `C` |
| 5 | Theory bonus | 44 | Qwen3.5-2B Q4_K_M, quoted rubric |
| 6 | Correctness only | 44 | No LLM judge; verified correctness `C` |
| 7 | Shuffled-bonus control | 42 | Qwen3.5-2B Q4_K_M, quoted rubric; permuted theory bonuses |
| 8 | Rubric-only ablation | 42 | Qwen3.5-2B Q4_K_M, without quotations or persona |

During judged training, the policy and training judge stay on the GPU. During
4B evaluation scoring, policy generation/training is stopped. Tokenization,
verification and logging still use CPU. Neither judge
receives gradient updates. The current judges remain unqualified, so all of these
results remain exploratory; the original audit gates and failed results are preserved.

## What happens when you run it

Large artifacts live under `$GROTH_ROOT` (default `/mnt/d/AI/grothendieck-rlvr`);
publications live in the repository.

| Command (`bash scripts/run.sh …`) | Reads | Does | Writes |
|---|---|---|---|
| `doctor` | Installed packages, `nvidia-smi` | Records versions and GPU without running inference | [reports/environment.json](reports/environment.json) |
| `prepare`, `prepare-ood` | Pinned generators, [configs/study.json](configs/study.json) | Generates tasks, rejects overlaps, locks manifests | [data/](data/) |
| `download`, `hash-models` | [Model lock](configs/models.lock.json) | Fetches frozen model files and hashes them | `$GROTH_ROOT/models/`, [artifact lock](configs/artifacts.lock.json) |
| `serve --role …` | Judge runtime, GGUF file | Starts a local llama.cpp judge server | `$GROTH_ROOT/services/` |
| `generate` | Locked tasks, base model, optional adapter | One greedy answer per task, resumable by task ID | `$GROTH_ROOT/evaluations/<run>/` |
| `train` | Training tasks, judge server (theory arms) | Verifies, judges, rewards and updates LoRA; streams prompts and responses | `$GROTH_ROOT/runs/<run>/` (checkpoints, `events.jsonl`, `metrics.jsonl`) |
| `evaluate` | Saved generations, evaluator server | Verifies and judges saved answers | `$GROTH_ROOT/evaluations/<run>/` scores |
| `transfer` | Source notes, transfer targets | Frozen recipient solves targets under note conditions | `$GROTH_ROOT/transfer/` |
| `report` | All saved records | Recomputes every table, figure, README block, paper and snapshot | [reports/](reports/), [site/](site/), README blocks |
| `dashboard` | Run metrics and judge progress | Serves live training metrics | [local page](http://127.0.0.1:8765) |

Judge requests, responses and failures stream to timestamped logs in `$GROTH_ROOT/logs/`
and each run's `events.jsonl`. The remaining CLI phases (`calibrate`, `benchmark-judge`,
`memory-probe`, `score-saved-correctness` and `reproduce-scientific-audit`) are development,
qualification and audit tools; the [runbook](docs/runbook.md) documents them.

## Install and run

Use WSL Ubuntu, an NVIDIA CUDA GPU for policy execution, Git, build tools and
[uv](https://docs.astral.sh/uv/getting-started/installation/). The setup script
installs Python 3.12 dependencies from `uv.lock` into `.venv` by default. The
[environment report](reports/environment.json) records the tested machine; the
[runbook](docs/runbook.md#install-and-prepare) covers server compilation and the
optional project-specific native WSL venv.

```bash
git clone https://github.com/BurnyCoder/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr.git grothendieck-rlvr
cd grothendieck-rlvr
cp .env.example .env
# Edit .env for your project-specific artifact/cache paths before setup.
bash scripts/setup-wsl.sh
source scripts/environment.sh
bash scripts/run.sh doctor
bash scripts/run.sh prepare
bash scripts/run.sh prepare-ood
"${UV_PROJECT_ENVIRONMENT:-.venv}/bin/python" -m pytest -q
```

The default large-file location is `D:\AI\grothendieck-rlvr`, accessed in WSL as
`/mnt/d/AI/grothendieck-rlvr`. Keep credentials in ignored local configuration.
No paid inference API is required. Do not upgrade dependencies or model revisions
between arms. Build the pinned CUDA llama.cpp server using the
[installation commands](docs/runbook.md#install-and-prepare), then download and
verify the frozen model files:

```bash
bash scripts/run.sh download
bash scripts/run.sh hash-models
```

### Generate baselines, then train

These commands select the explicitly unqualified exploratory track. Standard
training commands retain the original calibration/audit gate. The qualified
study's unchanged thresholds are 80% preference ordering and 90% false-theory
suppression; no locked audit has been opened. Full qualification and the
development-only pilot commands are in the [runbook](docs/runbook.md).

```bash
bash scripts/run.sh generate --exploratory --run-id exploratory-small-gpu-v2-ordinary
bash scripts/run.sh generate --exploratory --run-id exploratory-small-gpu-v2-prompted --rising
```

For theory training, keep the quantized 2B GPU judge running in a separate terminal:

```bash
bash scripts/run.sh serve --role training_judge
```

Then run the matched training arms, each from the unmodified base:

```bash
bash scripts/run.sh train --exploratory --arm theory --seed 42
bash scripts/run.sh train --exploratory --arm correctness --seed 42
# To continue an interrupted theory run:
# bash scripts/run.sh train --exploratory --arm theory --seed 42 --resume
```

Checkpoints preserve adapters, optimizer, scheduler, RNG, data position,
configuration and judge-cache state. Resumption uses the latest complete boundary.
Generation resumes by saved task ID and rejects changed model bytes, prompts,
manifests or budgets. Full prompts and responses stream to timestamped logs.

### Evaluate and inspect results

Generate the trained policy's primary outputs **before** loading the 4B evaluator:

```bash
source scripts/environment.sh
bash scripts/run.sh generate --exploratory --run-id exploratory-small-gpu-v2-theory-seed42 \
  --adapter "$GROTH_ROOT/runs/exploratory-small-gpu-v2-theory-seed42/adapter"
bash scripts/run.sh generate --exploratory --run-id exploratory-small-gpu-v2-correctness-seed42 \
  --adapter "$GROTH_ROOT/runs/exploratory-small-gpu-v2-correctness-seed42/adapter"
```

After generation exits, stop the Qwen server with Ctrl-C and start the separate
evaluation server. Do not run policy generation/training alongside the 4B evaluator.

```bash
# Evaluation-server terminal:
bash scripts/run.sh serve --role evaluation_judge
```

In another terminal:

```bash
bash scripts/run.sh evaluate --exploratory --run-id exploratory-small-gpu-v2-ordinary
bash scripts/run.sh evaluate --exploratory --run-id exploratory-small-gpu-v2-prompted
bash scripts/run.sh evaluate --exploratory --run-id exploratory-small-gpu-v2-theory-seed42
bash scripts/run.sh evaluate --exploratory --run-id exploratory-small-gpu-v2-correctness-seed42
bash scripts/run.sh report
bash scripts/run.sh dashboard --port 8765
```

Open the [local dashboard](http://127.0.0.1:8765) for saved training correctness,
theory/novelty scores, loss, KL, lengths, judge failures, throughput and checkpoints.
The [Pages explorer](https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/)
shows published snapshots, not live process state. A recorded timestamp alone does
not mean a process is still running.

Use `--split test_ood` with a separate `-ood` run ID for the additional suite.
Generate all source notes with `--split transfer_source`, then run
`transfer --exploratory --source-runs NAME ...` with the frozen recipient. The
[full workflow](docs/runbook.md#exploratory-single-call-continuation) covers matched
seeds, controls, note conditions, recovery and publication. All reported numbers,
tables, figures and the PDF regenerate with **`bash scripts/run.sh report`** from
saved artifacts; the README's generated result and example blocks should not be edited by hand.
The [offline audit reproduction](docs/runbook.md#reproducing-the-scientific-audit-offline)
rebuilds the scored baseline answers and publications on CPU from the public inputs.

## Features and repository map

| Capability | Implementation / documentation |
|---|---|
| Reproducible task generation, provenance and overlap checks | [data.py](src/grothendieck_rlvr/data.py), [ood.py](src/grothendieck_rlvr/ood.py), [locked data](data/) |
| Bounded mathematical verification and typed assessments | [verify.py](src/grothendieck_rlvr/verify.py), [schema.py](src/grothendieck_rlvr/schema.py) |
| Frozen local judges, exact evidence extraction and caches | [judge.py](src/grothendieck_rlvr/judge.py), [evidence.py](src/grothendieck_rlvr/evidence.py), [prompts](src/grothendieck_rlvr/prompts/) |
| Correctness-gated rewards and resumable Unsloth/TRL training | [reward.py](src/grothendieck_rlvr/reward.py), [training.py](src/grothendieck_rlvr/training.py) |
| Independent scoring, OOD tests and recipient transfer | [evaluation.py](src/grothendieck_rlvr/evaluation.py), [OOD protocol](docs/novelty-and-ood.md) |
| Paired analysis, Matplotlib figures and ReportLab paper | [analysis.py](src/grothendieck_rlvr/analysis.py), [reporting.py](src/grothendieck_rlvr/reporting.py) |
| README summary image, poster, walkthrough GIF and output examples | [readme_assets.py](src/grothendieck_rlvr/readme_assets.py) |
| Offline CPU reproduction of the scientific audit | [scientific_audit.py](src/grothendieck_rlvr/scientific_audit.py), [check_scientific_reproduction.py](scripts/check_scientific_reproduction.py) |
| One CLI, local dashboard and published interactive explorer | [cli.py](src/grothendieck_rlvr/cli.py), [dashboard.py](src/grothendieck_rlvr/dashboard.py), [site](site/) |

## Technologies

| Technology | Role here |
|---|---|
| [Python](https://www.python.org/) 3.12 and [uv](https://docs.astral.sh/uv/) | Runtime and locked dependency management (`uv.lock`) |
| [PyTorch](https://pytorch.org/), [Transformers](https://huggingface.co/docs/transformers), [PEFT](https://huggingface.co/docs/peft) | Policy model and LoRA adapters |
| [Unsloth](https://unsloth.ai/docs/models/qwen3.5/fine-tune) and [TRL](https://huggingface.co/docs/trl/grpo_trainer) | Qwen3.5 loading and Dr. GRPO training |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) (pinned release [b12359](https://github.com/ggml-org/llama.cpp/releases/tag/b12359)) | Local servers for the frozen GGUF judges |
| [Reasoning Gym](https://github.com/open-thought/reasoning-gym) | Pinned task generators |
| [Math-Verify](https://github.com/huggingface/Math-Verify) and [SymPy](https://www.sympy.org/) | Final-answer verification |
| [Pydantic](https://docs.pydantic.dev/) | Typed task, verification and assessment records |
| [Matplotlib](https://matplotlib.org/), [Pillow](https://python-pillow.org/) (installed with Matplotlib), [ReportLab](https://www.reportlab.com/) | Figures, animated GIF and PDF paper |
| [Hugging Face Hub](https://huggingface.co/docs/huggingface_hub) | Model downloads and the published dataset and collection |
| [GitHub Pages](https://pages.github.com/) | Interactive explorer |
| [pytest](https://docs.pytest.org/) | Test suite |

## Next steps

- [x] Publish literature review, preregistration, implementation, locks and tests.
- [x] Preserve failed calibration and the explicit exploratory amendment.
- [x] Preserve the larger setup's repaired save/resume pilot and partial baseline.
- [x] Complete the smaller setup's GPU residency, backward and save/resume checks.
- [x] Complete ordinary and prompted primary baseline generation.
- [ ] Independently score both baselines and complete their OOD/transfer phases.
- [ ] Train/evaluate the matched theory-bonus and correctness-only arms.
- [ ] Complete later seeds, shuffled-bonus control and rubric-only ablation.
- [ ] Complete the additional OOD suite and frozen-recipient transfer comparisons.
- [ ] Publish trained adapters, every milestone and final positive/negative findings.

The [living plan](reports/plan.md) records outstanding work and amendments.
Budget overruns are reported as unfinished experiments; sample sizes and matched
budgets are not reduced to manufacture a positive result. Larger or better judges
are future amended experiments requiring fresh held-out confirmation.

**Conditional difficulty fallback:** if development checks establish that the
small policy cannot solve the current tasks under a prespecified diagnostic,
try simpler mathematics in a separate experiment and retain the current problems
for the postponed larger models. The pilot already contains correct answers,
so this change is not currently triggered. The [fallback protocol](reports/amendments/2026-11-16-task-difficulty-fallback.md)
keeps difficulty selection separate from held-out evaluation and preserves the
current manifests and results.

**Postponed until after the current experiment sequence:**

- [ ] Try **10B+, 100B+ and 1T+ parameter models** for policy and/or judge roles,
  subject to available Qwen/Gemma checkpoints and suitable hardware.
- [ ] Test more advanced **agentic RL**, with multi-step mathematical investigation,
  tool use, feedback, revision and reusable mathematical memory.
- [ ] Integrate **Lean** for checked definitions, lemmas, proofs and dependencies.
- [ ] Investigate **scoring abstract structures in Lean by how fundamental they are**:
  how much they use fundamental axioms to construct novel, deeper, more fundamental
  structures versus how much they combine more high-level theorems.
- [ ] Develop **explicit, reproducible quantitative rewards in place of LLM judging**
  wherever feasible: token/compute costs, checked consequences, reuse and measured
  transfer. Exact calculation does not by itself make a metric an exact measure
  of mathematical novelty or understanding.

These are future research directions, not active downloads, implementations or
changes to the current reward. The [deferred research roadmap](docs/future-research.md)
records candidate measures, controls and prerequisites; the small GPU experiment
continues first.

## Research documentation and licenses

Start with the [literature review](reports/literature-review.md),
[state-of-the-art review](reports/state-of-the-art-review.md),
[preregistration](reports/preregistration.md), [dated amendments](reports/amendments/),
[individual experiment reports](reports/experiments/) and [paper](reports/paper.pdf).
Detailed unsuccessful judge protocols are documented in
[decomposed judging](docs/decomposed-judges.md), rather than repeated in this overview.
The step-by-step execution order and postponed model sequence are in
[docs/execution-order.md](docs/execution-order.md).

Project code is [Apache-2.0](LICENSE). Upstream libraries, model artifacts and
historical quotations retain their own terms and attribution; see [NOTICE](NOTICE).
The paper author is **Libor “Burny” Burian**. Models, manifests and provenance are
organized in the project's single [Hugging Face collection](https://huggingface.co/collections/BurnyCoder/grothendieck-rlvr-6afa2f0ab898f347b91b71e8).
