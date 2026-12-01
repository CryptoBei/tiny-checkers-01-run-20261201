# Tiny checkers engine

A deterministic 8x8 English draughts engine in one Python file. It uses bitboard move generation with compulsory captures and multi-jumps, iterative-deepening alpha-beta search, a transposition table, capture quiescence, and material plus piece-square evaluation. Search is bounded by fixed node budgets, never by a clock.

Run with `MAKEFUN_ENV_URL` set:

```sh
python3 -P -s main.py
```
