"""README-only publication assets rendered from the same snapshot as every other report.

Local: builds the X/Twitter summary image, the conference poster, the animated pipeline
walkthrough and the Markdown block of saved baseline outputs beside their locked answers.
Global: `reporting.report()` calls `write_readme_assets` and `readme_examples`, so
`bash scripts/run.sh report` regenerates them with every other table and figure; none of
their numbers are typed by hand. Matplotlib API reference: https://matplotlib.org/stable/api/index.html
"""
import re
import textwrap
from pathlib import Path

from .experiments import EXPLORATORY_ID, EXPLORATORY_PREFIX
from .io import PROJECT, read_json
from .reporting import display_excerpt, markdown_table, readme_example
from .reward import composite
from .schema import Assessment, Task
from .verify import verify_answer

REPOSITORY = "github.com/BurnyCoder/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr"
DATASET = "https://huggingface.co/datasets/BurnyCoder/grothendieck-rlvr"
EXPLORER = "https://burnycoder.github.io/grothendieck-reinforcement-learning-with-llm-as-a-judge-reward-in-grpo-rlvr/"
EXAMPLE_SOURCE = "reports/development/exploratory-single-pilot-step1.jsonl"
WALKTHROUGH_CAVEAT = ("Development pilot of the postponed larger-policy setup · pilot updates discarded · "
                      "not a trained-versus-baseline comparison")
ARM_LABELS = {"ordinary": "Ordinary prompt", "prompted": "Rising-sea prompt"}
# One color per evidence category, reused by the summary image and the poster.
COLORS = {"positive": "#2e7d32", "no reliable difference": "#5f6b73", "negative": "#c62828",
          "runtime issue": "#b5541c", "pending": "#8a6d00"}
INK, MUTED, ACCENT = "#1b2b34", "#4a5a63", "#286667"


def replace_block(content: str, name: str, body: str, heading: str | None = None) -> str:
    """Rewrite only the text between `<!-- NAME:START -->` and `<!-- NAME:END -->`.

    Local: everything outside the markers is returned byte-for-byte. Global: README
    prose is hand-written while its numbers are regenerated; a README without the
    markers gains one labeled section so a regeneration never silently drops a result.
    """
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    block = start + "\n\n" + body + "\n\n" + end
    if start in content and end in content:
        return content.split(start)[0] + block + content.split(end, 1)[1]
    return content + f"\n## {heading or name.title()}\n\n" + block + "\n"


def reference_tasks() -> dict[str, dict]:
    """Locked task records by ID; the manifests hold the reference (ground-truth) answers."""
    return {task["id"]: task for split in ("dev", "test_fresh", "test_hard", "test_unseen", "test_ood")
            for task in read_json(PROJECT / f"data/{split}.json")}


def dataset_revision() -> str:
    """The public raw-input revision the clean reproduction replayed; the live branch if no receipt exists."""
    receipt = PROJECT / "results/scientific-audit/reproduction.json"
    return read_json(receipt)["raw_dataset_revision"] if receipt.is_file() else "main"


def cell(text) -> str:
    """Keep a value inside one Markdown table cell (GFM escapes pipes as `\\|`).

    Source: GFM tables extension, https://github.github.com/gfm/#tables-extension-
    """
    return str(text).replace("|", "\\|").replace("`", "'").replace("\n", " ")


def verdict_cell(verification: dict) -> str:
    """Show the extracted final answer and the verifier's status, never a judged quality."""
    answer, status = verification.get("answer"), verification["status"]
    shown = f"`{cell(answer)}` " if answer else ""
    return shown + ("✓" if status == "correct" else "✗ " + status.replace("_", " "))


def fenced(text: str, language: str = "text") -> str:
    """A code fence longer than any backtick run inside the text cannot be closed early.

    Source: GFM fenced code blocks ("the closing code fence must be at least as long as the
    opening fence"), https://github.github.com/gfm/#fenced-code-blocks
    """
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{text}\n{fence}"


def prompt_text(prompt) -> str:
    """Chat prompts are message lists; label each role so system instructions stay visible."""
    if isinstance(prompt, list):
        return "\n\n".join(f"[{message['role']}] {message['content']}" for message in prompt)
    return str(prompt)


