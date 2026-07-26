# ta_people_matcher

This is my submission for TechAbout's Python Developer assessment — "Applicant/Employee Matching Audit." The goal: TechAbout is moving HR data into ERPNext, and needs a tool that safely links old job applicants to existing employee records, even when the data is messy (missing CNICs, inconsistent phone formats, duplicate emails, etc.) — without ever guessing when it's not sure.

## Time taken

Roughly 6-8 hours, spread across a few sessions. I'm early-career and this was as much a learning exercise as a submission, so I took longer than the 4-5 hour timebox to make sure I actually understood every part of what I built rather than rushing it.

## About this project

The brief allowed either a CLI or a small FastAPI app. I went with a CLI, since it was simpler to build well and test thoroughly within the timebox, rather than adding API scaffolding that wasn't strictly needed.

## Setup

Requires Python 3.9 or newer. The tool itself has no external dependencies — only pytest is needed if you want to run the test suite.

Unzip the folder and open it in your terminal.

## Running it

python -m ta_people_matcher.cli --applicants sample_data/applicants.csv --employees sample_data/employees.csv --out output

This reads both CSV files and writes four files into an output folder: matches.csv, unmatched_applicants.csv, conflicts.csv, and summary.json.

## Running the tests

python -m pip install pytest
python -m pytest tests/ -v

There are 12 tests, covering every edge case the brief called out specifically:
- CNIC formatting (dashes, spaces, wrong length)
- Duplicate email across two employee records (conflict handling)
- Missing CNIC, falling back to email
- Phone number variants (+92, 0-prefix, no prefix) all normalizing to the same value
- No matching identifier at all (unmatched case)
- A full batch run across multiple applicants at once

## How the matching works

Matching happens in priority order, and stops at the first tier that finds a result:

1. CNIC (exact match) — the strongest proof available, since a government ID number is about as close to unique as this data gets. Marked high confidence.
2. Email (exact match) — also high confidence, since people generally don't share personal email addresses.
3. Phone (exact match, normalized) — medium confidence. Phone numbers are less reliable than CNIC or email, since they get reassigned or shared within families more often.
4. Name similarity (fuzzy match) — used only as a last resort, when nothing else matched. Always marked low confidence, with a note that it needs human review. The similarity threshold is set high (0.86) on purpose, to keep this tier cautious rather than aggressive.

## How conflicts are handled

If any tier finds more than one possible employee for a single applicant, the tool never picks one automatically — it's written to conflicts.csv instead, with the candidate employee IDs and a reason, so a human can resolve it. My sample data includes a real example of this: two employee records accidentally share the same email address, which the tool correctly flags rather than guessing which one is right.

## A mistake I made and fixed (practical judgment / false positives)

This is the one I'd actually bring up if asked about a non-obvious decision, and it's directly about avoiding false positives. When I first wrote the name-cleaning function, I stripped out "Muhammad" and "Mohammad" from names, treating them like honorific titles (similar to "Mr." or "Dr."). That was a mistake, and I only caught it by actually running the tool against my own sample data: an applicant named "Bilal Muhammad" matched an employee named "Muhammad Bilal" at a perfect 100% similarity. But that match was fake — both names had been reduced down to just "bilal" after "muhammad" was stripped out, and since that's a genuine first or middle name for a large share of people in Pakistan, removing it deleted the one piece of the name that actually tells two different people apart. That's a real false-positive risk, and it's exactly the kind of thing this tool is supposed to prevent.

I fixed it so the function only strips genuine honorifics (Mr, Mrs, Ms, Miss, Dr), reran the full test suite, and confirmed the same case now correctly falls to "unmatched" instead of a risky low-confidence guess.

## What I'd improve with more time

- Flag duplicate employee records as their own separate report, not just as a side effect of an applicant conflict
- Use a proper name-similarity library instead of Python's built-in difflib, for more reliable fuzzy matching
- Factor in city as a secondary signal for the fuzzy name tier, to reduce false positives between people with similar names
- Add validation for missing or incorrectly named CSV columns, instead of assuming the input files are always formatted exactly as specified

