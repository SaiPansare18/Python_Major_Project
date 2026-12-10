"""LogStream - search a large log lazily: read_lines -> filter_errors -> extract_codes -> islice(20)."""
import random
import sys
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
    with open(p) as f:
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


def test(t, p):
    """Run one test and print its result."""
    try:
        print(f"{t}: {first_20(p)}")
    except FileNotFoundError:
        print(f"{t}: file not found")


if __name__ == "__main__":
    random.seed(1)

    a = [i for i in range(100000)]
    b = (i for i in range(100000))
    print("List:", sys.getsizeof(a), "bytes | Generator:", sys.getsizeof(b), "bytes\n")

    make_log("typical.log", 1000)
    make_log("few.log", 50)
    open("empty.log", "w").close()
    with open("bad.log", "w") as f:
        f.write("2026-01-01 10:00:00 ERROR\n2026-01-01 10:00:00 ERROR E500 disk\n")

    test("Typical  (100 errors)  ", "typical.log")
    test("Boundary (5 errors)    ", "few.log")
    test("Boundary (empty file)  ", "empty.log")
    test("Invalid  (bad line)    ", "bad.log")
    test("Invalid  (missing file)", "missing.log")