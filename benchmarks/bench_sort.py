import time
import random
import csv
import os

from spendsmart.algorithms.sorting import merge_sort, quick_sort


SIZES = [1000, 2000, 4000, 8000, 16000, 32000]


def benchmark_sort():

    os.makedirs("benchmarks/results", exist_ok=True)

    with open(
        "benchmarks/results/sort_results.csv",
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "algorithm",
            "input_type",
            "n",
            "time_ms",
            "ratio"
        ])

        for algorithm_name, algorithm in [
            ("Merge Sort", merge_sort),
            ("Quick Sort", quick_sort)
        ]:

            for input_type in ["sorted", "random"]:

                print()
                print(f"{algorithm_name}, {input_type} data")

                print(
                    f"{'n':>8} "
                    f"{'time (ms)':>12} "
                    f"{'ratio':>10}"
                )

                previous_time = None

                for n in SIZES:

                    data = list(range(n))

                    if input_type == "random":
                        random.shuffle(data)

                    start = time.perf_counter()

                    algorithm(data)

                    end = time.perf_counter()

                    elapsed = (end - start) * 1000

                    if previous_time is None:
                        ratio = "-"
                    elif previous_time > 0:
                        ratio = f"x{elapsed / previous_time:.2f}"
                    else:
                        ratio = "-"

                    print(
                        f"{n:>8} "
                        f"{elapsed:>12.4f} "
                        f"{ratio:>10}"
                    )

                    writer.writerow([
                        algorithm_name,
                        input_type,
                        n,
                        round(elapsed, 4),
                        ratio
                    ])

                    previous_time = elapsed


if __name__ == "__main__":
    benchmark_sort()