def readme_examples(snapshot, references: dict[str, dict], revision: str = "main") -> str:
    """Saved baseline outputs beside the locked answers, in fixed task-ID order.

    Local: rows are the task IDs saved for both prompts, sorted; the first problem's
    complete prompts and responses follow in a collapsed `<details>` block (GitHub docs:
    https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections).
    Global: the snapshot keeps the first locked IDs of each archive
    (`audit_publication.baseline_examples`), the same display rule as the explorer, so no
    row is selected by its outcome; every other record is linked at the dataset `revision`.
    """
    arms = {arm: {r["task_id"]: r for r in snapshot.get("examples", {}).get(EXPLORATORY_PREFIX + arm, [])}
            for arm in ARM_LABELS}
    ids = sorted(set(arms["ordinary"]) & set(arms["prompted"]))
    if not ids:
        return "No saved baseline outputs are available in this checkout."
    rows = [["Task", "Family", "Stratum", "Reference answer", "Ordinary answer", "Rising-sea answer"]]
    for task_id in ids:
        task = references[task_id]
        rows.append([task_id, task["family"], task["split"], f"`{cell(task['answer'])}`",
                     verdict_cell(arms["ordinary"][task_id]["verification"]),
                     verdict_cell(arms["prompted"][task_id]["verification"])])
    correct = {arm: sum(arms[arm][t]["verification"]["status"] == "correct" for t in ids) for arm in ARM_LABELS}
    first, task = ids[0], references[ids[0]]
    details = [f"<details>\n<summary>Complete prompts and responses for the first displayed problem, "
               f"<code>{first}</code></summary>", "**Locked problem**", fenced(task["problem"]),
               f"**Reference answer:** `{cell(task['answer'])}`"]
    for arm, label in ARM_LABELS.items():
        record = arms[arm][first]
        details += [f"**{label}**: verifier status `{record['verification']['status']}`",
                    "Prompt:", fenced(prompt_text(record["prompt"])), "Response:", fenced(record["response"])]
    return "\n\n".join([
        f"These are the first {len(ids)} task IDs of the locked primary-test archive in sorted order, "
        "the display rule the explorer also uses; no row is chosen by its outcome. Reference answers come "
        "from the locked manifests in `data/`. ✓ means the frozen verifier accepted the final answer; "
        "✗ gives its status. The verifier checks only the `<final>` answer, not the explanation.",
        markdown_table(rows),
        f"Ordinary prompt: {correct['ordinary']}/{len(ids)} verifier-correct; "
        f"rising-sea prompt: {correct['prompted']}/{len(ids)}. These displayed rows illustrate the "
        "outputs; the paired estimate above uses every scored problem. Every saved prompt and response is "
        f"in [`generations/` of the Hugging Face dataset]({DATASET}/tree/{revision}/generations) "
        f"(revision `{revision[:12]}`) and in the [explorer's output view]({EXPLORER}#examples).",
        "\n\n".join(details) + "\n\n</details>"])


def key_findings(snapshot) -> list[tuple[str, str]]:
    """The evidence categories shown on the summary image and the poster, from recorded fields."""
    findings = []
    resumed = [r for r in snapshot["feasibility"] if r.get("kind") == "exploratory_single_grpo_boundary"
               and r.get("experiment") == EXPLORATORY_ID and r.get("resumed_from")]
    if resumed:
        r = resumed[-1]
        findings.append(("positive", f"The compact GPU pilot saved a checkpoint, resumed from it and changed "
                                     f"{r['changed_tensors']}/{r['adapter_tensors']} adapter tensors. This shows "
                                     "recovery, not learning; pilot updates are discarded."))
    data = snapshot.get("cpu_baseline", {})
    if data.get("status") == "complete":
        a, b, p = data["arms"]["ordinary"], data["arms"]["prompted"], data["paired"]["correct"]
        lo, hi = p["ci95"]
        kind = "no reliable difference" if lo <= 0 <= hi else ("positive" if lo > 0 else "negative")
        findings.append((kind, f"Rising-sea vs ordinary prompt on {p['problems']} paired test problems: "
                               f"{b['accuracy']:.1%} vs {a['accuracy']:.1%} verified accuracy; difference "
                               f"{100*p['difference']:+.2f} points, 95% interval {100*lo:+.2f} to {100*hi:+.2f}."))
    calibrations = snapshot["calibration"]
    if calibrations:
        passed = sum(r["passed"] for r in calibrations)
        findings.append(("negative", f"Judge calibration: {passed}/{len(calibrations)} recorded development "
                                     "calibration results passed, so both judges remain unqualified."))
    for r in (r for r in snapshot["feasibility"] if r.get("kind") == "cuda_allocator_growth_interruption"):
        s = r["summary"]
        findings.append(("runtime issue", f"The first comparative training attempt stopped at update {s['step']}/"
                                          f"{snapshot['study']['max_steps']}: reserved CUDA memory reached "
                                          f"{s['peak_gpu_reserved_bytes']/2**30:.2f} GiB while allocated tensors "
                                          f"peaked at {s['peak_gpu_allocated_bytes']/2**30:.2f} GiB."))
    exploratory = snapshot["exploratory_single"]
    findings.append(("pending", f"Trained theory-bonus vs correctness-only comparison (H1): "
                                f"{exploratory['primary']['status']}. Frozen-recipient note transfer (H2): "
                                f"{exploratory['transfer']['status']}."))
    return findings


