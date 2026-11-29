# AI-CSP-Project

A Python constraint-satisfaction project for exam timetabling. It models exams, time slots, venues, capacities and student-overlap constraints, then compares search strategies for producing valid schedules and visualising the search process.

## What the project does

- Represents an exam timetable as a constraint satisfaction problem (CSP).
- Schedules written and computer-based exams across defined time slots and venues.
- Enforces venue capacity, venue availability, computer-lab, written-venue and overlapping-exam constraints.
- Compares three approaches:
  - Standard recursive backtracking
  - MRV with the degree heuristic and forward checking
  - MRV with the degree heuristic, forward checking and least-constraining value (LCV)
- Tests smaller, shared-base, extended and over-constrained problem instances.
- Records search nodes and produces search-tree visualisations for the three strategies.

## Repository contents

| File | Purpose |
| --- | --- |
| `main.py` | CSP formulation, solver strategies, comparisons and output generation. |
| `visualizer.py` | Search-tree visualisation and tree-summary helpers. |
| `Timetable.txt` | Generated schedule from the main solver run. |
| `simple_search_tree.png` | Visualisation of standard backtracking. |
| `improved_search_tree.png` | Visualisation of MRV, degree heuristic and forward checking. |
| `lcv_search_tree.png` | Visualisation of the LCV-enhanced strategy. |
| `C-E report.docx` | Project report covering the CSP questions and analysis. |

## Example problem model

The shared base instance contains eight exams, five time slots and three venues: Hall A, Hall B and Lab 1. Computer-based exams are restricted to Lab 1, and the solver checks venue capacity and student-overlap constraints before accepting an assignment.

The included output reports a valid timetable generated in 36 search steps. The program also evaluates an over-constrained instance and reports when no valid schedule can be found.

## Requirements

- Python 3.9 or later
- pandas

Install the dependency with:

~~~bash
python -m pip install pandas
~~~

## Run the project

From the repository root:

~~~bash
python main.py
~~~

The program prints the generated timetable, compares the search strategies, analyses the over-constrained instance, and writes or refreshes `Timetable.txt` and the search-tree PNG files.

## Academic context

This repository contains the implementation and supporting outputs for a computer science artificial-intelligence CSP project focused on exam-timetable generation and search-strategy comparison.
