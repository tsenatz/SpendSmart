# Sorting Algorithms Analysis

## Algorithms Implemented

The SpendSmart system implements Merge Sort and Quick Sort
using the divide-and-conquer technique.

## Time Complexity

| Algorithm | Best | Average | Worst |
|-----------|------|---------|-------|
| Merge Sort | O(n log n) | O(n log n) | O(n log n) |
| Quick Sort | O(n log n) | O(n log n) | O(n²) |

## Space Complexity

Merge Sort uses O(n) auxiliary space.

The implemented Quick Sort uses O(n) additional space
for balanced partitions, but can require O(n²)
in highly unbalanced cases.

## Benchmark Method

Both algorithms were tested using:

- 1,000 elements
- 2,000 elements
- 4,000 elements
- 8,000 elements
- 16,000 elements
- 32,000 elements

Two input conditions were used:

1. Sorted data
2. Random data

Execution times were measured in milliseconds.

## Experimental Results

For 32,000 elements:

| Algorithm | Input | Time (ms) |
|-----------|-------|-----------|
| Merge Sort | Sorted | 347.81 |
| Merge Sort | Random | 401.67 |
| Quick Sort | Sorted | 144.84 |
| Quick Sort | Random | 200.22 |

Results are stored in:

benchmarks/results/sort_results.csv

## Theory vs Actual Results

The measured times generally increased by approximately
a factor of two or slightly more when input size doubled.

This is consistent with O(n log n) behavior.

Quick Sort executed faster than Merge Sort on the
tested inputs.

## Conclusion

Merge Sort provides predictable O(n log n)
performance.

Quick Sort was faster in our benchmark,
although its theoretical worst-case time
complexity is O(n²).