def model_name(role: dict) -> str:
    """`unsloth/Qwen3.5-2B-GGUF` + `...Q4_K_M.gguf` -> `Qwen3.5-2B Q4_K_M`, read from the model lock."""
    name = role["repo"].split("/")[-1].removesuffix("-GGUF")
    return name + (" " + role["file"].rsplit("-", 1)[-1].removesuffix(".gguf") if "file" in role else "")


def setup_facts(snapshot) -> list[str]:
    """Models, data and training budget from the locks and study configuration."""
    models, study = snapshot["models"], snapshot["study"]
    primary = study["test_fresh_size"] + study["test_hard_size"] + study["test_unseen_size"]
    return [f"Policy: {model_name(models['policy'])}, BF16 language LoRA (rank {study['lora_rank']}).",
            f"Frozen training judge: {model_name(models['training_judge'])}; frozen evaluator: "
            f"{model_name(models['evaluation_judge'])}; both local llama.cpp.",
            f"Data: {study['train_size']:,} training tasks; {primary} primary test problems "
            f"(fresh, harder, unseen families); {read_json(PROJECT / 'data/ood.lock.json')['count']} additional OOD; "
            f"{study['transfer_sources']} transfer sources × {study['transfer_targets_per_source']} targets.",
            f"Training: {study['max_steps']} Dr. GRPO updates, {study['num_generations']} completions per prompt, "
            f"learning rate {study['learning_rate']:g}, KL coefficient {study['beta']:g}, "
            f"seeds {', '.join(map(str, study['training_seeds']))}."]


