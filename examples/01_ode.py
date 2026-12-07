"""AnkiRune example: solve an initial value problem in nine interactions."""

from ankirune import card, deck

ode = (
    card(r"""
        Solve the initial value problem:
        \[y''-5y'+6y=0\]
        \[y(0)=4,\quad y'(0)=10\]
    """)
    .ask("How is this ODE classified?",
         "Second-order linear homogeneous",
         "Second-order linear nonhomogeneous",
         "Second-order nonlinear")
    .reveal("Second-order linear homogeneous ODE with constant coefficients.")

    .ask("Which solution method applies?",
         "Characteristic equation",
         "Separation of variables",
         "First-order integrating factor")
    .reveal("Method: characteristic equation.")

    .ask("How do we construct the characteristic equation?",
         r"Substitute \(y=e^{rx}\) and divide out the exponential",
         "Integrate each term",
         "Differentiate each coefficient")
    .reveal(r"\[r^2-5r+6=0\]")

    .ask("How do we obtain the characteristic roots?",
         "Factoring or quadratic formula",
         "Partial fraction decomposition",
         "Gaussian elimination")
    .reveal(r"\[r_1=2,\quad r_2=3\]")

    .ask("What type of roots do we have?",
         "Distinct real roots",
         "Repeated real roots",
         "Complex conjugate roots")
    .reveal("Distinct real roots.")

    .ask("Which solution structure applies?",
         r"\(C_1e^{r_1x}+C_2e^{r_2x}\)",
         r"\((C_1+C_2x)e^{r_1x}\)",
         r"\(e^{ax}(C_1\cos bx+C_2\sin bx)\)")
    .reveal(r"\[y=C_1e^{2x}+C_2e^{3x}\]")

    .ask("How do we apply the initial conditions?",
         "Substitute them into the solution and its derivative",
         "Substitute them into the characteristic equation",
         "Integrate the general solution")
    .reveal(r"""
        \[y'=2C_1e^{2x}+3C_2e^{3x}\]
        \[\begin{cases}
            C_1+C_2=4\\
            2C_1+3C_2=10
        \end{cases}\]
    """)

    .ask("How do we obtain the constants?",
         "Solve the linear system",
         "Find the characteristic roots again",
         "Integrate the characteristic polynomial")
    .reveal(r"\[C_1=2,\quad C_2=2\]")

    .ask("What is the final step?",
         "Substitute the constants into the general solution",
         "Differentiate the general solution again",
         "Find a nonzero particular solution for a forcing term")
    .reveal(r"\[\boxed{y=2e^{2x}+2e^{3x}}\]")
)

if __name__ == "__main__":
    deck("ENGR 213::ODE Example").add(ode).export("01_ode.apkg")
