"""LogStream - search a large log lazily: read_lines -> filter_errors -> extract_codes -> islice(20).

Usage: python3 logstream.py <logfile>
"""
import sys
from itertools import islice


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


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 logstream.py <logfile>")
        sys.exit(1)
    m = memory_sizes()
    print("Python", sys.version.split()[0])
    print("List:", m["list"], "bytes | Generator:", m["generator"], "bytes")
    try:
        r = first_20(sys.argv[1])
    except FileNotFoundError:
        print("file not found")
        sys.exit(1)
    except OSError:
        print("cannot read this path as a file")
        sys.exit(1)
    print(f"{len(r)} codes: {r}")