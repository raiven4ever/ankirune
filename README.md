# Ankirune

Ankirune is a Python DSL in development for authoring direct-recall, multiple-choice, and stateful procedural flashcards and exporting them as Anki decks.

## Examples

These scripts demonstrate the planned authoring API. Running them requires the card constructors and deck exporter, which are still in development.

1. [Solve an initial value problem](examples/01_ode.py) in nine interactions.
2. [Construct a proof by induction](examples/02_induction.py).
3. [Build a half-adder](examples/03_half_adder.py) with progressively revealed SVG diagrams.

## Development setup

From the repository root on Windows, create a virtual environment and install the package in editable mode.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .
```

The Python package lives in `src/ankirune/`. The local interface specification lives in `docs/flashcard-dsl-syntax.md` and is excluded from version control.
