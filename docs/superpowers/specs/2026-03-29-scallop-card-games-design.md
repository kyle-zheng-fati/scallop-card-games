# Scallop Card Games Tutorial: Design Spec

## Overview
A beginner-friendly tutorial teaching Scallop probabilistic programming through two card games: **Poker** (5-card hand evaluation) and **Dou Di Zhu** (Chinese "Fight the Landlord"). Each game introduces Scallop concepts progressively, with Python tkinter GUIs.

## Architecture

```
ddz_test/
├── shared/
│   ├── cards.scl          # Lesson 1-3: Relations, rules, ordering
│   └── cards.py           # Python Card/Deck utilities
├── poker/
│   ├── hand_eval.scl      # Lesson 4: Aggregation + hand classification
│   ├── probability.scl    # Lesson 5: Probabilistic facts for opponent modeling
│   ├── engine.py          # Python engine bridging scallopy <-> game logic
│   └── gui.py             # tkinter poker GUI
├── doudizhu/
│   ├── combinations.scl   # Lesson 6: Complex rules + negation for DDZ combos
│   ├── strategy.scl       # Lesson 7: Probabilistic reasoning for hidden cards
│   ├── engine.py          # Python engine bridging scallopy <-> game logic
│   └── gui.py             # tkinter DDZ GUI
├── tests/
│   ├── test_shared.py     # Shared foundation tests
│   ├── test_poker.py      # Poker hand evaluation tests
│   └── test_doudizhu.py   # DDZ combination tests
└── pyproject.toml
```

## Concept Progression

| Lesson | Scallop Concept | Poker | DDZ |
|--------|----------------|-------|-----|
| 1 | Relations & Facts | Suits, ranks | Suits, ranks + jokers |
| 2 | Rules (derived) | card(r,s) generation | card generation |
| 3 | Comparison/ordering | rank_beats | DDZ rank ordering (3<...<2<Joker) |
| 4 | Aggregation (count) | rank_count, suit_count | combo rank counting |
| 5 | Probabilistic facts | Unknown opponent cards | Hidden card estimation |
| 6 | Complex rules + negation | Hand classification | Valid play combinations |
| 7 | Strategy | Win probability | Best play selection |

## Poker Module

### hand_eval.scl
- `hand(rank, suit)` -- populated from Python
- `rank_count(r, n)` -- count cards per rank (aggregation)
- `suit_count(s, n)` -- count cards per suit
- `has_pair/trips/quads(r)` -- pattern detection
- `is_flush/is_straight()` -- hand shape detection
- `hand_type(score)` -- classification (1=high card ... 9=straight flush)
- `best_hand(h)` -- max aggregation

### probability.scl
- Probabilistic facts for unknown opponent cards
- `win_estimate` via derived probabilities

### engine.py
- `PokerEngine` class wrapping ScallopContext
- Methods: `evaluate_hand(cards)`, `estimate_win_prob(my_hand, community)`
- Loads .scl files, injects hand facts, runs, extracts results

### gui.py
- tkinter window: card display area, deal/evaluate buttons
- Cards shown as colored rectangles with rank/suit
- Results panel showing hand type + probability

## DDZ Module

### combinations.scl
- DDZ-specific rank ordering (3 lowest, 2 and jokers highest)
- `my_hand(rank, suit)` -- populated from Python
- Valid combinations: single, pair, triple, bomb, rocket
- Straight detection for DDZ rules (5+ consecutive, no 2/jokers)
- Chain pairs, airplane detection

### strategy.scl
- Probabilistic estimation of opponent cards
- Best play suggestion via aggregation

### engine.py
- `DDZEngine` class wrapping ScallopContext
- Methods: `validate_play(cards)`, `suggest_play(hand, last_play)`
- Three-player game state management

### gui.py
- tkinter window: fan of cards in hand
- Click to select, play button validates via Scallop
- Three player positions, turn indicator

## Testing Strategy
- All .scl files must load and run without error
- Known hand inputs -> expected hand_type outputs
- Known DDZ combos -> expected valid/invalid results
- Python engine integration tests
