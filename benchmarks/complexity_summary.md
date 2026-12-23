# SpendSmart: Big-O summary

n = number of expenses, k = number of results, c = expenses in one category.
Times are the usual case unless the worst case is listed.

| Part | Operation | Time | Worst case |
|---|---|---|---|
| DynamicList | append | O(1) amortized | O(n) when it grows |
| DynamicList | get | O(1) | O(1) |
| DynamicList | remove_at | O(n) | O(n) (removing the last item is O(1)) |
| HashTable | put | O(1) amortized | O(n) |
| HashTable | get, delete | O(1) | O(n) if all keys collide |
| BST | insert, delete | O(log n) | O(n) if the tree is a chain |
| BST | range_query | O(log n + k) | O(n) |
| BST | build_from_sorted, in_order | O(n) | O(n) |
| Sorting | merge_sort | O(n log n) | O(n log n) |
| Sorting | quick_sort | O(n log n) | O(n^2) |
| Searching | search_by_keyword (short descriptions) | O(n) | O(n) |
| Aggregation | find_min, find_max, total_amount | O(n) | O(n) |
| Aggregation | category_totals (few categories) | O(n) | O(n) |
| Manager | get_expense | O(1) | O(n) |
| Manager | add_expense | O(log n) | O(n) |
| Manager | delete_expense | O(n) | O(n) |
| Manager | edit_expense (amount, description) | O(1) | O(n) |
| Manager | edit_expense (category) | O(c) | O(n) |
| Manager | category_total | O(c) | O(n) |
| Manager | monthly_total | O(log n + k) | O(n) |
| Manager | highest_expense, lowest_expense, search | O(n) | O(n) |
| Manager | sorted_by | O(n log n) | O(n log n) |

Space: DynamicList, HashTable and BST each use O(n). Merge sort needs O(n) extra space.

Note: delete_expense is still O(n) because it scans the list for the id and
remove_at then shifts the items after it.
