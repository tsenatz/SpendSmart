# SpendSmart — Code & Feature Reference

A file-by-file reference of every class, method, helper, and test module across `spendsmart/`, `demo.py`, and `tests/`.

---

## `spendsmart/models/expense.py`

### 1. `Expense`
- Models a single expense transaction with an ID, amount, category, date, and optional description.
- Acts as the shared record across the list, hash table, and tree so edits update one object everywhere without duplication.

---

## `spendsmart/ds/dynamic_list.py`

### 1. `DynamicList.__init__(self, capacity=4)`
- Creates an empty dynamic array backed by a fixed-size slot buffer, rejecting capacities below 1.
- Tracks the number of stored items separately from total allocated capacity.

### 2. `DynamicList.append(self, item)`
- Appends an item to the end of the array in $O(1)$ amortized time while preserving insertion order.
- Automatically triggers array growth before inserting whenever all allocated slots are full.

### 3. `DynamicList._grow(self)`
- Doubles the backing array's capacity whenever it runs out of space ($O(n)$).
- Allocates a larger buffer, copies existing elements over in order, and replaces the old buffer.

### 4. `DynamicList.get(self, index)`
- Returns the item at a given zero-based position in $O(1)$ constant time.
- Validates the index bounds first so invalid positions fail safely instead of reading unused slots.

### 5. `DynamicList.remove_at(self, index)`
- Removes and returns the element at a given position in $O(n)$ time.
- Shifts all following elements one slot left to close the gap and clears the vacated tail slot.

### 6. `DynamicList._check_index(self, index)`
- Enforces valid zero-based bounds for element access and removal.
- Disallows negative and out-of-range indices by raising an index error.

### 7. `DynamicList.__len__(self)` & `DynamicList.__iter__(self)`
- Reports the active item count rather than the backing buffer's capacity.
- Iterates strictly over stored items in insertion order while skipping unused trailing slots.

---

## `spendsmart/ds/hash_table.py`

### 1. `HashTable.__init__(self, capacity=8)`
- Initializes an empty separate-chaining hash table without using Python's built-in dictionary.
- Validates that capacity is a positive integer and creates an array of empty bucket chains.

### 2. `HashTable._hash(self, key)`
- Converts a string key (such as a category name) into a valid bucket index.
- Uses a polynomial rolling hash with prime multiplier 31 across characters, wrapped modulo capacity.

### 3. `HashTable._resize(self)`
- Doubles the number of buckets when the table becomes too crowded ($O(n)$).
- Rehashes every stored key-value pair into the expanded bucket array to keep lookup chains short.

### 4. `HashTable.put(self, key, value)`
- Inserts a new key-value pair or updates an existing key's value in $O(1)$ average time.
- Scans the target bucket for an existing match first, and resizes the table whenever the load factor exceeds 0.75.

### 5. `HashTable.get(self, key)`
- Retrieves the value associated with a key in $O(1)$ average time, or returns nothing if absent.
- Hashes the key to its bucket and linearly checks the entries in that chain.

### 6. `HashTable.delete(self, key)`
- Removes a key-value entry from its bucket chain and reports whether the key existed.
- Unlinks the matching entry from the bucket and decrements the stored entry count.

### 7. `HashTable.contains(self, key)`
- Checks whether a given key is currently stored in the table.
- Hashes to the key's bucket and scans its chain for an exact match.

### 8. `HashTable.keys(self)` & `HashTable.__len__(self)`
- Collects and returns all stored keys by walking every bucket chain.
- Exposes the total number of stored entries via the standard length protocol.

---

## `spendsmart/ds/bst.py`

### 1. `BSTNode` & `BST.__init__(self)`
- Represents each tree node by a calendar date, a list of expenses sharing that date, and left/right child links.
- Initializes an empty Binary Search Tree and tracks the total count of stored expenses.

### 2. `BST.insert(self, key, value)`
- Places an expense into the tree ordered chronologically by date.
- Walks left or right iteratively to locate or create the date node, appending same-date expenses to one node while rejecting duplicate IDs.

### 3. `BST.delete(self, key, value)`
- Removes a specific expense under its date and keeps the node intact if other expenses share that date.
- Removes the node itself only when empty, handling zero/one-child bypasses and two-child replacement via the in-order successor.

### 4. `BST.in_order(self)`
- Produces a list of all stored expenses sorted from earliest to latest date.
- Traverses the tree iteratively using an explicit stack so deep or skewed date chains cannot hit recursion limits.

### 5. `BST.range_query(self, start, end)`
- Returns all expenses falling within an inclusive start-to-end date range in chronological order ($O(\log n + k)$ average).
- Uses an iterative stack walk that skips left subtrees before the start date and stops early once past the end date.

### 6. `BST.__len__(self)`
- Returns the total number of individual expenses stored across all tree nodes.

---

## `spendsmart/algorithms/sorting.py`

### 1. `merge_sort(items, key=lambda x: x)`
- Produces a new sorted list of items according to any key selector without altering the original collection ($O(n \log n)$ time).
- Copies items into a working buffer, recursively splits halves at the midpoint, and merges them back in sorted order.
- Currently blocked by an indentation error in the file that prevents importing the module.

### 2. `merge(left, right)`
- Combines two already-sorted halves into a single stably sorted list in linear time.
- Compares front elements from both halves, favoring the left element on ties to preserve relative order, then appends leftovers.

### 3. `quick_sort(items, key=lambda x: x)`
- Placeholder function reserved for a Quick Sort alternative.
- Currently unimplemented and raises `NotImplementedError`.

---

## `spendsmart/algorithms/searching.py`

