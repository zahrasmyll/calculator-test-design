# CentCalc 1.0

A black-box experiment on a two-decimal calculator. Change just the divisor and observe the display one cent either side of zero.

| Case | Calculation | Observed display |
| --- | --- | --- |
| TC-06 | 1 / -0.01 | `-100.00` |
| TC-05 | 1 / 0 | `DIV ZERO` |
| TC-04 | 1 / 0.01 | `100.00` |

[Inspect the recorded run](test_results.txt) · [Open the cases and runner](test_calculator.py) · [View the model](calculator.py)

## Reproduce the results

Download the ZIP, extract it, and open a terminal in the folder containing both Python files. Python 3.12 and its standard library are sufficient.

```sh
python test_calculator.py
```

| Goal | Command |
| --- | --- |
| Inspect every command and display | `python test_calculator.py --trace` |
| Repeat division by zero three times | `python test_calculator.py TC-05 --trace` |
| Check the effect of rounding on a second operation | `python test_calculator.py TC-15 --trace` |
| Enter your own calculations | `python calculator.py` |

Use `python3` if that is the interpreter name on your system. The recorded session used Python 3.12.16. All 15 cases passed in 17 trials with 110 display replies. A separate six-line smoke check passed.

## How to interpret a trace

Each row shows a key or completed numeric input, the prediction, the actual reply and the comparison. Predictions are literal values in the runner. It launches a fresh calculator process and checks only its public input and output. Each trial starts and ends with AC. An extra or missing line fails the comparison. The two additional TC-05 trials test repeatability and count toward the trial total only.

Exit codes are 0 for success, 1 for a display mismatch and 2 for a blocked or incomplete run or invalid command-line arguments.

## Manual example

Run `python calculator.py`. The calculator waits for one complete number or key per line. Enter the following lines individually.

```text
AC
1
/
8
=
*
100
=
AC
```

The first equals sign displays 0.13 because 0.125 rounds away from zero at the tie. Multiplication uses that displayed value, so the second equals sign displays 13.00. A model retaining a hidden fraction would give 12.50. Press Ctrl+Z then Enter on Windows, or Ctrl+D on Unix, to finish.

## Coverage map

| Rule | Cases | What is observed |
| --- | --- | --- |
| REQ-01 | TC-01, TC-02, TC-03 | Decimal addition, subtraction below zero and signed multiplication |
| REQ-02 | TC-04, TC-06 | Nonzero divisors on either side of zero |
| REQ-03 | TC-05, TC-13 | Zero divisor |
| REQ-04 | TC-07, TC-08, TC-09, TC-15 | Positive and negative ties, a repeating quotient and the displayed intermediate value |
| REQ-05 | TC-10, TC-11 | Largest permitted positive answer and first overflow |
| REQ-06 | TC-12 | Duplicate decimal point |
| REQ-07 | TC-13 | Error lock, AC and independent recovery |
| REQ-08 | TC-14 | CE changes the second operand while preserving the operator |
| REQ-09 | TC-15 | The displayed result becomes the next left operand |

CentCalc is a representative console model. It has no expression parser, memory keys, percentages, scientific operations or physical keypad. The results apply to this model and the listed inputs.
