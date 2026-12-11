# Case Study 106 – LogStream (Generators)

A small web application that searches a server log line by line using Python generators, and shows why this
uses far less memory than loading the whole file into a list.

## Project structure
```
app.py              Flask backend (routes)
logstream.py        Generators, pipeline, memory comparison, tests
templates/index.html  Web page
static/style.css      Responsive styling (works on phone and desktop)
static/script.js      Calls the backend and shows the results
requirements.txt      Only dependency: flask
output.txt            Recorded output of the command-line run
```

## How to run
```
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 in a browser. To run only the command-line version: `python logstream.py`.

## How the web app works
| Page section | Route in `app.py` | What it does |
|---|---|---|
| 1. Search a log | `POST /api/search` | Runs the pipeline on an uploaded file, or on a generated sample log |
| 2. Memory comparison | `GET /api/memory` | Returns `sys.getsizeof` of a list and a generator of 1,00,000 numbers |
| 3. Test runs | `GET /api/tests` | Runs the typical, boundary and invalid tests |

The backend validates input: a non-numeric or out-of-range line count returns a clear error, uploads over 50 MB are
rejected, and the page shows file contents as plain text only (never as HTML).

## Task 1 – Pipeline
`read_lines(path)` → `filter_errors(lines)` → `extract_codes(lines)` → `islice(..., 20)`.
Each generator uses `yield` and handles one line at a time. `make_log()` creates the test log.

## Task 2 – Test runs (real output)
| # | Type | Input | Output |
|---|------|-------|--------|
| 1 | Typical | 1000 lines, 100 errors | 20 codes (stops after 20): `['E404','E503','E404','E500','E404','E500','E500','E500','E503','E500','E404','E404','E500','E404','E500','E500','E503','E404','E503','E500']` |
| 2 | Boundary | only 5 errors | 5 codes: `['E503','E404','E500','E404','E500']` |
| 3 | Boundary | empty file | `[]` |
| 4 | Invalid | error line with no code + one good line | `['E500']` (bad line ignored) |
| 5 | Invalid | file does not exist | `file not found` (caught with try/except) |

**Memory comparison (`sys.getsizeof`, 1,00,000 numbers):**
List = 800,984 bytes, generator expression = 192 bytes.

## Task 3 – Code organisation
Each function has a docstring and one job. `logstream.py` holds the logic (create log, read lines, filter errors,
extract codes, run the pipeline, memory sizes, tests). `app.py` only connects the web page to that logic, and the
HTML/CSS/JS only display results.

## Task 4 – Assumptions and verification
**Assumptions:** each log line looks like `DATE TIME LEVEL CODE message`; an error line contains
the word `ERROR`; the error code is the 4th word; a line like `... ERROR` with no code is not usable
and is skipped (it is dropped by `filter_errors` because, after `.strip()`, it has no space after ERROR).

**Verification:** the sample log puts an ERROR on every 10th line, so the expected number of errors is known
in advance (100 for 1000 lines, 5 for 50 lines) and the output counts matched. I also checked that the pipeline
returns at most 20 codes, that the empty/missing/malformed files do not crash it, and that the codes shown are
valid ones (E404, E500, E503) used to create the log.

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
2. When the data is small, or you need operations such as sorting, reversing or random access: the whole data
   must be in memory anyway, so a generator adds complexity with no benefit.
