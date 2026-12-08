"""README assets must be regenerated from saved records, never typed or selected by outcome.

Local context: each test checks one generated surface (Markdown block, finding text,
walkthrough frame or image file) against the snapshot fields it is built from.
Global context: `bash scripts/run.sh report` writes these surfaces into README.md and
site/figures/; the clean-reproduction check then byte-compares them across checkouts.
"""
from PIL import Image

from grothendieck_rlvr import readme_assets, reporting
from grothendieck_rlvr.audit_publication import stratum_rows
from grothendieck_rlvr.experiments import EXPLORATORY_PREFIX
from grothendieck_rlvr.io import PROJECT, read_json
from grothendieck_rlvr.reward import composite
from grothendieck_rlvr.schema import Assessment


def published_snapshot():
    """The committed snapshot is the same input the publication command renders."""
    return read_json(PROJECT / "site/snapshot.json")


def test_replace_block_is_idempotent_and_preserves_surrounding_text():
    """Hand-written README prose outside the markers must survive every regeneration."""
    content = "intro\n<!-- DEMO:START -->\n\nold\n\n<!-- DEMO:END -->\noutro\n"
    once = readme_assets.replace_block(content, "DEMO", "new")
    assert once == "intro\n<!-- DEMO:START -->\n\nnew\n\n<!-- DEMO:END -->\noutro\n"
    assert readme_assets.replace_block(once, "DEMO", "new") == once
    # A README without markers gains one labeled section instead of losing the body.
    appended = readme_assets.replace_block("intro\n", "DEMO", "body", heading="Demo")
    assert appended.startswith("intro\n") and "## Demo" in appended and "body" in appended


def test_readme_examples_use_locked_order_and_reference_answers():
    """Rows follow sorted task IDs, show the locked answer and mark only verifier outcomes."""
    def record(task_id, status, answer):
        return {"task_id": task_id, "response": f"{task_id} response <final>{answer}</final>",
                "prompt": [{"role": "user", "content": f"Solve {task_id}"}],
                "verification": {"status": status, "answer": answer}}
    snapshot = {"examples": {
        EXPLORATORY_PREFIX + "ordinary": [record("b", "incorrect", "7"), record("a", "correct", "2")],
        EXPLORATORY_PREFIX + "prompted": [record("a", "invalid_format", None), record("b", "correct", "6")]}}
    references = {"a": {"answer": "2", "family": "gcd", "split": "test_fresh", "problem": "Solve a"},
                  "b": {"answer": "6", "family": "lcm", "split": "test_fresh", "problem": "Solve b"}}
    text = readme_assets.readme_examples(snapshot, references, revision="abc123")
    assert text.index("| a |") < text.index("| b |")
    # Rows not displayed stay reachable: the full records are linked at the pinned dataset revision.
    assert f"]({readme_assets.DATASET}/tree/abc123/generations)" in text
    assert f"]({readme_assets.EXPLORER}#examples)" in text
    assert "| a | gcd | test_fresh | `2` | `2` ✓ | ✗ invalid format |" in text
    assert "| b | lcm | test_fresh | `6` | `7` ✗ incorrect | `6` ✓ |" in text
    assert "Ordinary prompt: 1/2 verifier-correct; rising-sea prompt: 1/2." in text
    # The first displayed problem keeps complete, untruncated responses for inspection.
    assert "a response <final>2</final>" in text and "<details>" in text
    assert readme_assets.readme_examples({"examples": {}}, references).startswith("No saved")


def test_stratum_rows_cover_every_paired_problem():
    """Per-stratum counts must sum to the arm totals published in the paired estimate."""
    snapshot = published_snapshot()
    rows = stratum_rows(snapshot)
    arms = snapshot["cpu_baseline"]["arms"]
    for column, arm in ((1, "ordinary"), (2, "prompted")):
        pairs = [tuple(map(int, row[column].split("/"))) for row in rows[1:]]
        assert sum(c for c, _ in pairs) == arms[arm]["correct"]
        assert sum(n for _, n in pairs) == arms[arm]["n"]


