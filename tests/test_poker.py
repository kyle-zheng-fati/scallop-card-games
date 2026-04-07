"""Tests for poker hand evaluation via Scallop."""

import sys
from pathlib import Path

import scallopy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card
from poker.engine import PokerEngine

SCL_PATH = str(Path(__file__).resolve().parent.parent / "poker" / "hand_eval.scl")

engine = PokerEngine()


def _eval(cards: list[tuple[int, str]]) -> int:
    ctx = scallopy.ScallopContext()
    ctx.import_file(SCL_PATH)
    ctx.add_facts("hand", cards)
    ctx.run()
    result = list(ctx.relation("best_hand"))
    return result[0][0] if result else 0


def test_high_card():
    assert _eval([(2, "hearts"), (5, "diamonds"), (7, "clubs"), (9, "spades"), (11, "hearts")]) == 1


def test_pair():
    assert _eval([(10, "hearts"), (10, "diamonds"), (5, "clubs"), (7, "spades"), (9, "hearts")]) == 2


def test_two_pair():
    assert _eval([(10, "hearts"), (10, "diamonds"), (5, "clubs"), (5, "spades"), (9, "hearts")]) == 3


def test_three_of_a_kind():
    assert _eval([(10, "hearts"), (10, "diamonds"), (10, "clubs"), (5, "spades"), (9, "hearts")]) == 4


def test_straight():
    assert _eval([(5, "hearts"), (6, "diamonds"), (7, "clubs"), (8, "spades"), (9, "hearts")]) == 5


def test_flush():
    assert _eval([(2, "hearts"), (5, "hearts"), (7, "hearts"), (9, "hearts"), (11, "hearts")]) == 6


def test_full_house():
    assert _eval([(14, "hearts"), (14, "diamonds"), (14, "clubs"), (13, "hearts"), (13, "diamonds")]) == 7


def test_four_of_a_kind():
    assert _eval([(8, "hearts"), (8, "diamonds"), (8, "clubs"), (8, "spades"), (3, "hearts")]) == 8


def test_straight_flush():
    assert _eval([(5, "hearts"), (6, "hearts"), (7, "hearts"), (8, "hearts"), (9, "hearts")]) == 9


def test_wheel_straight():
    assert _eval([(14, "hearts"), (2, "diamonds"), (3, "clubs"), (4, "spades"), (5, "hearts")]) == 5


def test_engine_evaluate():
    cards = [Card(14, "hearts"), Card(14, "diamonds"), Card(14, "clubs"), Card(13, "hearts"), Card(13, "diamonds")]
    ht, hn = engine.evaluate_hand(cards)
    assert ht == 7
    assert hn == "Full House"
