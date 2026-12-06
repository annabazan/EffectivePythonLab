
#!/usr/bin/env python3

import argparse
import math


def f(x, expression):
    """Oblicza wartość funkcji."""
    return eval(expression, {"__builtins__": {}}, {
        "x": x,
        "math": math
    })


def derivative(x, expression, h):
    """Oblicza pochodną metodą różnicy centralnej."""
    return (f(x + h, expression) - f(x - h, expression)) / (2 * h)


def newton(expression, x0, h, iterations, accuracy):
    """Metoda Newtona znajdowania miejsca zerowego."""

    x = x0

    for i in range(iterations):
        fx = f(x, expression)
        dfx = derivative(x, expression, h)

        if abs(fx) < accuracy:
            print(f"Znaleziono miejsce zerowe: x = {x}")
            return

        if abs(dfx) < 1e-14:
            print("Pochodna jest zbyt bliska zeru.")
            return

        x_new = x - fx / dfx

        print(f"Iteracja {i + 1}: x = {x_new}")

        if abs(x_new - x) < accuracy:
            print(f"\nMiejsce zerowe: x = {x_new}")
            return

        x = x_new

    print(f"\nOsiągnięto limit iteracji. Wynik: x = {x}")


def main():
    parser = argparse.ArgumentParser(
        description="Znajdowanie miejsc zerowych metodą Newtona."
    )

    parser.add_argument(
        "function",
        help="Funkcja matematyczna, np. 'x**2+x-2'"
    )

    parser.add_argument(
        "-s", "--start",
        type=float,
        default=1.0,
        help="Punkt startowy (domyślnie: 1.0)"
    )

    parser.add_argument(
        "-hstep", "--step",
        type=float,
        default=0.00001,
        help="Wielkość kroku pochodnej (domyślnie: 0.00001)"
    )

    parser.add_argument(
        "-n", "--iterations",
        type=int,
        default=100,
        help="Maksymalna liczba iteracji (domyślnie: 100)"
    )

    parser.add_argument(
        "-a", "--accuracy",
        type=float,
        default=0.00001,
        help="Dokładność obliczeń (domyślnie: 0.00001)"
    )

    args = parser.parse_args()

    if args.step <= 0 or args.accuracy <= 0 or args.iterations <= 0:
        parser.error("Krok, dokładność i liczba iteracji muszą być dodatnie.")

    newton(
        args.function,
        args.start,
        args.step,
        args.iterations,
        args.accuracy
    )


if __name__ == "__main__":
    main()
