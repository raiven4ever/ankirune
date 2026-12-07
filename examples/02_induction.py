"""AnkiRune example: construct a mathematical induction proof."""

from ankirune import card, deck

induction = (
    card(r"""
        Prove by mathematical induction that
        \[\sum_{i=1}^{n}i=\frac{n(n+1)}{2}\]
        for every integer \(n\geq1\).
        Let \(P(n)\) denote this proposition.
    """)
    .ask("What must we establish first?",
         r"\(P(1)\)", r"\(P(k)\)", r"\(P(k+1)\)")
    .reveal(r"\[1=\frac{1(1+1)}{2}=1\]")
    .reveal("Base case established.")

    .ask("What is our inductive hypothesis for an arbitrary integer k >= 1?",
         r"\(\sum_{i=1}^{k}i=\frac{k(k+1)}{2}\)",
         r"\(\sum_{i=1}^{k+1}i=\frac{(k+1)(k+2)}{2}\)",
         r"\(\sum_{i=1}^{k}i=k^2\)")
    .reveal(r"Assume for an arbitrary integer \(k\geq1\) that \[\sum_{i=1}^{k}i=\frac{k(k+1)}{2}.\]")

    .ask("What must we prove next?",
         r"\(\sum_{i=1}^{k+1}i=\frac{(k+1)(k+2)}{2}\)",
         r"\(\sum_{i=1}^{k-1}i=\frac{k(k-1)}{2}\)",
         r"\(\sum_{i=1}^{k+1}i=\frac{k(k+1)}{2}\)")
    .reveal(r"Goal: \[\sum_{i=1}^{k+1}i=\frac{(k+1)(k+2)}{2}\]")

    .ask("How can we expose the sum in the inductive hypothesis?",
         "Separate the final term from the sum",
         "Remove the first term from the sum",
         "Multiply the entire sum by k")
    .reveal(r"\[\sum_{i=1}^{k+1}i=\sum_{i=1}^{k}i+(k+1)\]", key="derivation")

    .ask("What should we substitute for the sum up to k?",
         "The inductive hypothesis",
         "The desired conclusion",
         "The base case")
    .reveal(r"""
        \[\begin{aligned}
        \sum_{i=1}^{k+1}i
        &=\sum_{i=1}^{k}i+(k+1)\\
        &=\frac{k(k+1)}{2}+(k+1)
        \end{aligned}\]
    """, key="derivation")

    .ask("How do we simplify the expression to reach our goal?",
         r"Factor out \(k+1\) and combine the terms",
         "Expand all terms and differentiate",
         r"Cancel \(k+1\) from the sum")
    .reveal(r"""
        \[\begin{aligned}
        \sum_{i=1}^{k+1}i
        &=\sum_{i=1}^{k}i+(k+1)\\
        &=\frac{k(k+1)}{2}+(k+1)\\
        &=(k+1)\left(\frac{k}{2}+1\right)\\
        &=\frac{(k+1)(k+2)}{2}
        \end{aligned}\]
    """, key="derivation")

    .ask("What implication have we established in the inductive step?",
         r"\(P(k)\implies P(k+1)\)",
         r"\(P(k+1)\implies P(k)\)",
         r"\(P(k)\implies P(k+2)\)")
    .reveal(r"Inductive step established: \(P(k)\implies P(k+1)\) for every integer \(k\geq1\).")

    .ask("What justifies the final conclusion?",
         "Principle of mathematical induction",
         "Proof by contradiction",
         "Law of excluded middle")
    .reveal(r"Therefore the proposition holds for every integer \(n\geq1\).")
)

if __name__ == "__main__":
    deck("COEN 231::Induction Example").add(induction).export("02_induction.apkg")
