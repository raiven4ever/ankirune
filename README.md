# Ankirune

Ankirune is a Python DSL for authoring direct-recall, multiple-choice, and stateful procedural flashcards and exporting them as Anki decks.

## Install from GitHub

With Python 3.10 or newer and Git installed, run these commands in your Python environment to install Ankirune and verify the import.

```sh
python -m pip install "git+https://github.com/raiven4ever/ankirune.git"
python -c "import ankirune; print(ankirune.__file__)"
```

## Examples

From a checkout with Ankirune installed, run any example as a Python script. For example, `python examples/01_ode.py` writes `01_ode.apkg` in the working directory. Import that file into Anki to review it.

1. [Solve an initial value problem](examples/01_ode.py) in nine interactions.
2. [Construct a proof by induction](examples/02_induction.py).
3. [Build a half-adder](examples/03_half_adder.py) with progressively revealed SVG diagrams.

## Author a deck

```python
from ankirune import card, deck, mcq, package, recall

logic = deck("Engineering::Logic").add(
    recall("What does XOR stand for?", "Exclusive OR"),
    mcq("Which gate is high only when both inputs are high?", "AND", "OR", "XOR"),
)
proofs = deck("Mathematics::Proofs").add(
    card("Prove a statement P(n) for every positive integer by induction.")
    .ask("What comes first?", "Prove P(1)", "Assume P(1)")
    .reveal("P(1) has been established.", key="base")
    .ask("What must the induction step establish?", r"\(P(k)\implies P(k+1)\)", "P(k) alone")
    .explain("The implication carries the result from each integer to its successor.")
)
package(logic, proofs).export("engineering.apkg")
```

The first authored choice is correct. During review the choices are shuffled. A procedural card keeps the original problem visible, accepts one response per step, and applies the authored updates even after a mistake. Use `.reveal()` before the first question for initial givens. Reuse a key to replace an entry, `.remove(key)` to remove it, or `.clear()` to clear the working state.

Strings support plain text and native MathJax delimiters (`\(...\)` and `\[...\]`). Combine blocks in a tuple. Use `svg()` for inline diagrams, `html()` for trusted markup, and `image()` or `svg_file()` for local media. Relative asset paths resolve against the working directory when the helper is called. Export embeds the referenced files. Supply self-contained SVG and HTML for offline use.

For Mermaid diagrams, install the optional renderer with `python -m pip install -e ".[mermaid]"` from the checkout. Wrap the diagram source in `mermaid()`. Export compiles it to SVG and includes the result in the package.

## Review and re-import

Finish a procedure on the question side, then use Anki's **Show Answer** to rate it. A missed first attempt suggests **Again**. A fully correct review suggests **Easy** at up to five seconds per interaction, **Good** at up to fifteen, and **Hard** above that. The timer excludes feedback and detectable background time. If timing is unavailable, a fully correct review suggests **Good**. Change the cutoffs with `deck("Course").rating_times(easy=4, good=12)`. For direct recall, reveal the answer and report whether you recalled it. Anki's native controls always let you choose the final rating.

Re-exporting keeps note identities stable for the same deck name, card kind, and rendered opening prompt. Repeated identical prompts of the same kind are distinguished by their order within that group. Changing an answer or a later step preserves the identity. Renaming the deck or editing the opening prompt creates a new one.

## Development setup

To work on the library or its examples, clone the repository and install it in editable mode. In Windows PowerShell, run the following commands.

```powershell
git clone https://github.com/raiven4ever/ankirune.git
cd ankirune
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .
```

The Python package lives in `src/ankirune/`. Run `python -m unittest discover -s tests -v` with the installed environment to check the exporter and all three examples. Install the Mermaid extra to include its rendering test.
