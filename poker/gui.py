"""
Poker GUI -- tkinter interface for the Scallop poker tutorial.

Features:
- Canvas showing 5 community cards + 2 player hole cards
- "Deal" button to start a new hand
- "Evaluate" button to classify the hand via Scallop
- Results label showing hand type name
- Win probability display
- Cards rendered as white rectangles with rank + colored suit symbol

Launch: python -m poker.gui
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from tkinter import Tk, Canvas, Button, Label, Frame, StringVar, font as tkfont

# Ensure parent directory is on path for shared imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card, SUIT_SYMBOLS, SUIT_COLORS, RANK_NAMES
from poker.engine import PokerEngine

logger = logging.getLogger(__name__)

# Card display constants
CARD_WIDTH = 80
CARD_HEIGHT = 120
CARD_PAD = 12
CARD_RADIUS = 8
CANVAS_BG = "#076324"  # Casino green


class PokerGUI:
    """Tkinter GUI for poker hand evaluation with Scallop."""

    def __init__(self) -> None:
        self.engine = PokerEngine()
        self.hole_cards: list[Card] = []
        self.community_cards: list[Card] = []

        # --- Window setup ---
        self.root = Tk()
        self.root.title("Scallop Poker Tutorial")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")

        # --- Fonts ---
        self.title_font = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.label_font = tkfont.Font(family="Helvetica", size=12)
        self.card_rank_font = tkfont.Font(family="Helvetica", size=14, weight="bold")
        self.card_suit_font = tkfont.Font(family="Helvetica", size=22)
        self.result_font = tkfont.Font(family="Helvetica", size=14, weight="bold")

        # --- Title ---
        title_label = Label(
            self.root,
            text="Scallop Poker Hand Evaluator",
            font=self.title_font,
            bg="#1a1a2e",
            fg="white",
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(12, 4))

        # --- Community cards canvas ---
        comm_label = Label(
            self.root,
            text="Community Cards",
            font=self.label_font,
            bg="#1a1a2e",
            fg="#aaaaaa",
        )
        comm_label.grid(row=1, column=0, columnspan=2, pady=(8, 2))

        comm_canvas_width = 5 * CARD_WIDTH + 6 * CARD_PAD
        self.community_canvas = Canvas(
            self.root,
            width=comm_canvas_width,
            height=CARD_HEIGHT + 2 * CARD_PAD,
            bg=CANVAS_BG,
            highlightthickness=2,
            highlightbackground="#0a4a1a",
        )
        self.community_canvas.grid(row=2, column=0, columnspan=2, padx=16, pady=4)

        # --- Hole cards canvas ---
        hole_label = Label(
            self.root,
            text="Your Hand",
            font=self.label_font,
            bg="#1a1a2e",
            fg="#aaaaaa",
        )
        hole_label.grid(row=3, column=0, columnspan=2, pady=(12, 2))

        hole_canvas_width = 2 * CARD_WIDTH + 3 * CARD_PAD
        self.hole_canvas = Canvas(
            self.root,
            width=hole_canvas_width,
            height=CARD_HEIGHT + 2 * CARD_PAD,
            bg=CANVAS_BG,
            highlightthickness=2,
            highlightbackground="#0a4a1a",
        )
        self.hole_canvas.grid(row=4, column=0, columnspan=2, padx=16, pady=4)

        # --- Buttons ---
        button_frame = Frame(self.root, bg="#1a1a2e")
        button_frame.grid(row=5, column=0, columnspan=2, pady=12)

        self.deal_button = Button(
            button_frame,
            text="Deal",
            font=self.label_font,
            command=self._on_deal,
            width=10,
            bg="#2d6a4f",
            fg="white",
            activebackground="#40916c",
            activeforeground="white",
            relief="raised",
            bd=2,
        )
        self.deal_button.grid(row=0, column=0, padx=8)

        self.eval_button = Button(
            button_frame,
            text="Evaluate",
            font=self.label_font,
            command=self._on_evaluate,
            width=10,
            bg="#e76f51",
            fg="white",
            activebackground="#f4a261",
            activeforeground="white",
            relief="raised",
            bd=2,
            state="disabled",
        )
        self.eval_button.grid(row=0, column=1, padx=8)

        # --- Results display ---
        self.result_var = StringVar(value="Press 'Deal' to start")
        result_label = Label(
            self.root,
            textvariable=self.result_var,
            font=self.result_font,
            bg="#1a1a2e",
            fg="#f4a261",
        )
        result_label.grid(row=6, column=0, columnspan=2, pady=(4, 2))

        self.prob_var = StringVar(value="")
        prob_label = Label(
            self.root,
            textvariable=self.prob_var,
            font=self.label_font,
            bg="#1a1a2e",
            fg="#81b29a",
        )
        prob_label.grid(row=7, column=0, columnspan=2, pady=(0, 12))

    def _draw_card(
        self,
        canvas: Canvas,
        x: int,
        y: int,
        card: Card | None = None,
        face_down: bool = False,
    ) -> None:
        """Draw a single card on the canvas at (x, y)."""
        # Card background
        if face_down:
            fill = "#2a4494"
            outline = "#1a2d6d"
        else:
            fill = "white"
            outline = "#cccccc"

        # Rounded rectangle via polygon
        canvas.create_rectangle(
            x, y, x + CARD_WIDTH, y + CARD_HEIGHT,
            fill=fill, outline=outline, width=2,
        )

        if face_down or card is None:
            # Draw card back pattern
            canvas.create_text(
                x + CARD_WIDTH // 2,
                y + CARD_HEIGHT // 2,
                text="?",
                font=self.card_suit_font,
                fill="#4a6fa5",
            )
            return

        # Rank text (top-left)
        rank_text = RANK_NAMES[card.rank]
        text_color = SUIT_COLORS[card.suit]
        canvas.create_text(
            x + 14, y + 18,
            text=rank_text,
            font=self.card_rank_font,
            fill=text_color,
            anchor="center",
        )

        # Suit symbol (center)
        suit_sym = SUIT_SYMBOLS[card.suit]
        canvas.create_text(
            x + CARD_WIDTH // 2,
            y + CARD_HEIGHT // 2 + 4,
            text=suit_sym,
            font=self.card_suit_font,
            fill=text_color,
            anchor="center",
        )

        # Rank text (bottom-right, inverted)
        canvas.create_text(
            x + CARD_WIDTH - 14,
            y + CARD_HEIGHT - 18,
            text=rank_text,
            font=self.card_rank_font,
            fill=text_color,
            anchor="center",
        )

    def _render_cards(self) -> None:
        """Redraw all cards on both canvases."""
        # Community cards
        self.community_canvas.delete("all")
        for i, card in enumerate(self.community_cards):
            x = CARD_PAD + i * (CARD_WIDTH + CARD_PAD)
            y = CARD_PAD
            self._draw_card(self.community_canvas, x, y, card)

        # Draw empty slots if fewer than 5 community cards
        for i in range(len(self.community_cards), 5):
            x = CARD_PAD + i * (CARD_WIDTH + CARD_PAD)
            y = CARD_PAD
            self._draw_card(self.community_canvas, x, y, face_down=True)

        # Hole cards
        self.hole_canvas.delete("all")
        for i, card in enumerate(self.hole_cards):
            x = CARD_PAD + i * (CARD_WIDTH + CARD_PAD)
            y = CARD_PAD
            self._draw_card(self.hole_canvas, x, y, card)

    def _on_deal(self) -> None:
        """Handle 'Deal' button click."""
        game = self.engine.deal_game()
        self.hole_cards = game["hole"]
        self.community_cards = game["community"]

        self._render_cards()
        self.result_var.set("Cards dealt! Press 'Evaluate'")
        self.prob_var.set("")
        self.eval_button.configure(state="normal")

    def _on_evaluate(self) -> None:
        """Handle 'Evaluate' button click."""
        if not self.hole_cards or not self.community_cards:
            self.result_var.set("Deal cards first!")
            return

        # Evaluate best 5-card hand from 7 cards
        hand_type, hand_name = self.engine.evaluate_best_five(
            self.hole_cards, self.community_cards
        )
        self.result_var.set(f"Best Hand: {hand_name}")

        # Estimate win probability
        win_prob = self.engine.estimate_win_probability(
            self.hole_cards, self.community_cards
        )
        self.prob_var.set(f"Estimated Win Probability: {win_prob:.0%}")

    def run(self) -> None:
        """Start the tkinter main loop."""
        self.root.mainloop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = PokerGUI()
    app.run()
