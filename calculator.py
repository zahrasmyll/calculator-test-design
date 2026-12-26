"""CentCalc 1.0: one complete entry or one calculator key per line."""
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

LIMIT = Decimal("9999.99")
CENT = Decimal("0.01")
NUMBER = re.compile(r"-?[0-9]+(?:\.[0-9]{1,2})?")


def calculate(left, op, right):
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    return left / right


def display():
    value = Decimal(0)
    left = op = error = None
    ready = False
    for line in sys.stdin:
        key = line.strip()
        if key == "AC":
            value, left, op, error, ready = Decimal(0), None, None, None, False
        elif error:
            pass  # Only AC releases an error display.
        elif key == "CE":
            value, ready = Decimal(0), False
        elif NUMBER.fullmatch(key) and abs(Decimal(key)) <= LIMIT:
            value, ready = Decimal(key), True
        elif key in {"+", "-", "*", "/"} and ready and op is None:
            left, op, ready = value, key, False
        elif key == "=" and op is not None and ready:
            if op == "/" and value == 0:
                error = "DIV ZERO"
            else:
                raw = calculate(left, op, value)
                value = raw.quantize(CENT, rounding=ROUND_HALF_UP)
                if abs(value) > LIMIT:
                    error = "OVERFLOW"
                left, op, ready = None, None, True
        else:
            error = "INPUT ERROR"
        print(error or format(value or Decimal(0), ".2f"), flush=True)


if __name__ == "__main__":
    display()
