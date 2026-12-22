"""Benchmarks for searching and aggregation algorithms: O(n) scaling verification."""

from benchmarks.bench_utils import SIZES, make_expenses, measure, print_table, save_csv
from spendsmart.algorithms.aggregation import (
    category_totals,
    find_max,
    find_min,
    total_amount,
)
from spendsmart.algorithms.searching import search_by_keyword
from spendsmart.ds.hash_table import HashTable


def run_all():
    """Run all search and aggregation benchmarks, print tables, and save CSV outputs."""
    # 1. search_by_keyword (common match, ~1/8 of expenses match -> expect ~x2 = O(n))
    search_match = measure(
        build=make_expenses,
        op=lambda data: search_by_keyword(data, "lunch"),
        sizes=SIZES,
        calls=5,
    )
    print_table("search_by_keyword('lunch') (match ~1/8, expect ~x2 = O(n))", search_match)
    save_csv("search_keyword_match", search_match)

    # 2. search_by_keyword (no match, scans every description -> expect ~x2 = O(n))
    search_miss = measure(
        build=make_expenses,
        op=lambda data: search_by_keyword(data, "nonexistent"),
        sizes=SIZES,
        calls=5,
    )
    print_table("search_by_keyword('nonexistent') (0 matches, expect ~x2 = O(n))", search_miss)
    save_csv("search_keyword_miss", search_miss)

    # 3. find_min (single-pass scan by amount -> expect ~x2 = O(n))
    min_res = measure(
        build=make_expenses,
        op=find_min,
        sizes=SIZES,
        calls=10,
    )
    print_table("find_min(expenses) (expect ~x2 = O(n))", min_res)
    save_csv("agg_find_min", min_res)

    # 4. find_max (single-pass scan by amount -> expect ~x2 = O(n))
    max_res = measure(
        build=make_expenses,
        op=find_max,
        sizes=SIZES,
        calls=10,
    )
    print_table("find_max(expenses) (expect ~x2 = O(n))", max_res)
    save_csv("agg_find_max", max_res)

    # 5. total_amount (single-pass sum -> expect ~x2 = O(n))
    total_res = measure(
        build=make_expenses,
        op=total_amount,
        sizes=SIZES,
        calls=10,
    )
    print_table("total_amount(expenses) (expect ~x2 = O(n))", total_res)
    save_csv("agg_total_amount", total_res)

    # 6. category_totals (single-pass grouping into a fresh HashTable -> expect ~x2 = O(n))
    cat_res = measure(
        build=make_expenses,
        op=lambda data: category_totals(data, HashTable()),
        sizes=SIZES,
        calls=5,
    )
    print_table("category_totals(expenses, HashTable()) (expect ~x2 = O(n))", cat_res)
    save_csv("agg_category_totals", cat_res)


if __name__ == "__main__":
    run_all()
