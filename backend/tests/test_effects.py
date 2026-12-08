from app.sample import sample_stats
from app.themes import THEMES, build_options, finish
from app.themes.effects import auto_light, count_up, light_color


def test_count_up_adds_hidden_steps_and_keeps_real_value():
    body, css = count_up('<text x="1" y="2" class="m">4,821</text>')
    assert css and "@keyframes cu5" in css
    assert body.count("<text") == 6
    assert body.endswith('<text x="1" y="2" class="cu5 m">4,821</text>')
    assert 'aria-hidden="true">578</text>' in body


def test_count_up_skips_small_numbers_words_and_own_opacity():
    for src in ('<text>7</text>', '<text>Python</text>', '<text opacity=".5">120</text>', '<text id="a">120</text>'):
        assert count_up(src) == (src, "")


def test_count_up_keeps_format():
    body, _ = count_up('<text>41.2%</text><text>0086000</text><text>$2,959,000</text><text>1.3k</text>')
    assert ">4.9%<" in body and ">0010320<" in body and ">$355,080<" in body and body.endswith("<text>1.3k</text>")


def test_light_color_flips_backgrounds_and_text():
    assert light_color("050505") > "#E0E0E0"  # near-black background -> near-white
    assert light_color("F0F9FF") < "#808080"  # pale text -> dark


def test_auto_light_uses_overrides_and_keeps_ids():
    svg = '<rect fill="#000000"/><rect fill="#2D4DA6"/><use href="#abc"/><rect fill="url(#abc)"/>'
    out = auto_light(svg, {"#2d4da6": "#F1F4FF"})
    assert 'fill="#F1F4FF"' in out and 'href="#abc"' in out and "url(#abc)" in out
    assert 'fill="#000000"' not in out


def test_every_theme_offers_light_and_dark():
    for theme in THEMES.values():
        assert theme.info()["modes"] == ["dark", "light"]
        svg = theme.render(sample_stats(), build_options("light"))
        assert finish(svg, theme.id, "light").startswith("<svg")


def test_sign_adds_studio_address_before_closing_tag():
    from app.themes.effects import SIGNATURE, sign

    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect/></svg>'
    out = sign(svg)
    assert SIGNATURE in out
    assert out.endswith("</svg>")
    assert 'x="200' in out and 'text-anchor="middle"' in out


def test_finish_signs_only_when_asked():
    from app.themes import finish
    from app.themes.effects import SIGNATURE

    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect/></svg>'
    assert SIGNATURE not in finish(svg, "minimal", "light")
    assert SIGNATURE in finish(svg, "minimal", "light", signed="card")
    assert SIGNATURE in finish(svg, "rpg", "dark", signed="news")


def test_made_with_badge_follows_theme_and_language():
    from xml.etree import ElementTree

    from app.themes import THEMES
    from app.themes.contacts import render_made_with

    for theme_id in THEMES:
        for mode in ("dark", "light"):
            svg = render_made_with(theme_id, mode, "pt")
            ElementTree.fromstring(svg)
            assert "Git README Studio BK" in svg and "feito com" in svg
    assert "made with" in render_made_with("arcade", "dark", "en").lower()
    assert render_made_with("arcade", "dark") != render_made_with("fluent", "light")


def test_made_with_plaque_is_a_themed_object_in_every_language():
    from xml.etree import ElementTree

    from app.themes import THEMES
    from app.themes.contacts import render_made_with

    for theme_id in THEMES:
        for lang in ("pt", "en", "de", "hi", "zh", "ja"):
            svg = render_made_with(theme_id, "dark", lang)
            root = ElementTree.fromstring(svg)
            assert root.get("height") == "40" and float(root.get("width")) > 150
    # each theme draws its own object, not one shared pill
    assert len({render_made_with(t, "dark", "pt") for t in THEMES}) == len(THEMES)
