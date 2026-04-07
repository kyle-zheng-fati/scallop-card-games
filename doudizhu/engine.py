"""
Dou Di Zhu engine bridging scallopy and game logic.

Uses Scallop programs (combinations.scl, strategy.scl) to validate
card combinations and provide strategic hints.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import scallopy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card, Deck

logger = logging.getLogger(__name__)

COMBINATIONS_SCL = Path(__file__).parent / "combinations.scl"
STRATEGY_SCL = Path(__file__).parent / "strategy.scl"

# DDZ rank ordering: 3,4,...,K,A,2,BlackJoker,RedJoker
DDZ_RANK_ORDER = {
    3: 0, 4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6,
    10: 7, 11: 8, 12: 9, 13: 10, 14: 11,
    2: 12, 16: 13, 17: 14,
}

RANK_DISPLAY = {
    2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8",
    9: "9", 10: "10", 11: "J", 12: "Q", 13: "K", 14: "A",
    16: "BJ", 17: "RJ",
}


class DDZEngine:
    """Bridge between Python DDZ logic and Scallop evaluation."""

    def validate_play(self, cards: list[Card]) -> tuple[bool, str]:
        """
        Check if a set of cards forms a valid DDZ combination.

        Returns:
            (is_valid, combination_name) -- e.g. (True, "Pair")
        """
        if not cards:
            return False, "Empty"

        ctx = scallopy.ScallopContext()
        ctx.import_file(str(COMBINATIONS_SCL))
        ctx.add_facts("play", [c.as_tuple() for c in cards])
        ctx.run()

        # Check combo_type relation for the label
        combo_results = list(ctx.relation("combo_type"))
        if combo_results:
            combo_name = combo_results[0][0]
            return True, combo_name

        # Fallback: check is_valid_play directly
        valid = list(ctx.relation("is_valid_play"))
        if valid:
            return True, "Valid"
        return False, "Invalid"

    def get_strategic_hints(
        self,
        my_hand: list[Card],
        played_cards: list[Card],
    ) -> dict[str, list]:
        """
        Get strategic hints using probabilistic reasoning.

        Returns dict with keys like 'safe_singles', 'my_pairs', 'my_bombs',
        'bomb_threat_prob', 'has_rocket'.
        """
        ctx = scallopy.ScallopContext(provenance="topkproofs")
        ctx.import_file(str(STRATEGY_SCL))

        # My hand (known with certainty)
        ctx.add_facts("my_hand", [(1.0, c.as_tuple()) for c in my_hand])

        # Played cards (known with certainty)
        if played_cards:
            ctx.add_facts("played_card", [(1.0, c.as_tuple()) for c in played_cards])

        # Unseen cards: all cards not in hand and not played
        all_known = {(c.rank, c.suit) for c in my_hand + played_cards}
        all_cards = [(r, s) for r in range(2, 15) for s in ["hearts", "diamonds", "clubs", "spades"]]
        all_cards += [(16, "black_joker"), (17, "red_joker")]
        unseen = [(r, s) for r, s in all_cards if (r, s) not in all_known]
        ctx.add_facts("unseen_card", [(1.0, card) for card in unseen])

        ctx.run()

        hints: dict[str, list] = {}
        hints["safe_singles"] = [r for (r,) in ctx.relation("safe_single")]
        hints["my_pairs"] = [r for (r,) in ctx.relation("my_pair")]
        hints["my_bombs"] = [r for (r,) in ctx.relation("my_bomb")]
        hints["has_rocket"] = bool(list(ctx.relation("my_rocket")))

        bomb_threat = list(ctx.relation("opponent_has_bomb_threat"))
        if bomb_threat:
            hints["bomb_threat_prob"] = bomb_threat[0][0]
        else:
            hints["bomb_threat_prob"] = 0.0

        return hints

    def deal_game(self) -> dict[str, list[Card]]:
        """
        Deal a DDZ game: landlord gets 20, farmers get 17 each.

        Returns dict with 'landlord', 'farmer1', 'farmer2' keys.
        """
        deck = Deck(include_jokers=True)
        farmer1 = sorted(deck.deal(17), key=lambda c: DDZ_RANK_ORDER.get(c.rank, c.rank))
        farmer2 = sorted(deck.deal(17), key=lambda c: DDZ_RANK_ORDER.get(c.rank, c.rank))
        landlord = sorted(deck.deal(20), key=lambda c: DDZ_RANK_ORDER.get(c.rank, c.rank))
        return {"landlord": landlord, "farmer1": farmer1, "farmer2": farmer2}

    def compare_plays(
        self,
        play1: list[Card],
        play1_type: str,
        play2: list[Card],
        play2_type: str,
    ) -> int:
        """
        Compare two plays.

        Returns:
            1 if play1 wins, -1 if play2 wins, 0 if incomparable.
        """
        # Rockets beat everything
        if play1_type == "Rocket":
            return 1
        if play2_type == "Rocket":
            return -1

        # Bombs beat non-bombs
        if play1_type == "Bomb" and play2_type != "Bomb":
            return 1
        if play2_type == "Bomb" and play1_type != "Bomb":
            return -1

        # Same type: compare by highest rank
        if play1_type != play2_type:
            return 0  # Incomparable different types

        max1 = max(DDZ_RANK_ORDER.get(c.rank, c.rank) for c in play1)
        max2 = max(DDZ_RANK_ORDER.get(c.rank, c.rank) for c in play2)
        if max1 > max2:
            return 1
        if max2 > max1:
            return -1
        return 0
