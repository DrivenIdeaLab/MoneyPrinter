"""Unit tests for Quality Bar v2: Frame-1 visual proof, homelab asset loader,
strict copy-consistency QC, direct Amazon AU dp/<ASIN> validation, and Batch 3 templates.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from PIL import Image

from homelab_assets import load_homelab_scene_assets
from qc import (
    validate_amazon_au_product_link,
    validate_template_copy_consistency,
)
from templates.au_home_services import (
    AMAZON_AU_DISCLOSURE,
    CalloutSpec,
    get_template,
    list_templates,
)
from video import CalloutOverlay
from visuals import is_image_asset, resolve_callout_window, resolve_render_media


def _make_portrait_png(path: Path, size: tuple[int, int] = (1080, 1920)) -> Path:
    img = Image.new("RGB", size, (15, 23, 42))
    img.save(path, format="PNG")
    return path


def test_frame1_visual_proof_defers_early_hook_callout():
    hook = CalloutOverlay(text="CLEAN GUTTERS BEFORE STORMS", start=0.0, end=3.2, kind="hook")
    start, end = resolve_callout_window(hook, frame1_visual_proof=True, frame1_clear_seconds=1.0)
    assert start == 1.0
    assert end == 3.2

    # When disabled, original timing is preserved
    s_off, e_off = resolve_callout_window(hook, frame1_visual_proof=False)
    assert s_off == 0.0
    assert e_off == 3.2


def test_is_image_asset_detects_still_images_vs_video():
    assert is_image_asset("/tmp/mp1-short07-scene01-frame1.png") is True
    assert is_image_asset("/tmp/scene.JPG") is True
    assert is_image_asset("/tmp/clip.mp4") is False


def test_homelab_loader_consumes_valid_artifacts_and_preserves_frame1(tmp_path: Path):
    _make_portrait_png(tmp_path / "mp1-short07-scene01-frame1.png")
    _make_portrait_png(tmp_path / "mp1-short07-scene02.png")
    _make_portrait_png(tmp_path / "mp1-short07-scene03.png")

    res = load_homelab_scene_assets(
        ["mp1-short07-scene01-frame1", "mp1-short07-scene02", "mp1-short07-scene03"],
        artifacts_dir=tmp_path,
        fallback_clips=["/tmp/stock1.mp4"],
    )
    assert res.homelab_used == 3
    assert res.fallback_used == 0
    assert res.missing_job_ids == []
    assert res.frame1_is_homelab is True
    assert len(res.media_paths) == 3
    assert res.media_paths[0].endswith("mp1-short07-scene01-frame1.png")


def test_homelab_loader_graceful_fallback_when_absent_or_invalid(tmp_path: Path):
    # Create one valid image and one undersized/invalid image; leave third missing
    _make_portrait_png(tmp_path / "job-1.png", size=(1080, 1920))
    _make_portrait_png(tmp_path / "job-2.png", size=(320, 320))

    res = resolve_render_media(
        ["job-1", "job-2", "job-3"],
        fallback_clips=["/tmp/fallback_a.mp4", "/tmp/fallback_b.mp4"],
        artifacts_dir=str(tmp_path),
    )
    assert res.homelab_used == 1
    assert res.fallback_used == 2
    assert res.missing_job_ids == ["job-2", "job-3"]
    assert res.frame1_is_homelab is True
    assert res.media_paths == [
        str(tmp_path / "job-1.png"),
        "/tmp/fallback_a.mp4",
        "/tmp/fallback_b.mp4",
    ]


def test_direct_amazon_au_dp_validator_accepts_dp_and_rejects_search():
    desc = f"Check it out. {AMAZON_AU_DISCLOSURE}"
    pin = f"Link below. {AMAZON_AU_DISCLOSURE}"

    ok, fails, meta = validate_amazon_au_product_link(
        "https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22",
        pillar="plumbing",
        description=desc,
        pinned_comment=pin,
        disclosure=AMAZON_AU_DISCLOSURE,
        require_direct_dp=True,
    )
    assert ok is True, fails
    assert meta["asin"] == "B0DHGJ4TGG"

    ok_s, fails_s, _ = validate_amazon_au_product_link(
        "https://www.amazon.com.au/s?k=gutter+guard&tag=mp1-home-22",
        pillar="plumbing",
        description=desc,
        pinned_comment=pin,
        disclosure=AMAZON_AU_DISCLOSURE,
        require_direct_dp=True,
    )
    assert ok_s is False
    assert any("search URL is disallowed" in f for f in fails_s)


def test_direct_amazon_au_validator_enforces_electrical_safety_only():
    ok_clean, fails_clean, _ = validate_amazon_au_product_link(
        None,
        pillar="electrical",
        description="Safety info only.",
        pinned_comment="Use a licensed AU electrician.",
        disclosure=None,
        require_direct_dp=True,
    )
    assert ok_clean is True, fails_clean

    ok_bad, fails_bad, _ = validate_amazon_au_product_link(
        "https://www.amazon.com.au/dp/B0DHGJ4TGG?tag=mp1-home-22",
        pillar="electrical",
        description="Safety info.",
        pinned_comment="Safety info.",
        disclosure=AMAZON_AU_DISCLOSURE,
        require_direct_dp=True,
    )
    assert ok_bad is False
    assert any("electrical" in f.lower() for f in fails_bad)


def test_copy_consistency_qc_catches_mismatched_labels_disclaimers_drift_and_dups():
    base = get_template("aircon-draught-sealing")

    # 1. Cross-pillar card label mismatch
    bad_card = replace(
        base,
        callouts=base.callouts + (CalloutSpec("PLUMBING GUTTER CHECK", kind="checklist"),),
    )
    rep_card = validate_template_copy_consistency(bad_card, require_direct_dp=True)
    assert rep_card.passed is False
    assert rep_card.checks["card_label_consistency"] is False

    # 2. Copy-pasted / wrong disclaimer (plumber disclaimer on aircon Short)
    bad_disc = replace(
        base,
        disclaimer_text="General info only. Use a licensed AU plumber for repairs.",
    )
    rep_disc = validate_template_copy_consistency(bad_disc, require_direct_dp=True)
    assert rep_disc.passed is False
    assert rep_disc.checks["disclaimer_consistency"] is False

    # 3. Script/overlay numeric drift (fabricated stat 99% not in script/facts)
    bad_drift = replace(
        base,
        callouts=base.callouts + (CalloutSpec("SAVES 99% INSTANTLY", kind="stat"),),
    )
    rep_drift = validate_template_copy_consistency(bad_drift, require_direct_dp=True)
    assert rep_drift.passed is False
    assert rep_drift.checks["script_overlay_alignment"] is False

    # 4. Duplicate slug vs earlier batch
    rep_dup = validate_template_copy_consistency(
        base,
        existing_slugs=["aircon-draught-sealing"],
        require_direct_dp=True,
    )
    assert rep_dup.passed is False
    assert rep_dup.checks["duplicate_slug"] is False


def test_all_four_batch3_templates_pass_strict_quality_bar_v2_qc():
    earlier_slugs = [t.slug for t in list_templates("w1b1")] + [t.slug for t in list_templates("w1b2")]
    batch3 = list_templates("w1b3")
    assert len(batch3) == 4

    for tpl in batch3:
        report = validate_template_copy_consistency(
            tpl,
            existing_slugs=earlier_slugs,
            require_direct_dp=True,
            verify_live_affiliate=False,
        )
        assert report.passed is True, f"{tpl.slug} failed QC: {report.failures}"
        assert len(tpl.title) <= 60
        assert len(tpl.homelab_scene_jobs) == 3
        assert tpl.homelab_scene_jobs[0].endswith("-frame1")
        if tpl.pillar == "electrical":
            assert tpl.affiliate_url is None
        else:
            assert tpl.affiliate_url is not None
            assert "/dp/" in tpl.affiliate_url
            assert tpl.affiliate_reason