def pyplot():
    """Headless rendering: the Agg backend writes files without a display.

    Source: Matplotlib backends guide, https://matplotlib.org/stable/users/explain/figure/backends.html
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def text_block(fig, x, y, width, lines, size, color=INK, weight="normal", gap=.5, family=None):
    """Write wrapped paragraphs in figure coordinates and return the next free y.

    Local: the wrap width converts the column width to characters at roughly 0.52 em (0.66 em monospace)
    per character; the line height is 1.35 × font size. Global: the summary image and
    the poster share this layout rule instead of hand-positioning every sentence.
    Sources: `textwrap.fill` (https://docs.python.org/3/library/textwrap.html), `Figure.text`
    (https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.text.html); `parse_math=False`
    keeps `$` literal (https://matplotlib.org/stable/api/text_api.html#matplotlib.text.Text.set_parse_math).
    """
    width_in, height_in = fig.get_size_inches()
    chars = max(20, int(width * width_in * 72 / (size * (.66 if family == "monospace" else .52))))
    line = size * 1.35 / 72 / height_in
    for paragraph in lines:
        wrapped = "\n".join(textwrap.fill(part, chars) if part else "" for part in paragraph.split("\n"))
        fig.text(x, y, wrapped, fontsize=size, color=color, weight=weight, va="top", ha="left",
                 family=family, parse_math=False, linespacing=1.35)
        y -= line * (wrapped.count("\n") + 1 + gap)
    return y


def section(fig, x, y, width, title, lines, size, title_size):
    """A colored section title followed by wrapped body text."""
    y = text_block(fig, x, y, width, [title], title_size, color=ACCENT, weight="bold", gap=.3)
    return text_block(fig, x, y, width, lines, size)


def findings_block(fig, x, y, width, snapshot, size):
    """One colored category label per recorded finding, so positive and negative results stand apart."""
    for kind, text in key_findings(snapshot):
        y = text_block(fig, x, y, width, [kind.upper()], size * .8, color=COLORS[kind], weight="bold", gap=.1)
        y = text_block(fig, x, y, width, [text], size, gap=.7)
    return y


def image(fig, x, y, width, path: Path, caption: str, size):
    """Embed a published figure at its own aspect ratio; a missing file becomes a labeled gap.

    Sources: `pyplot.imread` (https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.imread.html),
    `Figure.add_axes` (https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.add_axes.html),
    `Axes.imshow` (https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.imshow.html).
    """
    plt = pyplot()
    width_in, height_in = fig.get_size_inches()
    if not path.is_file():
        return text_block(fig, x, y, width, [f"[{path.name} unavailable]"], size, color=MUTED)
    picture = plt.imread(path)
    height = width * picture.shape[0] / picture.shape[1] * width_in / height_in
    axis = fig.add_axes((x, y - height, width, height))
    axis.imshow(picture)
    axis.set_axis_off()
    return text_block(fig, x, y - height - .005, width, [caption], size * .8, color=MUTED)


def summary_figure(snapshot, destination: Path) -> None:
    """One 16:9 image for an X/Twitter post: question, method and recorded findings.

    Method boxes are figure-coordinate `Rectangle` patches added with `Figure.add_artist`
    (https://matplotlib.org/stable/api/_as_gen/matplotlib.patches.Rectangle.html,
    https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.add_artist.html).
    """
    plt = pyplot()
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(.03, .955, "Rewarding justified theory building in small-model math RL", fontsize=26,
             weight="bold", color=INK, va="top")
    fig.text(.03, .885, "Does a correctness-gated LLM-judge bonus for supported structure and valid novelty "
             "beat correctness-only GRPO?", fontsize=15, color=MUTED, va="top")
    models, study = snapshot["models"], snapshot["study"]
    idea = ["Grothendieck's \"rising sea\": build definitions and general structure until the problem "
            "becomes a natural consequence (as discussed by McLarty).",
            f"A {model_name(models['policy'])} policy solves verifiable math problems. A frozen "
            f"{model_name(models['training_judge'])} judge scores the explanation only when an external "
            "verifier accepts the final answer.",
            "Novelty is judged relative to fixed conventional reference approaches, not historical discovery."]
    section(fig, .03, .8, .24, "THE IDEA", idea, 13, 15)
    steps = ["Locked Reasoning Gym tasks", f"Policy samples {study['num_generations']} completions",
             "Verifier: correctness C ∈ {0, 1}", "Frozen judge, only if C = 1:\nsupported theory T ∈ [0, 1]",
             "Reward R = C × (1 + 0.5 T)", "Dr. GRPO update of LoRA adapters",
             f"Evaluate with frozen {model_name(models['evaluation_judge'])},\nOOD tests and note transfer"]
    text_block(fig, .30, .8, .24, ["THE METHOD"], 15, color=ACCENT, weight="bold", gap=.3)
    for i, step in enumerate(steps):
        y = .745 - i * .092
        fig.add_artist(plt.Rectangle((.30, y - .066), .24, .066, transform=fig.transFigure,
                                     facecolor="#edf5f5", edgecolor=ACCENT, linewidth=1.2))
        fig.text(.42, y - .033, step, fontsize=11, color=INK, ha="center", va="center", linespacing=1.3)
        if i < len(steps) - 1:
            fig.text(.42, y - .079, "↓", fontsize=11, color=ACCENT, ha="center", va="center")
    text_block(fig, .58, .8, .39, ["EVIDENCE SO FAR"], 15, color=ACCENT, weight="bold", gap=.3)
    findings_block(fig, .58, .755, .39, snapshot, 11.5)
    fig.text(.03, .025, "Exploratory track: unqualified same-family judges. Every number is regenerated from saved "
             "records by scripts/run.sh report.\n" + REPOSITORY, fontsize=11, color=MUTED, linespacing=1.4)
    fig.savefig(destination / "summary-x.png", dpi=100)
    plt.close(fig)


def poster_figure(snapshot, destination: Path) -> None:
    """A landscape conference poster; embeds the published figures instead of redrawing them."""
    plt = pyplot()
    fig = plt.figure(figsize=(30, 20), facecolor="white")
    fig.add_artist(plt.Rectangle((0, .9), 1, .1, transform=fig.transFigure, facecolor=ACCENT))
    fig.text(.02, .975, "Correctness-Gated Rewards for Justified Theory Building in Mathematical RL",
             fontsize=46, weight="bold", color="white", va="top")
    fig.text(.02, .925, "Libor “Burny” Burian · Hypercurious Lab · Grothendieck RLVR · " + REPOSITORY,
             fontsize=22, color="white", va="top")
    body, title, width = 18.5, 25, .225
    columns = [.02, .265, .51, .755]
    exploratory = snapshot["exploratory_single"]
    y = section(fig, columns[0], .87, width, "1 · Motivation", [
        "Grothendieck's rising-sea approach builds definitions and general principles until a problem "
        "becomes a natural consequence. Can reinforcement learning reward that kind of explanation without "
        "rewarding wrong answers or empty jargon?"], body, title)
    y = section(fig, columns[0], y - .01, width, "2 · Hypotheses", [
        "H1: a correctness-gated theory bonus raises correctness-weighted theory from a frozen evaluator "
        "over correctness-only GRPO, with noninferior accuracy.",
        "H2: notes from the theory-trained policy help a frozen recipient solve new related problems.",
        f"Status: H1 {exploratory['primary']['status']}; H2 {exploratory['transfer']['status']}."], body, title)
    y = section(fig, columns[0], y - .01, width, "3 · Novelty", [
        "A reusable, locally run experimental environment and preregistered protocol that combines "
        "verifiable mathematics, rubric rewards, Dr. GRPO and novelty judged relative to fixed conventional "
        "references. No new optimizer or latent mechanism is claimed."], body, title)
    section(fig, columns[0], y - .01, width, "4 · Setup", setup_facts(snapshot), body, title)
    y = text_block(fig, columns[1], .87, width, ["5 · Method"], title, color=ACCENT, weight="bold", gap=.3)
    y = image(fig, columns[1], y, width, destination / "architecture.png",
              "Training loop (top, bottom-left) and frozen evaluation (bottom-right).", body)
    weights = [f"{name.replace('_', ' ').capitalize()}: {weight:.0%}" for name, weight in Assessment.weights.items()]
    y = text_block(fig, columns[1], y - .01, width, [
        "Reward R = C × (1 + 0.5 T): correctness C is binary; supported theory T in [0, 1] adds at most half. "
        "Unsupported or contradicted theory earns no bonus.", "Rubric weights (each criterion scored 0–4):"],
        body)
    y = text_block(fig, columns[1], y, width, weights, body, color=MUTED, gap=.15)
    y = text_block(fig, columns[1], y - .01, width, [
        "The judge must cite passage IDs from the response; code copies the passages and applies the "
        "validity and novelty gates. A correct final answer does not certify the explanation."], body)
    image(fig, columns[1], y - .005, width, destination / "judge-example.png",
          "Example output: first accepted pilot assessment in recorded order (development record).", body)
    y = text_block(fig, columns[2], .87, width, ["6 · Results so far"], title, color=ACCENT, weight="bold", gap=.3)
    y = image(fig, columns[2], y, width, destination / "evaluation.png",
              "Paired final-answer outcomes of the two prompts on the same primary problems.", body)
    findings_block(fig, columns[2], y - .01, width, snapshot, body)
    y = text_block(fig, columns[3], .87, width, ["7 · Negative and runtime results"], title,
                   color=ACCENT, weight="bold", gap=.3)
    y = image(fig, columns[3], y, width, destination / "exploratory-small-gpu-v2-memory-growth.png",
              "Interrupted comparative run: reserved CUDA memory grew while allocated tensors stayed flat.", body)
    y = image(fig, columns[3], y - .005, width, destination / "training.png",
              "Recorded training curves of pilots and the interrupted run; not a learning comparison.", body)
    y = section(fig, columns[3], y - .01, width, "8 · Limitations", [
        "Both judges are unqualified and from the same model family; scores are opinions, not proofs.",
        "Synthetic elementary tasks, one checkpoint and one decoding setup per baseline.",
        "Higher training-judge scores alone could reflect proxy optimization (reward hacking)."], body, title)
    section(fig, columns[3], y - .01, width, "9 · Next steps", [
        "Complete the registered allocator diagnostic; train theory-bonus and correctness-only arms "
        f"at seeds {', '.join(map(str, snapshot['study']['training_seeds']))}, a shuffled-bonus control and a "
        "rubric-only ablation; score them with the frozen evaluator; run frozen-recipient transfer."], body, title)
    fig.text(.02, .015, "Exploratory results. Every number on this poster is regenerated from saved records by "
             "scripts/run.sh report.", fontsize=15, color=MUTED)
    fig.savefig(destination / "poster.png", dpi=100)
    plt.close(fig)


def walkthrough_frames(snapshot) -> list[tuple[str, str]]:
    """Steps of one recorded example, recomputed with the verifier, schema gates and reward.

    Local: the example is `reporting.readme_example` (first accepted assessment in recorded
    order). Global: C comes from `verify.verify_answer`, T from `Assessment.quality` and R from
    `reward.composite`, the same functions that reward training rollouts.
    """
    example = readme_example(snapshot)
    if example is None:
        return [("No archived development example", "The walkthrough needs a saved accepted assessment.")]
    task = Task.model_validate(reference_tasks()[example["task_id"]])
    verdict = verify_answer(task, example["candidate_response"])
    assessment = Assessment.model_validate(example["assessment"])
    credit, quality = assessment.novelty_credit, assessment.quality
    reward = composite(verdict.correct, assessment)
    scores = [f"{name.replace('_', ' ').capitalize():<26} {criterion.score}/4   weight {Assessment.weights[name]:.0%}"
              for name, criterion in assessment.criteria.items()]
    return [
        ("1 · A locked task", f"{example['problem']}\n\nTask {example['task_id']} (development split)."),
        ("2 · The policy writes an explanation", display_excerpt(example["candidate_response"])),
        ("3 · The verifier checks only the final answer",
         f"Extracted final answer:  {verdict.answer}\nLocked reference answer: {task.answer}\n\n"
         f"Status: {verdict.status}  ->  C = {int(verdict.correct)} "
         f"({'accepted' if verdict.correct else 'rejected'})\n\nOnly verified-correct responses go to the judge."),
        ("4 · A frozen judge scores six rubric criteria",
         "\n".join(scores) + f"\n\nDeclared validity: {assessment.theory_validity}"),
        ("5 · Code applies the validity and novelty gates",
         f"Novelty gate reasons: {', '.join(credit['gate_reasons']) or 'none'}\n"
         f"Credited novelty: {credit['effective_score']}/4 (judge's raw score {credit['raw_score']}/4)\n\n"
         f"T = {quality:.4f}  (weighted sum of score/4 over the six criteria, after the gates)"),
        ("6 · The correctness-gated reward",
         f"R = C × (1 + 0.5 × T) = {int(verdict.correct)} × (1 + 0.5 × {quality:.4f})\n\nR = {reward:.4f}\n\n"
         f"Incorrect or malformed answers receive R = 0. GRPO compares the rewards of the "
         f"{snapshot['study']['num_generations']} completions sampled for the same prompt.")]


def walkthrough_gif(snapshot, destination: Path) -> None:
    """An animated GIF with one frame per step.

    Sources: `PillowWriter` (https://matplotlib.org/stable/api/_as_gen/matplotlib.animation.PillowWriter.html);
    `saving` and `grab_frame` follow the movie-writer protocol
    (https://matplotlib.org/stable/api/_as_gen/matplotlib.animation.AbstractMovieWriter.html).
    """
    plt = pyplot()
    from matplotlib.animation import PillowWriter
    frames = walkthrough_frames(snapshot)
    fig = plt.figure(figsize=(10, 5.6), facecolor="white")
    writer = PillowWriter(fps=.4)  # 2.5 seconds per frame: long enough to read each step.
    with writer.saving(fig, str(destination / "walkthrough.gif"), dpi=100):
        for index, (title, body) in enumerate(frames):
            fig.clear()
            fig.add_artist(plt.Rectangle((0, .86), 1, .14, transform=fig.transFigure, facecolor=ACCENT))
            fig.text(.03, .93, title, fontsize=18, weight="bold", color="white", va="center")
            fig.text(.97, .93, f"{index + 1}/{len(frames)}", fontsize=13, color="white", va="center", ha="right")
            text_block(fig, .03, .81, .94, body.split("\n\n"), {1: 11.5, 3: 14}.get(index, 15.5),
                       family="monospace" if index in (1, 3) else None, gap=.5)
            fig.text(.03, .03, WALKTHROUGH_CAVEAT + "\nSource: " + EXAMPLE_SOURCE, fontsize=8, color=MUTED)
            writer.grab_frame()
    plt.close(fig)


def write_readme_assets(snapshot, destination: Path) -> None:
    """Render every README-only image; called by `reporting.report()` after the source figures."""
    destination.mkdir(parents=True, exist_ok=True)
    summary_figure(snapshot, destination)
    poster_figure(snapshot, destination)
    walkthrough_gif(snapshot, destination)
