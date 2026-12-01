# Daily Expense Tracker & Analyzer

A Python project that helps students record daily expenses, classify them, and see where their money goes. 

**Author:** Bhaavya Sharma
**Course:** Programming for Problem Solving Using Python

## Features

- Add expenses with category, amount and date
- Classify each expense as **Low** (under 500), **Medium** (under 1000) or **High** (1000 and above)
- Filter expenses above a chosen threshold
- Summary: total expense, average expense and category-wise totals
- Daily expense report (grouped by date)
- Formatted report (title-case categories, DD/MM/YYYY dates)
- Step-by-step trace report
- Menu commands: `ADD`, `VIEW`, `SUMMARY`, `EXIT`
- Desktop UI with colour-coded table, filter, bar chart, CSV export and auto-save

## Versions

| Version | File | How to run |
|---|---|---|
| Terminal menu | `main.py` | `python main.py` |
| Desktop UI (Tkinter) | `expense_tracker_ui.py` | `python expense_tracker_ui.py` |
| Google Colab | `daily_expense_tracker.ipynb` | Upload to colab.research.google.com and run the cells |

## Requirements

- Python 3.8 or higher
- No external libraries for the terminal and Tkinter versions (Tkinter comes with Python)
- The Colab version uses `ipywidgets`, `pandas` and `matplotlib`, which Colab already has

## Project structure

```
daily-expense-tracker/
├── expense_tracker/      # core functions (display, analysis, reports, menu)
├── tests/                # unit tests
├── main.py               # terminal version
├── expense_tracker_ui.py # Tkinter desktop app
├── daily_expense_tracker.ipynb  # Colab notebook
└── README.md
```

## Usage example (terminal)

```
ADD food 250 2026-01-05
ADD travel 1200 2026-01-05
SUMMARY
```

Output:

```
Expense Summary
Total Expense: 1450.00
Average Expense: 725.00
Category Summary
food 250.00
travel 1200.00
```

## Run the tests

```bash
python -m unittest discover tests
```

## What I learned

Functions, lists and dictionaries, string formatting, file handling (JSON and CSV), modular code structure, and building a simple GUI with Tkinter.
