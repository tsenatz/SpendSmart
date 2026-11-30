# SpendSmart - Personal Expense Tracker (Phase 2)

Data Structures and Algorithms project. Phase 2 = core data structures + algorithms, no UI.

## Setup
```
python -m venv venv
venv\Scripts\activate        # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## Run
```
python demo.py               # live demo
python -m pytest -v          # all unit tests
```

## Structure
```
spendsmart/
  models/expense.py          Expense class (DONE - do not change without telling the leader)
  ds/dynamic_list.py         custom dynamic array
  ds/hash_table.py           custom hash table (chaining)
  ds/bst.py                  custom BST keyed by date
  algorithms/sorting.py      merge sort / quick sort
  algorithms/searching.py    keyword linear search
  algorithms/aggregation.py  min / max / category totals
  manager.py                 ExpenseManager - ties everything together
tests/                       one test file per component
demo.py                      script used in the live presentation
```

## Rules
1. Write the structures FROM SCRATCH. Do not use dict, sorted(), list.sort(), min(), max() inside the custom code.
2. Work on your own branch: `git checkout -b yourname/component`
3. Never push directly to main. Open a pull request; someone else reviews.
4. Every component needs unit tests: empty, duplicates, boundary cases.
5. Everybody must be able to explain their own code.