def test_readme_results_keep_the_audited_narrative_and_add_strata():
    """The reproduction check requires the exact paired description inside README.md."""
    snapshot = published_snapshot()
    text = reporting.readme_results(snapshot)
    assert snapshot["baseline_description"] in text
    assert reporting.markdown_table(stratum_rows(snapshot)) in text


def test_key_findings_quote_recorded_values():
    """Every number in the shared summary/poster findings comes from a snapshot field."""
    snapshot = published_snapshot()
    findings = dict(readme_assets.key_findings(snapshot))
    arms = snapshot["cpu_baseline"]["arms"]
    paired = snapshot["cpu_baseline"]["paired"]["correct"]
    baseline = findings["no reliable difference"]
    assert f"{arms['prompted']['accuracy']:.1%}" in baseline and f"{arms['ordinary']['accuracy']:.1%}" in baseline
    assert f"{100*paired['ci95'][0]:+.2f}" in baseline and f"{100*paired['ci95'][1]:+.2f}" in baseline
    resumed = next(r for r in snapshot["feasibility"] if r.get("kind") == "exploratory_single_grpo_boundary"
                   and r["experiment"] == "exploratory-small-gpu-v2" and r.get("resumed_from"))
    assert f"{resumed['changed_tensors']}/{resumed['adapter_tensors']}" in findings["positive"]
    calibrations = snapshot["calibration"]
    passed = sum(r["passed"] for r in calibrations)
    assert f"{passed}/{len(calibrations)}" in findings["negative"]
    assert snapshot["exploratory_single"]["primary"]["status"] in findings["pending"]


def test_walkthrough_reward_is_computed_by_the_training_reward():
    """The animation recomputes T and R with the same code that rewards training rollouts."""
    snapshot = published_snapshot()
    example = reporting.readme_example(snapshot)
    frames = readme_assets.walkthrough_frames(snapshot)
    assessment = Assessment.model_validate(example["assessment"])
    assert abs(assessment.quality - example["theory"]) < 1e-12
    reward = composite(True, assessment)
    assert f"T = {assessment.quality:.4f}" in frames[-2][1]
    assert f"R = {reward:.4f}" in frames[-1][1]
    assert "accepted" in frames[2][1]
    assert all("not a trained-versus-baseline comparison" in readme_assets.WALKTHROUGH_CAVEAT for _ in frames)


def test_summary_image_draws_the_recorded_findings(tmp_path, monkeypatch):
    """Every finding string and model name drawn on the summary image comes from the snapshot.

    `Figure.text` is wrapped to record what is drawn; wrapping inserts line breaks, so the
    comparison ignores whitespace.
    """
    from matplotlib.figure import Figure
    drawn, original = [], Figure.text
    def record(self, x, y, s, *args, **kwargs):
        drawn.append(s)
        return original(self, x, y, s, *args, **kwargs)
    monkeypatch.setattr(Figure, "text", record)
    snapshot = published_snapshot()
    readme_assets.summary_figure(snapshot, tmp_path)
    text = "".join("".join(drawn).split())
    for kind, finding in readme_assets.key_findings(snapshot):
        assert kind.upper().replace(" ", "") in text and "".join(finding.split()) in text
    for role in ("policy", "training_judge", "evaluation_judge"):
        assert readme_assets.model_name(snapshot["models"][role]).replace(" ", "") in text


def test_assets_are_written_as_images(tmp_path):
    """Figures exist, are non-empty and the GIF contains one frame per walkthrough step."""
    snapshot = published_snapshot()
    for name in ("architecture.png", "evaluation.png", "exploratory-small-gpu-v2-memory-growth.png",
                 "judge-example.png", "training.png"):
        (tmp_path / name).write_bytes((PROJECT / "site/figures" / name).read_bytes())
    readme_assets.summary_figure(snapshot, tmp_path)
    readme_assets.poster_figure(snapshot, tmp_path)
    readme_assets.walkthrough_gif(snapshot, tmp_path)
    for name in ("summary-x.png", "poster.png", "walkthrough.gif"):
        assert (tmp_path / name).stat().st_size > 10_000
    with Image.open(tmp_path / "walkthrough.gif") as gif:
        assert gif.n_frames == len(readme_assets.walkthrough_frames(snapshot))
