from pathlib import Path

import pytest

from templates.au_home_services import (
    AMAZON_AU_DISCLOSURE,
    AMAZON_AU_TAG,
    build_script_prompt,
    get_template,
    list_templates,
)
import video


def test_au_home_services_templates_cover_all_three_pillars_and_constraints():
    templates = list_templates()
    pillars = {t.pillar for t in templates}
    assert pillars == {"aircon", "plumbing", "electrical"}

    for tmpl in templates:
        assert len(tmpl.title) <= 60, f"Title exceeds 60 chars: {tmpl.title}"
        assert tmpl.cited_sources, f"Missing cited sources for {tmpl.slug}"
        assert tmpl.disclaimer_text, f"Missing disclaimer for {tmpl.slug}"
        assert len(tmpl.callouts) >= 4
        assert tmpl.callouts[0].kind == "hook"
        prompt = build_script_prompt(tmpl)
        assert tmpl.loop_closer in prompt
        assert "licensed" in prompt.lower()

    # Short 1 & 2 carry compliant Amazon AU links with mp1-home-22 + disclosure; Short 3 is safety-only
    for slug in ("aircon-ducted-service", "plumbing-hot-water-leak"):
        tmpl = get_template(slug)
        assert tmpl.affiliate_url and f"tag={AMAZON_AU_TAG}" in tmpl.affiliate_url
        assert AMAZON_AU_DISCLOSURE in tmpl.full_description()
        assert AMAZON_AU_DISCLOSURE in tmpl.full_pinned_comment()

    elec = get_template("electrical-switchboard-safety")
    assert elec.affiliate_url is None


def test_get_template_raises_key_error_on_unknown_slug():
    with pytest.raises(KeyError):
        get_template("unknown-slug")


@pytest.mark.parametrize(
    "position_spec",
    ["center,top", "center,center", "center,bottom", "left,top", "right,bottom", ""],
)
def test_resolve_safe_zone_position_clamps_strictly_inside_shorts_ui_bounds(position_spec: str):
    clip_w, clip_h = 780, 140
    x, y = video.resolve_safe_zone_position(position_spec, clip_w, clip_h)

    assert x >= video.SAFE_ZONE_LEFT
    assert x + clip_w <= video.SAFE_ZONE_RIGHT
    assert y >= video.SAFE_ZONE_TOP
    assert y + clip_h <= video.SAFE_ZONE_BOTTOM


def test_render_text_card_array_respects_safe_zone_max_width():
    font_path = str((Path(__file__).resolve().parents[1] / "fonts" / "bold_font.ttf").resolve())
    arr = video.render_text_card_array(
        text="AFTER-HOURS EMERGENCY CALLOUTS CAN COST $150-$350 PLUS $180-$350 PER HOUR",
        font_path=font_path,
        font_size=48,
        text_color="#FFFFFF",
        max_width=video.SAFE_ZONE_MAX_WIDTH - 20,
    )
    height, width, channels = arr.shape
    assert channels == 4
    assert width <= video.SAFE_ZONE_MAX_WIDTH - 20
    assert height > 40
