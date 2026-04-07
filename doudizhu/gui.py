"""
Dou Di Zhu GUI -- tkinter interface for the Scallop DDZ tutorial.

Features:
- Fan of clickable cards in player's hand
- Select/deselect cards by clicking
- "Play" validates the selection via Scallop
- "Deal" starts a new game
- "Hint" shows strategic analysis from probabilistic Scallop
- Status showing combination type and validity

Launch: python -m doudizhu.gui
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from tkinter import Tk, Canvas, Button, Label, Frame, StringVar, font as tkfont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.cards import Card, SUIT_SYMBOLS, SUIT_COLORS, RANK_NAMES
from doudizhu.engine import DDZEngine, DDZ_RANK_ORDER, RANK_DISPLAY

logger = logging.getLogger(__name__)

CARD_W = 65
CARD_H = 95
CARD_OVERLAP = 40  # Horizontal overlap for dense hand display
CARD_PAD = 10
SELECTED_LIFT = 20  # Pixels to raise selected cards
CANVAS_BG = "#1a3a1a"


class DDZGUI:
    """Tkinter GUI for Dou Di Zhu with Scallop validation."""

    def __init__(self) -> None:
        self.engine = DDZEngine()
        self.hand: list[Card] = []
        self.selected: set[int] = set()  # Indices of selected cards
        self.played_cards: list[Card] = []
        self.role = "Landlord"

        # --- Window ---
        self.root = Tk()
        self.root.title("Scallop Dou Di Zhu (斗地主) Tutorial")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d1b0d")

        # --- Fonts ---
        self.title_font = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.label_font = tkfont.Font(family="Helvetica", size=11)
        self.card_rank_font = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.card_suit_font = tkfont.Font(family="Helvetica", size=16)
        self.result_font = tkfont.Font(family="Helvetica", size=13, weight="bold")
        self.hint_font = tkfont.Font(family="Helvetica", size=10)

        # --- Title ---
        Label(
            self.root, text="斗地主 Dou Di Zhu", font=self.title_font,
            bg="#0d1b0d", fg="#e8c547",
        ).grid(row=0, column=0, columnspan=3, pady=(10, 2))

        # --- Role indicator ---
        self.role_var = StringVar(value="Role: --")
        Label(
            self.root, textvariable=self.role_var, font=self.label_font,
            bg="#0d1b0d", fg="#aaaaaa",
        ).grid(row=1, column=0, columnspan=3, pady=2)

        # --- Play area (shows last played cards) ---
        Label(
            self.root, text="Table", font=self.label_font,
            bg="#0d1b0d", fg="#777777",
        ).grid(row=2, column=0, columnspan=3, pady=(8, 0))

        self.table_canvas = Canvas(
            self.root, width=600, height=CARD_H + 2 * CARD_PAD,
            bg=CANVAS_BG, highlightthickness=1, highlightbackground="#2a5a2a",
        )
        self.table_canvas.grid(row=3, column=0, columnspan=3, padx=12, pady=4)

        # --- Hand area ---
        Label(
            self.root, text="Your Hand (click to select)", font=self.label_font,
            bg="#0d1b0d", fg="#777777",
        ).grid(row=4, column=0, columnspan=3, pady=(10, 0))

        self.hand_canvas = Canvas(
            self.root, width=820, height=CARD_H + SELECTED_LIFT + 2 * CARD_PAD,
            bg=CANVAS_BG, highlightthickness=1, highlightbackground="#2a5a2a",
        )
        self.hand_canvas.grid(row=5, column=0, columnspan=3, padx=12, pady=4)
        self.hand_canvas.bind("<Button-1>", self._on_card_click)

        # --- Buttons ---
        btn_frame = Frame(self.root, bg="#0d1b0d")
        btn_frame.grid(row=6, column=0, columnspan=3, pady=10)

        self.deal_btn = Button(
            btn_frame, text="Deal", font=self.label_font,
            command=self._on_deal, width=8,
            bg="#2d6a4f", fg="white", activebackground="#40916c",
        )
        self.deal_btn.grid(row=0, column=0, padx=6)

        self.play_btn = Button(
            btn_frame, text="Play", font=self.label_font,
            command=self._on_play, width=8,
            bg="#e76f51", fg="white", activebackground="#f4a261",
            state="disabled",
        )
        self.play_btn.grid(row=0, column=1, padx=6)

        self.hint_btn = Button(
            btn_frame, text="Hint", font=self.label_font,
            command=self._on_hint, width=8,
            bg="#457b9d", fg="white", activebackground="#6fa8c7",
            state="disabled",
        )
        self.hint_btn.grid(row=0, column=2, padx=6)

        self.pass_btn = Button(
            btn_frame, text="Pass", font=self.label_font,
            command=self._on_pass, width=8,
            bg="#6c757d", fg="white", activebackground="#868e96",
            state="disabled",
        )
        self.pass_btn.grid(row=0, column=3, padx=6)

        # --- Status ---
        self.status_var = StringVar(value="Press 'Deal' to start a game")
        Label(
            self.root, textvariable=self.status_var, font=self.result_font,
            bg="#0d1b0d", fg="#e8c547",
        ).grid(row=7, column=0, columnspan=3, pady=2)

        # --- Hint text ---
        self.hint_var = StringVar(value="")
        Label(
            self.root, textvariable=self.hint_var, font=self.hint_font,
            bg="#0d1b0d", fg="#81b29a", wraplength=700,
        ).grid(row=8, column=0, columnspan=3, pady=(0, 10))

    def _draw_card(
        self, canvas: Canvas, x: int, y: int,
        card: Card | None = None, selected: bool = False,
    ) -> None:
        """Draw a single card on the canvas."""
        if selected:
            y -= SELECTED_LIFT

        # Background
        fill = "#fffff0" if card else "#2a4494"
        outline = "#e8c547" if selected else "#999999"
        width = 3 if selected else 1

        canvas.create_rectangle(
            x, y, x + CARD_W, y + CARD_H,
            fill=fill, outline=outline, width=width,
        )

        if card is None:
            canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2,
                text="?", font=self.card_suit_font, fill="#4a6fa5",
            )
            return

        # Handle jokers specially
        if card.rank in (16, 17):
            joker_color = "red" if card.rank == 17 else "black"
            joker_text = "RJ" if card.rank == 17 else "BJ"
            canvas.create_text(
                x + CARD_W // 2, y + 16,
                text=joker_text, font=self.card_rank_font, fill=joker_color,
            )
            canvas.create_text(
                x + CARD_W // 2, y + CARD_H // 2 + 6,
                text="\u2605", font=self.card_suit_font, fill=joker_color,
            )
            return

        # Normal card
        rank_text = RANK_NAMES.get(card.rank, str(card.rank))
        text_color = SUIT_COLORS.get(card.suit, "black")
        suit_sym = SUIT_SYMBOLS.get(card.suit, "?")

        canvas.create_text(
            x + 12, y + 14,
            text=rank_text, font=self.card_rank_font, fill=text_color,
        )
        canvas.create_text(
            x + CARD_W // 2, y + CARD_H // 2 + 6,
            text=suit_sym, font=self.card_suit_font, fill=text_color,
        )

    def _render_hand(self) -> None:
        """Redraw the player's hand."""
        self.hand_canvas.delete("all")
        for i, card in enumerate(self.hand):
            x = CARD_PAD + i * CARD_OVERLAP
            y = CARD_PAD + SELECTED_LIFT
            is_selected = i in self.selected
            self._draw_card(self.hand_canvas, x, y, card, selected=is_selected)

    def _render_table(self, cards: list[Card] | None = None) -> None:
        """Render cards on the table."""
        self.table_canvas.delete("all")
        if not cards:
            self.table_canvas.create_text(
                300, (CARD_H + 2 * CARD_PAD) // 2,
                text="No cards played yet", font=self.label_font, fill="#555555",
            )
            return
        for i, card in enumerate(cards):
            x = CARD_PAD + i * (CARD_W + 6)
            y = CARD_PAD
            self._draw_card(self.table_canvas, x, y, card)

    def _on_card_click(self, event) -> None:
        """Handle clicks on the hand canvas to select/deselect cards."""
        if not self.hand:
            return

        # Determine which card was clicked based on x coordinate
        # Cards overlap, so clicking in the overlap region selects the topmost (rightmost)
        clicked_idx = -1
        for i in range(len(self.hand) - 1, -1, -1):
            x_start = CARD_PAD + i * CARD_OVERLAP
            x_end = x_start + CARD_W
            if x_start <= event.x <= x_end:
                clicked_idx = i
                break

        if clicked_idx < 0:
            return

        if clicked_idx in self.selected:
            self.selected.discard(clicked_idx)
        else:
            self.selected.add(clicked_idx)

        self._render_hand()

        # Update status with selection count
        n = len(self.selected)
        if n > 0:
            self.status_var.set(f"{n} card{'s' if n > 1 else ''} selected")
        else:
            self.status_var.set("Select cards to play")

    def _on_deal(self) -> None:
        """Deal a new DDZ game."""
        game = self.engine.deal_game()
        self.hand = game["landlord"]
        self.role = "Landlord"
        self.selected.clear()
        self.played_cards.clear()

        self.role_var.set(f"Role: {self.role} ({len(self.hand)} cards)")
        self.status_var.set(f"You are the Landlord with {len(self.hand)} cards. Select and play!")
        self.hint_var.set("")

        self._render_hand()
        self._render_table()

        self.play_btn.configure(state="normal")
        self.hint_btn.configure(state="normal")
        self.pass_btn.configure(state="normal")

    def _on_play(self) -> None:
        """Validate and play selected cards via Scallop."""
        if not self.selected:
            self.status_var.set("Select cards first!")
            return

        selected_cards = [self.hand[i] for i in sorted(self.selected)]
        is_valid, combo_name = self.engine.validate_play(selected_cards)

        if is_valid:
            self.status_var.set(f"Played: {combo_name}!")
            self._render_table(selected_cards)

            # Remove played cards from hand
            self.played_cards.extend(selected_cards)
            self.hand = [c for i, c in enumerate(self.hand) if i not in self.selected]
            self.selected.clear()
            self._render_hand()
            self.role_var.set(f"Role: {self.role} ({len(self.hand)} cards)")

            if not self.hand:
                self.status_var.set("You win! All cards played!")
                self.play_btn.configure(state="disabled")
                self.hint_btn.configure(state="disabled")
                self.pass_btn.configure(state="disabled")
        else:
            self.status_var.set(f"Invalid combination! Try again.")

    def _on_hint(self) -> None:
        """Show strategic hints from Scallop probabilistic analysis."""
        if not self.hand:
            return

        hints = self.engine.get_strategic_hints(self.hand, self.played_cards)

        parts = []
        if hints.get("has_rocket"):
            parts.append("You have the ROCKET (both jokers)!")
        if hints.get("my_bombs"):
            bomb_ranks = [RANK_DISPLAY.get(r, str(r)) for r in hints["my_bombs"]]
            parts.append(f"Bombs: {', '.join(bomb_ranks)}")
        if hints.get("my_pairs"):
            pair_ranks = [RANK_DISPLAY.get(r, str(r)) for r in hints["my_pairs"]]
            parts.append(f"Pairs: {', '.join(pair_ranks)}")
        if hints.get("safe_singles"):
            safe = [RANK_DISPLAY.get(r, str(r)) for r in hints["safe_singles"]]
            parts.append(f"Safe singles (high): {', '.join(safe)}")

        bomb_prob = hints.get("bomb_threat_prob", 0)
        if bomb_prob > 0:
            parts.append(f"Opponent bomb threat: {bomb_prob:.0%}")

        self.hint_var.set(" | ".join(parts) if parts else "No special hints")

    def _on_pass(self) -> None:
        """Pass the turn."""
        self.selected.clear()
        self._render_hand()
        self.status_var.set("Passed. Opponent's turn...")
        self.hint_var.set("")

    def run(self) -> None:
        """Start the tkinter main loop."""
        self.root.mainloop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = DDZGUI()
    app.run()
