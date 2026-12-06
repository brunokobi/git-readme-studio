"""The game themes show exactly three level classes."""
from app.sample import sample_stats
from app.themes.arcade import grade
from app.themes.base import wanted_level
from app.themes.football_manager import tier_of
from app.themes.rpg import RARITIES as RPG_RARITIES
from app.themes.tcg_card import RARITIES as TCG_RARITIES, _repo_rarity, rarity


def test_tcg_has_three_rarities():
    assert set(TCG_RARITIES) == {"RARE", "EPIC", "LEGENDARY"}
    assert [_repo_rarity(s) for s in (0, 24, 25, 99, 100)] == ["RARE", "RARE", "EPIC", "EPIC", "LEGENDARY"]
    stats = sample_stats()
    for stars, followers, commits, expected in ((0, 0, 0, "RARE"), (500, 0, 0, "EPIC"), (2000, 0, 0, "LEGENDARY")):
        stats.total_stars, stats.followers, stats.total_commits = stars, followers, commits
        assert rarity(stats) == expected


def test_other_game_themes_have_three_classes():
    assert len(RPG_RARITIES) == 3
    assert {tier_of(v) for v in range(40, 100)} == {"standout", "year", "legend"}
    stats = sample_stats()
    levels = set()
    for c in (0, 999, 1000, 1999, 2000, 9000):
        stats.contributions_last_year = c
        levels.add(wanted_level(stats))
    assert levels == {3, 4, 5}
    assert grade(sample_stats()) in "SAB"


def test_tactical_ops_has_three_ranks():
    from app.themes.scifi_hud import RANKS, rank_of
    assert [r for r, _, _ in RANKS] == ["global", "supreme", "eagle"]
    stats = sample_stats()
    assert rank_of(stats) == "global"
    for field in ("total_commits", "contributions_last_year", "total_prs", "total_stars"):
        setattr(stats, field, 0)
    assert rank_of(stats) == "eagle"


def test_anime_has_three_ranks():
    from app.themes.anime import GATE_RANKS, RANK_COLORS, RANKS, _gate_rank
    assert [r for r, _ in RANKS] == ["S", "A", "B"] and set(RANK_COLORS) == {"S", "A", "B"}
    assert [l for _, l in GATE_RANKS] == ["S", "A", "B"]
    assert [_gate_rank(s) for s in (0, 24, 25, 99, 100)] == ["B", "B", "A", "A", "S"]
