"""LogStream core - read_lines -> filter_errors -> extract_codes -> islice(20)."""
import os
import random
import sys
import tempfile
from itertools import islice


def make_log(p, n):
    """Write a sample log of n lines; every 10th line is an ERROR."""
    with open(p, "w") as f:
        for i in range(1, n + 1):
            if i % 10 == 0:
                f.write(f"2026-01-01 10:00:00 ERROR {random.choice(['E404', 'E500', 'E503'])} failed\n")
            else:
                f.write("2026-01-01 10:00:00 INFO ok\n")


def read_lines(p):
    """Yield one stripped line at a time."""
    with open(p, errors="ignore") as f:
        for x in f:
            yield x.strip()


def filter_errors(x):
    """Yield only lines containing the ERROR level."""
    for y in x:
        if " ERROR " in y:
            yield y


def extract_codes(x):
    """Yield the error code (4th word) of each line."""
    for y in x:
        z = y.split()
        if len(z) >= 4:
            yield z[3]


def first_20(p):
    """Run the pipeline and stop after 20 codes."""
    return list(islice(extract_codes(filter_errors(read_lines(p))), 20))


def memory_sizes():
    """Return the size in bytes of a list and a generator of 1,00,000 numbers."""
    a = [i for i in range(100000)]
    b = (i for i in range(100000))
    return {"list": sys.getsizeof(a), "generator": sys.getsizeof(b)}


def run_tests():
    """Run typical, boundary and invalid tests; return a list of results."""
    out = []
    with tempfile.TemporaryDirectory() as d:
        t, f, e, b = (os.path.join(d, n) for n in ("t.log", "f.log", "e.log", "b.log"))
        make_log(t, 1000)
        make_log(f, 50)
        open(e, "w").close()
        with open(b, "w") as x:
            x.write("2026-01-01 10:00:00 ERROR\n2026-01-01 10:00:00 ERROR E500 disk\n")
        cases = [
            ("Typical", "1000 lines, 100 errors", t),
            ("Boundary", "only 5 errors", f),
            ("Boundary", "empty file", e),
            ("Invalid", "error line with no code", b),
            ("Invalid", "file does not exist", os.path.join(d, "missing.log")),
        ]
        for kind, desc, p in cases:
            try:
                r = first_20(p)
                out.append({"type": kind, "input": desc, "output": r, "count": len(r)})
            except FileNotFoundError:
                out.append({"type": kind, "input": desc, "output": "file not found", "count": 0})
    return out


if __name__ == "__main__":
    random.seed(1)
    m = memory_sizes()
    print("List:", m["list"], "bytes | Generator:", m["generator"], "bytes\n")
    for r in run_tests():
        print(f"{r['type']:9}({r['input']}): {r['output']}")
