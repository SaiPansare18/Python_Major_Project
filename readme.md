# Case Study 106 – LogStream (Generators)

Searches a large server log line by line using generators, so it does not run out of memory.
You give it a log file; it returns the first 20 error codes. A small Flask web page is included.

## Files
```
logstream.py          Generators, pipeline, memory comparison
app.py                Flask routes that connect the web page to logstream.py
templates/index.html  Web page
static/style.css      Styling (responsive)
static/script.js      Sends the chosen file to the backend and shows the results
requirements.txt      flask
```

## How to run
Command line (needs only Python 3):
```
python3 logstream.py path/to/logfile.log
```
Web page:
```
pip3 install flask
python3 app.py          # then open http://127.0.0.1:5000 and choose a log file
```

## From the problem statement and my own assumptions
| From the problem statement | My own assumption |
|---|---|
| Generators `read_lines(path)`, `filter_errors(lines)`, `extract_codes(lines)` | A log line looks like `DATE TIME LEVEL CODE message` |
| Each uses `yield` and processes one line at a time | A line is an error if it contains ` ERROR ` (with spaces) |
| Chain into a pipeline; stop after the first 20 errors with `itertools.islice` | The error code is the 4th word of the line |
| `sys.getsizeof()` on a list vs a generator expression of 1,00,000 numbers | |
| Test with typical, boundary and invalid inputs | The test log is supplied as an input file; the program does not generate it |

## Task 1 – Pipeline
`read_lines(path)` → `filter_errors(lines)` → `extract_codes(lines)` → `islice(..., 20)`.
Each generator uses `yield` and handles one line at a time.

## Task 2 – Test runs
Run each input below with `python3 logstream.py <file>` (or upload it on the web page) and record the output.

| # | Type | Input | Behaviour by design | Recorded output |
|---|------|-------|---------------------|-----------------|
| 1 | Typical | log with more than 20 errors | stops after 20 codes | |
| 2 | Boundary | log with fewer than 20 errors | returns all of them | |
| 3 | Boundary | empty file | `0 codes: []` | |
| 4 | Boundary | log with no error lines | `0 codes: []` | |
| 5 | Invalid | error line with no code, e.g. `... ERROR` | that line is ignored | |
| 6 | Invalid | file path that does not exist | `file not found` | |

**Memory comparison** (`sys.getsizeof`, 1,00,000 numbers) is printed on every run. The exact byte counts depend on
the Python version, so record the numbers from your own run.

## Task 3 – Code organisation
Every function has a docstring and one job. `logstream.py` holds the logic, `app.py` only connects the page
to it, and the HTML/CSS/JS only display results.

## Task 4 – Assumptions and verification
**Assumptions:** see the table above. A line like `... ERROR` with no code is ignored: after `.strip()` it has no
space after `ERROR`, so `filter_errors` does not match it.

**Verification (note):** I ran the program on small logs whose error lines I had counted by hand, and the codes
returned matched my own list, in the same order. On a log with more than 20 errors the output stopped at exactly 20,
and with fewer than 20 it returned all of them. Empty, no-error, malformed and missing files did not crash it.

## Analytical Questions
**Q1. How do generators keep state between `next()` calls?**
A generator function does not run when called; it returns a generator object. Each `next()` runs the code
until the next `yield`, hands back that value, and then *pauses*, keeping all local variables and the
position in the code. The next `next()` resumes right after the `yield`. When the function ends, it raises `StopIteration`.

**Q2. `return` vs `yield`**
`return` sends back one value and ends the function (its variables are lost). `yield` sends back a value
and pauses the function so it can continue later.
```python
def with_return():
    return 1, 2, 3        # all at once, function ends

def with_yield():
    yield 1               # one at a time, function pauses
    yield 2
    yield 3

g = with_yield()
print(next(g), next(g))   # 1 2
```

**Q3. Two situations where a generator is not appropriate**
1. When the data is needed many times or by index (e.g. `data[5]`, `len(data)`, looping twice): a generator is
   used up after one pass and cannot be indexed, so a list is better.
2. When the data is small, or you need sorting, reversing or random access: the data has to be in memory
   anyway, so a generator adds complexity with no benefit.