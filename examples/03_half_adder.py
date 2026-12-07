"""AnkiRune example: construct a half-adder with progressively revealed SVG."""

from ankirune import card, deck, svg


def half_adder_diagram(sum_gate=False, carry_gate=False):
    """Return a complete SVG snapshot; the DSL replaces the prior snapshot."""
    xor = """
        <path d="M112 28 Q156 28 184 52 Q156 76 112 76
                 Q132 52 112 28 Z"/>
        <path d="M102 28 Q122 52 102 76"/>
    """
    and_gate = """
        <path d="M112 112 H160 A24 24 0 0 1 160 160 H112 Z"/>
    """
    unknown = """
        <rect x="110" y="28" width="74" height="48"
              stroke-dasharray="4 3"/>
        <text x="147" y="57" text-anchor="middle" font-size="18"
              fill="currentColor" stroke="none">?</text>
    """
    unknown_carry = f'<g transform="translate(0 84)">{unknown}</g>'
    carry_input_x = 112 if carry_gate else 110
    return svg(f"""
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 180"
             role="img" aria-label="Half-adder construction diagram">
            <g stroke="currentColor" stroke-width="2" fill="none"
               stroke-linecap="round" stroke-linejoin="round">
                <!-- Crossings without a junction dot are not connected. -->
                <path d="M25 40 H110 M25 64 H110"/>
                <path d="M48 40 V124 H{carry_input_x}"/>
                <path d="M72 64 V148 H{carry_input_x}"/>
                <circle cx="48" cy="40" r="3" fill="currentColor"/>
                <circle cx="72" cy="64" r="3" fill="currentColor"/>
                {xor if sum_gate else unknown}
                {and_gate if carry_gate else unknown_carry}
                <path d="M184 52 H230 M184 136 H230"/>
            </g>
            <g fill="currentColor" font-size="14" text-anchor="middle">
                <text x="15" y="44">A</text>
                <text x="15" y="68">B</text>
                <text x="250" y="56">S</text>
                <text x="250" y="140">C</text>
            </g>
        </svg>
    """)


half_adder = (
    card("Construct a half-adder with inputs A and B, sum S and carry C.")
    .reveal(half_adder_diagram(), key="circuit")

    .ask("When should the sum output be high?",
         "Exactly one input is high",
         "Both inputs are high",
         "At least one input is high")
    .reveal("Sum is high when exactly one input is high.")

    .ask("Which gate implements the sum?",
         "XOR", "AND", "OR", "NOR")
    .reveal(r"\[S=A\oplus B\]")
    .reveal(half_adder_diagram(sum_gate=True), key="circuit")

    .ask("When should the carry output be high?",
         "Both inputs are high",
         "Exactly one input is high",
         "At least one input is high")
    .reveal("Carry is high when both inputs are high.")

    .ask("Which gate implements the carry?",
         "AND", "XOR", "OR", "NOR")
    .reveal(r"\[C=AB\]")
    .reveal(half_adder_diagram(sum_gate=True, carry_gate=True), key="circuit")

    .ask("Why is this circuit called a half-adder?",
         "It does not accept a carry input",
         "It only produces a carry output",
         "It only adds half of each input")
    .explain("A full-adder also accepts a carry input from a less significant bit.")
)

if __name__ == "__main__":
    deck("COEN 212::Half-Adder Example").add(half_adder).export("03_half_adder.apkg")