### 1. `_DynamicArray`
- Provides a lightweight internal dynamic array so search results can be collected without built-in list appending.
- Doubles its backing storage when full and exports an exact-sized list when finished.

### 2. `_is_blank(text)`
- Detects empty, missing, or whitespace-only search queries.
- Ensures blank queries return no matches immediately instead of matching every expense.

### 3. `_to_lower_char(ch)` & `_to_lower_chars(text)`
- Converts uppercase ASCII letters to lowercase manually without calling built-in string methods.
- Pre-processes the search keyword into a lowercased character array once before scanning descriptions.

### 4. `_contains_substring(text, pattern_chars)`
- Checks whether a description contains the search pattern case-insensitively without using built-in substring operators.
- Slides a character window across the description, comparing lowercased characters until a full match is confirmed.

### 5. `search_by_keyword(expenses, keyword)`
- Performs a linear scan across expenses and returns those whose descriptions contain the keyword ($O(n)$ in expense count).
- Rejects blank keywords upfront, preserves original expense order, and gathers matches in `_DynamicArray`.

---

## `spendsmart/algorithms/aggregation.py`

### 1. `_MISSING` & `_find_extreme(expenses, key, find_maximum)`
- Shared single-pass scanner that finds either the minimum or maximum item by a custom key without built-in `min()` or `max()`.
- Uses a unique sentinel object so empty inputs, generators, zero values, and negative numbers are handled uniformly, keeping the first item on ties.

### 2. `find_max(expenses, key=lambda e: e.amount)` & `find_min(expenses, key=lambda e: e.amount)`
- Returns the highest or lowest expense (defaulting to comparison by amount), or nothing if empty ($O(n)$).
- Both reuse `_find_extreme` with opposite comparison directions to avoid duplicated logic.

### 3. `total_amount(expenses)`
- Computes the sum of all expense amounts in a single linear pass ($O(n)$).
- Accumulates amounts manually without built-in `sum()`, returning zero for empty collections.

### 4. `category_totals(expenses, hash_table)`
- Groups expenses by category and accumulates their totals into a caller-supplied `HashTable` ($O(n)$ average).
- Looks up each category's running sum in the hash table and writes back the updated total.

---

## `spendsmart/manager.py`

### 1. `ExpenseManager.__init__(self)`
- Coordinates the master `DynamicList`, category `HashTable`, and date `BST` over shared expense objects.
- Assigns sequential unique IDs starting at 1 as expenses are added.

### 2. Input Validation & Normalization
- Validates amounts (non-negative numbers), categories (non-empty strings), dates, and descriptions before any change occurs.
- Normalizes category names by trimming whitespace and applying title casing so casing variations share one bucket.

### 3. Internal Synchronization Helpers
- Manages per-category `DynamicList` buckets inside the hash table, removing empty buckets automatically on deletion.
- Locates expenses by ID in the master list via linear scan for edits and removals.

### 4. `ExpenseManager.add_expense(self, amount, category, date, description="")`
- Validates inputs, creates a new `Expense`, and inserts it into the master list, category hash table, and date BST.
- Guarantees all three structures hold a reference to the exact same object.

### 5. `ExpenseManager.delete_expense(self, expense_id)`
- Removes an expense by ID across the list, category bucket, and date tree, returning whether it existed.
- Cleans up empty category buckets and empty BST date nodes automatically.

### 6. `ExpenseManager.edit_expense(self, expense_id, **changes)`
- Updates amount, category, date, or description while keeping all three structures consistent.
- Validates all changes upfront, repositions the expense in the hash table or BST before mutating key fields, and updates non-key fields in place.

### 7. `category_total(self, category)` & `monthly_total(self, year, month)`
- Computes category spending by fetching the normalized category bucket from the hash table and summing its expenses.
- Computes monthly spending by deriving the month's start and end dates and summing the BST's inclusive range query.

### 8. `highest_expense()`, `lowest_expense()`, `sorted_by(field)`, & `search(keyword)`
- Delegates extreme lookups to `find_max` and `find_min` over the master list.
- Delegates sorting (by amount, date, or category) to `merge_sort` and description filtering to `search_by_keyword`.

---

## `demo.py`

### 1. `show(title, expenses)`
- Prints a titled, column-aligned summary of expenses showing ID, date, category, amount, and description.

### 2. `main()`
- Runs a six-stage live demonstration of `ExpenseManager` covering creation, totals, min/max, sorting/searching, editing, and deletion.
- Verifies at the end that the list, BST, and category hash table counts remain synchronized.

---

## `tests/` (Quick Overview)

### 1. `tests/test_dynamic_list.py`
- Covers 32 test cases (all passing) for capacity validation, array doubling, duplicates, `None` entries, index bounds, and left-shift removals.

### 2. `tests/test_hash_table.py`
- Covers 5 test cases (all passing) for empty lookups, overwrites, collision chains, automatic resizing, deletions, and non-string key rejection.

### 3. `tests/test_bst.py`
- Covers 25 test cases (all passing when `spendsmart/ds` is on `PYTHONPATH`) across insertion, in-order traversal, 0/1/2-child deletion, and date range queries.

### 4. `tests/test_algorithms.py`
- Covers 20 test cases (all passing) using stub structures to verify keyword search, tie-safe min/max, sums, and category totals (with sorting tests marked TODO).

### 5. `tests/test_expense.py`
- Runs a smoke test confirming `Expense` creation and field values.

### 6. `tests/test_manager.py`
- Currently mirrors `demo.py` rather than unit tests and fails collection due to the indentation error in `spendsmart/algorithms/sorting.py`.
