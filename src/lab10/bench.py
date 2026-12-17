import timeit
from collections import deque

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue_list(n):
    """время n операций list.pop(0) на списке из n элементов"""
    lst = list(range(n))
    return timeit.timeit(lambda: lst.pop(0), number=n)


def bench_queue_deque(n):
    """время n операций deque.popleft() на очереди из n элементов"""
    dq = deque(range(n))
    return timeit.timeit(lambda: dq.popleft(), number=n)


def bench_insert_list(n):
    """время n вставок list.insert(0, x)"""
    lst = []
    return timeit.timeit(lambda: lst.insert(0, 0), number=n)


def bench_prepend_ll(n):
    """время n вставок в начало односвязного списка"""
    head = None

    def op():
        nonlocal head
        head = ll_prepend(head, 0)

    return timeit.timeit(op, number=n)


def main():
    headers = ("операция", "n", "list, сек", "deque/ll, сек", "во сколько раз")
    rows = []

    for n in (10_000, 100_000):
        t_pop = bench_queue_list(n)
        t_deq = bench_queue_deque(n)
        t_ins = bench_insert_list(n)
        t_prep = bench_prepend_ll(n)

        rows.append(("queue", n, t_pop, t_deq, round(t_pop / t_deq, 1)))
        rows.append(("prepend", n, t_ins, t_prep, round(t_ins / t_prep, 1)))

    write_csv(rows, "data/lab10/bench.csv", header=headers)

    line = f"{headers[0]:<10} | {headers[1]:>10} | {headers[2]:>12} | {headers[3]:>14} | {headers[4]:>14}"
    print(line)
    print("-" * len(line))
    for op, n, t_list, t_fast, ratio in rows:
        print(
            f"{op:<10} | {n:>10} | {t_list:>12.6f} | {t_fast:>14.6f} | {ratio:>13.1f}")


if __name__ == "__main__":
    main()
