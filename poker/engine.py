"""
Poker engine bridging scallopy and game logic.

Uses Scallop programs (hand_eval.scl, probability.scl) to evaluate
poker hands and estimate win probabilities.
"""

from __future__ import annotations

import logging
from pathlib import Path

import scallopy

# Import shared card utilities from parent package
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card, Deck

logger = logging.getLogger(__name__)

# Paths to Scallop files
HAND_EVAL_SCL = Path(__file__).parent / "hand_eval.scl"
PROBABILITY_SCL = Path(__file__).parent / "probability.scl"

# Human-readable names for hand type integers
HAND_TYPE_NAMES: dict[int, str] = {
    1: "High Card",
    2: "One Pair",
    3: "Two Pair",
    4: "Three of a Kind",
    5: "Straight",
    6: "Flush",
    7: "Full House",
    8: "Four of a Kind",
    9: "Straight Flush",
}


class PokerEngine:
    """Bridge between Python game logic and Scallop evaluation."""

    def evaluate_hand(self, cards: list[Card]) -> tuple[int, str]:
        """
        Evaluate a 5-card poker hand using hand_eval.scl.

        Args:
            cards: Exactly 5 Card objects.

        Returns:
            (hand_type_int, hand_type_name) -- e.g. (7, "Full House")

        Raises:
            ValueError: If not exactly 5 cards provided.
        """
        if len(cards) != 5:
            raise ValueError(f"Expected 5 cards, got {len(cards)}")

        ctx = scallopy.ScallopContext()
        ctx.import_file(str(HAND_EVAL_SCL))

        # Inject the 5 cards as facts: hand(rank, suit)
        facts = [card.as_tuple() for card in cards]
        ctx.add_facts("hand", facts)

        ctx.run()

        # Read the best hand classification
        results = list(ctx.relation("best_hand"))
        if not results:
            logger.warning("No hand type detected for cards: %s", cards)
            return (0, "Unknown")

        hand_type = results[0][0]
        hand_name = HAND_TYPE_NAMES.get(hand_type, "Unknown")
        logger.info("Evaluated hand: %s -> %d (%s)", cards, hand_type, hand_name)
        return (hand_type, hand_name)

    def evaluate_best_five(self, hole: list[Card], community: list[Card]) -> tuple[int, str]:
        """
        Find the best 5-card hand from hole cards + community cards.

        Tries all C(n, 5) combinations and returns the best one.

        Args:
            hole: Player's hole cards (typically 2).
            community: Community cards (up to 5).

        Returns:
            (hand_type_int, hand_type_name) for the best 5-card hand.
        """
        from itertools import combinations

        all_cards = hole + community
        if len(all_cards) < 5:
            raise ValueError(
                f"Need at least 5 cards total, got {len(all_cards)}"
            )

        best_type = 0
        best_name = "Unknown"

        for combo in combinations(all_cards, 5):
            hand_type, hand_name = self.evaluate_hand(list(combo))
            if hand_type > best_type:
                best_type = hand_type
                best_name = hand_name

        logger.info(
            "Best 5 from %d cards: %d (%s)",
            len(all_cards), best_type, best_name,
        )
        return (best_type, best_name)

    def estimate_win_probability(
        self, my_hand: list[Card], community: list[Card]
    ) -> float:
        """
        Estimate win probability using probability.scl with topkproofs.

        This uses Scallop's probabilistic provenance to estimate
        how likely the opponent can beat us.

        Args:
            my_hand: Player's hole cards.
            community: Community cards.

        Returns:
            Estimated probability of winning (0.0 to 1.0).
        """
        ctx = scallopy.ScallopContext(provenance="topkproofs")
        ctx.import_file(str(PROBABILITY_SCL))

        # In topkproofs mode, facts need probability tags: (prob, tuple)
        my_facts = [(1.0, card.as_tuple()) for card in my_hand]
        comm_facts = [(1.0, card.as_tuple()) for card in community]

        ctx.add_facts("my_hand", my_facts)
        ctx.add_facts("community", comm_facts)

        ctx.run()

        # Read the "danger" relation -- probability of opponent threats
        danger_results = list(ctx.relation("danger"))
        if danger_results:
            # danger_results is like [(probability, ())]
            danger_prob = danger_results[0][0]
        else:
            danger_prob = 0.0

        # Check if we paired with the board
        paired_results = list(ctx.relation("we_paired"))
        paired = bool(paired_results)

        # Simple heuristic: win probability = 1 - danger + bonus for pairing
        # Clamp to [0.0, 1.0]
        win_prob = 1.0 - danger_prob
        if paired:
            win_prob = min(1.0, win_prob + 0.15)
        win_prob = max(0.0, min(1.0, win_prob))

        logger.info(
            "Win probability: %.2f (danger=%.2f, paired=%s)",
            win_prob, danger_prob, paired,
        )
        return win_prob

    def deal_game(self) -> dict[str, list[Card]]:
        """
        Deal a new poker game: 2 hole cards + 5 community cards.

        Returns:
            Dictionary with keys "hole" and "community".
        """
        deck = Deck()
        hole = deck.deal(2)
        community = deck.deal(5)
        logger.info("Dealt hole=%s, community=%s", hole, community)
        return {"hole": hole, "community": community}
