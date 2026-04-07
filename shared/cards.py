"""
Shared card utilities for Poker and Dou Di Zhu.

Provides Python-side card representation, deck management,
and the bridge to Scallop via scallopy.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

SUITS = ["hearts", "diamonds", "clubs", "spades"]
SUIT_SYMBOLS = {"hearts": "\u2665", "diamonds": "\u2666", "clubs": "\u2663", "spades": "\u2660"}
RANK_NAMES = {
    2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8",
    9: "9", 10: "10", 11: "J", 12: "Q", 13: "K", 14: "A",
}
SUIT_COLORS = {"hearts": "red", "diamonds": "red", "clubs": "black", "spades": "black"}

SHARED_SCL_PATH = Path(__file__).parent / "cards.scl"


@dataclass(frozen=True)
class Card:
    """A playing card with rank (2-14) and suit."""

    rank: int
    suit: str

    RANK_NAMES: ClassVar[dict[int, str]] = RANK_NAMES

    @property
    def rank_name(self) -> str:
        return RANK_NAMES[self.rank]

    @property
    def suit_symbol(self) -> str:
        return SUIT_SYMBOLS[self.suit]

    @property
    def color(self) -> str:
        return SUIT_COLORS[self.suit]

    @property
    def display(self) -> str:
        return f"{self.rank_name}{self.suit_symbol}"

    def __str__(self) -> str:
        return self.display

    def as_tuple(self) -> tuple[int, str]:
        """Return (rank, suit) tuple for Scallop facts."""
        return (self.rank, self.suit)


class Deck:
    """A standard 52-card deck with shuffle and deal."""

    def __init__(self, include_jokers: bool = False) -> None:
        self.cards: list[Card] = []
        self.reset(include_jokers)

    def reset(self, include_jokers: bool = False) -> None:
        self.cards = [Card(r, s) for r in range(2, 15) for s in SUITS]
        if include_jokers:
            self.cards.append(Card(16, "black_joker"))
            self.cards.append(Card(17, "red_joker"))
        self.shuffle()

    def shuffle(self) -> None:
        random.shuffle(self.cards)

    def deal(self, n: int) -> list[Card]:
        """Deal n cards from the top of the deck."""
        dealt = self.cards[:n]
        self.cards = self.cards[n:]
        return dealt

    def __len__(self) -> int:
        return len(self.cards)
