import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS, common
from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.arcade import ACHIEVEMENTS, achievements

# One characteristic translated string per theme and language.
MARKERS = {
    "rpg": {"en": "SPELLBOOK", "pt": "GRIMÓRIO", "hi": "मंत्र-पुस्तक", "zh": "魔法书", "ja": "魔導書", "de": "ZAUBERBUCH"},
    "arcade": {"en": "STAGE SELECT", "pt": "SELEÇÃO DE FASE", "hi": "स्टेज चुनें", "zh": "选择关卡",
               "ja": "ステージセレクト", "de": "LEVELAUSWAHL"},
}
FULL_MARKERS = {
    "rpg": {"en": "QUEST LOG", "pt": "DIÁRIO DE MISSÕES", "hi": "अभियान डायरी", "zh": "任务日志", "ja": "冒険の記録",
            "de": "QUESTBUCH"},
    "arcade": {"en": "PRESS START", "pt": "APERTE START", "hi": "स्टार्ट दबाएँ", "zh": "按下开始键",
               "ja": "スタートを押してね", "de": "START DRÜCKEN"},
}
ERROR_MARKERS = {
    "rpg": {"en": "The oracle speaks", "pt": "O oráculo diz", "hi": "भविष्यवक्ता", "zh": "神谕", "ja": "神託", "de": "Das Orakel"},
    "arcade": {"en": "GAME OVER", "pt": "FIM DE JOGO", "hi": "गेम ओवर", "zh": "游戏结束", "ja": "ゲームオーバー",
               "de": "SPIEL VORBEI"},
}
VISITOR_MARKERS = {
    "rpg": {"en": "A traveler", "pt": "Um viajante", "hi": "यात्री", "zh": "旅人", "ja": "旅人", "de": "Ein Reisender"},
    "arcade": {"en": "PLAYER 2", "pt": "JOGADOR 2", "hi": "प्लेयर 2", "zh": "2P", "ja": "参戦", "de": "SPIELER 2"},
}
CASES = [(t, lang) for t in MARKERS for lang in LANGS]


@pytest.mark.parametrize(("theme_id", "lang"), CASES)
def test_render_translated(theme_id, lang):
    theme = THEMES[theme_id]
    compact = theme.render(sample_stats(), build_options(None, None, None, "compact", lang))
    full = theme.render(sample_stats(), build_options(None, None, None, "full", lang))
    ET.fromstring(compact)
    ET.fromstring(full)
    assert MARKERS[theme_id][lang] in compact
    assert FULL_MARKERS[theme_id][lang] in full
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": [],
                                              "weekday_totals": [0] * 7})
    ET.fromstring(theme.render(empty, build_options(None, None, None, "full", lang)))


@pytest.mark.parametrize(("theme_id", "lang"), CASES)
def test_error_and_visitor_translated(theme_id, lang):
    theme = THEMES[theme_id]
    opts = build_options(None, None, None, None, lang)
    title, detail = common(lang)["err_404"]
    error = theme.render_error(title, detail.format(user="octodev"), opts)
    visitor = theme.render_visitor("Vitória, ES", opts)
    ET.fromstring(error)
    ET.fromstring(visitor)
    assert ERROR_MARKERS[theme_id][lang] in error
    assert VISITOR_MARKERS[theme_id][lang] in visitor


def test_achievements_keep_ids_and_rules():
    stats = sample_stats()
    english = achievements(stats)
    assert [name for name, _, _ in english] == [key for key, _, _ in ACHIEVEMENTS]
    for lang in LANGS:
        local = achievements(stats, lang)
        assert [ok for _, _, ok in local] == [ok for _, _, ok in english]
    assert achievements(stats, "pt")[0][0] == "POLIGLOTA"
