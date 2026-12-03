# Online Bookstore Testing Project

This project tests the pricing and order workflows of an online bookstore using Python 3.12, pytest, and pytest-cov.

The original implementation was preserved in Git before changes were made. The project requirements, rather than the original implementation, were used to design the expanded tests.

## Setup and test commands

Open a PowerShell terminal in the directory containing requirements.txt and run:

py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

The final normal test suite has 43 passing tests. The coverage command writes coverage.xml and displays statement and branch coverage.

## Project files

- bookstore/pricing.py: discount rates, shipping fees, and order totals.
- bookstore/orders.py: inventory and order lifecycle.
- tests/: starter and expanded pytest suites.
- .github/workflows/tests.yml: runs tests and coverage on GitHub Actions for pushes and pull requests.
- evidence/: test outputs, coverage XML files, mutation log, and flaky test investigation.
- report_notes.md: working notes for the final English report.

## Testing work

The expanded tests cover equivalence partitions, boundary values, discount and shipping decision tables, order state transitions, and invalid inputs. The tests revealed defects in the premium discount threshold, exact-stock ordering, and cancellation of shipped orders. Each production defect was corrected in a separate Git commit.

The corrected implementation passes all 43 tests. Final statement coverage and branch coverage are both 100%.

Eight controlled, single-change mutants were tested against the starter and expanded suites. The starter suite killed 0 of 8 mutants. The expanded suite initially killed 7 of 8; an additional cancellation test killed the surviving mutant, producing a final mutation score of 8 of 8 (100%). Details are recorded in evidence/mutation_log.md.

## Continuous integration

GitHub Actions runs the test suite with statement and branch coverage. Three workflow runs demonstrate a passing build, a failing build caused by a temporary pricing fault, and a passing build after that fault was reverted. The generated coverage.xml file is uploaded as a workflow artifact.

## Flaky test demonstration

evidence/flaky_demo.py is a separate demonstration and is not collected by the normal test suite. Its initial version randomly selected the coupon value, so repeated runs produced different outcomes. After the coupon value was fixed, all 10 repeated runs passed.

Results are saved in evidence/flaky_before_runs.txt and evidence/flaky_after_runs.txt. To run the demonstration explicitly:

.\.venv\Scripts\python.exe -m pytest evidence/flaky_demo.py -q

## Repository

https://github.com/zahrasmyll/software-testing-bookstore