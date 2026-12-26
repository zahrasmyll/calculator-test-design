"""Replay CentCalc through a terminal pipe. No imports from calculator.py."""
import argparse
import subprocess
import sys
from itertools import zip_longest
from pathlib import Path

MODEL = Path(__file__).with_name("calculator.py")
# Each row specifies the public inputs, then the independently predicted lines.
# AC before and after each row is added by the runner.
CASES = {
    "TC-01": ("0.10 + 0.20 =", "0.10 0.10 0.20 0.30"),
    "TC-02": ("3 - 8 =", "3.00 3.00 8.00 -5.00"),
    "TC-03": ("-2.50 * 4 =", "-2.50 -2.50 4.00 -10.00"),
    "TC-04": ("1 / 0.01 =", "1.00 1.00 0.01 100.00"),
    "TC-05": ("1 / 0 =", "1.00 1.00 0.00 DIV_ZERO"),
    "TC-06": ("1 / -0.01 =", "1.00 1.00 -0.01 -100.00"),
    "TC-07": ("1 / 8 =", "1.00 1.00 8.00 0.13"),
    "TC-08": ("-1 / 8 =", "-1.00 -1.00 8.00 -0.13"),
    "TC-09": ("1 / 9 =", "1.00 1.00 9.00 0.11"),
    "TC-10": ("9999.98 + 0.01 =", "9999.98 9999.98 0.01 9999.99"),
    "TC-11": ("9999.98 + 0.02 =", "9999.98 9999.98 0.02 OVERFLOW"),
    "TC-12": ("1.2.3", "INPUT_ERROR"),
    "TC-13": ("9 / 0 = 7 AC 2 + 3 =",
              "9.00 9.00 0.00 DIV_ZERO DIV_ZERO 0.00 2.00 2.00 3.00 5.00"),
    "TC-14": ("12 + 9 CE 3 =", "12.00 12.00 9.00 0.00 3.00 15.00"),
    "TC-15": ("1 / 8 = * 100 =", "1.00 1.00 8.00 0.13 0.13 100.00 13.00"),
}
ORDER = "05 04 06 13 10 11 07 08 09 15 01 02 03 12 14".split()


def trial(commands, predictions, trace):
    tokens = ["AC", *commands.split(), "AC"]
    lines = [s.replace("_", " ") for s in predictions.split()]
    expected = ["0.00", *lines, "0.00"]
    result = subprocess.run([sys.executable, str(MODEL)], text=True,
                            input="\n".join(tokens) + "\n",
                            capture_output=True, timeout=10)
    actual = result.stdout.splitlines()
    if result.returncode or result.stderr:
        raise RuntimeError(result.stderr or f"model exit {result.returncode}")
    for key, want, got in zip_longest(tokens, expected, actual):
        if trace or want != got:
            flag = "OK" if want == got else "MISMATCH"
            print(f"  {key!s:>8}  {want!s:>12}  {got!s:>12}  {flag}")
    return actual, actual == expected and len(tokens) == len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=CASES)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    keys = [args.case] if args.case else ["TC-" + n for n in ORDER]
    if not args.case and (set(keys) != set(CASES) or len(keys) != len(CASES)):
        raise RuntimeError("Check the trial order")
    print("CentCalc 1.0 | Python", sys.version.split()[0])
    if args.trace:
        print("       KEY      EXPECTED        ACTUAL  CHECK")
    print("Smoke check")
    _, ready = trial("2 + 3 =", "2.00 2.00 3.00 5.00", args.trace)
    if not ready:
        print("Smoke failed. Cases blocked:", len(keys))
        return 2
    print("Smoke PASS (excluded from totals)")
    passed = trials = replies = 0
    for key in keys:
        repeats = 3 if key == "TC-05" else 1
        runs = []
        success = True
        for index in range(repeats):
            print(f"\n{key}   E-{key[-2:]}   trial {index + 1}/{repeats}")
            output, ok = trial(*CASES[key], args.trace)
            runs.append(output)
            success = success and ok
            replies += len(output)
            trials += 1
        if repeats > 1:
            identical = all(out == runs[0] for out in runs)
            print("Identical traces:", identical)
            success = success and identical
        print(key, "PASS" if success else "FAIL")
        passed += success
    print(f"\nCases {len(keys)} | Pass {passed} | Fail {len(keys) - passed}")
    print(f"Trials {trials} | Display replies {replies}")
    return int(passed != len(keys))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"Incomplete run: {exc}", file=sys.stderr)
        sys.exit(2)
