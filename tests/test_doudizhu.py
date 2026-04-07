"""Tests for Dou Di Zhu combination validation via Scallop."""

import sys
from pathlib import Path

import scallopy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card
from doudizhu.engine import DDZEngine

SCL_PATH = str(Path(__file__).resolve().parent.parent / "doudizhu" / "combinations.scl")

engine = DDZEngine()


def _combo(cards: list[tuple[int, str]]) -> str:
    ctx = scallopy.ScallopContext()
    ctx.import_file(SCL_PATH)
    ctx.add_facts("play", cards)
    ctx.run()
    results = list(ctx.relation("combo_type"))
    return results[0][0] if results else "Invalid"


def test_single():
    assert _combo([(3, "hearts")]) == "Single"


def test_pair():
    assert _combo([(7, "hearts"), (7, "diamonds")]) == "Pair"


def test_triple():
    assert _combo([(9, "hearts"), (9, "diamonds"), (9, "clubs")]) == "Triple"


def test_bomb():
    assert _combo([(8, "hearts"), (8, "diamonds"), (8, "clubs"), (8, "spades")]) == "Bomb"


def test_rocket():
    assert _combo([(16, "black_joker"), (17, "red_joker")]) == "Rocket"


def test_triple_single():
    assert _combo([(5, "hearts"), (5, "diamonds"), (5, "clubs"), (9, "hearts")]) == "Triple+Single"


def test_triple_pair():
    assert _combo([(5, "hearts"), (5, "diamonds"), (5, "clubs"), (9, "hearts"), (9, "diamonds")]) == "Triple+Pair"


def test_straight():
    assert _combo([(5, "hearts"), (6, "diamonds"), (7, "clubs"), (8, "spades"), (9, "hearts")]) == "Straight"


def test_consecutive_pairs():
    cards = [(3, "hearts"), (3, "diamonds"), (4, "hearts"), (4, "diamonds"), (5, "hearts"), (5, "diamonds")]
    assert _combo(cards) == "Consecutive Pairs"


def test_invalid_three_random():
    assert _combo([(3, "hearts"), (7, "diamonds"), (12, "clubs")]) == "Invalid"


def test_invalid_straight_with_2():
    # Straights cannot include rank 2 (DDZ value 15)
    assert _combo([(12, "h"), (13, "d"), (14, "c"), (2, "s"), (3, "h")]) == "Invalid"


def test_engine_validate():
    valid, name = engine.validate_play([Card(8, "hearts"), Card(8, "diamonds"), Card(8, "clubs"), Card(8, "spades")])
    assert valid is True
    assert name == "Bomb"


def test_engine_deal():
    game = engine.deal_game()
    assert len(game["landlord"]) == 20
    assert len(game["farmer1"]) == 17
    assert len(game["farmer2"]) == 17
