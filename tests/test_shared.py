"""Tests for shared card foundation."""

import sys
from pathlib import Path

import scallopy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card, Deck, SHARED_SCL_PATH


def test_cards_scl_compiles():
    ctx = scallopy.ScallopContext()
    ctx.import_file(str(SHARED_SCL_PATH))
    ctx.run()
    assert len(list(ctx.relation("card"))) == 52


def test_card_display():
    c = Card(14, "hearts")
    assert c.display == "A\u2665"
    assert c.color == "red"


def test_deck_52():
    d = Deck()
    assert len(d) == 52


def test_deck_54_with_jokers():
    d = Deck(include_jokers=True)
    assert len(d) == 54


def test_deck_deal():
    d = Deck()
    hand = d.deal(5)
    assert len(hand) == 5
    assert len(d) == 47
