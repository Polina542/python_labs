# ЛР10 — Структуры данных: Stack, Queue, Linked List и бенчмарки

## краткая теория
Стек (LIFO) - структура, в которой элементы кладут и забирают только с одного конца. Работает по принципу LIFO. Реализован на list, вершина - конец списка (st[-1]). append и pop() с конца - O(1).

Очередь (FIFO) - работает по принципу FIFO. Элементы добавляются в конец, а берутся с начала. Реализована на collections.deque. list.pop(0) для очереди плохо подходит: после удаления первого элемента все остальные сдвигаются на одну позицию, это O(n). У deque добавлять и забирать можно с любого края за O(1).

Односвязный список - цепочка узлов, которые лежат в памяти где попало и связаны ссылками. В каждом узле два поля: значение и ссылка на следующий узел (None у последнего). Весь список задаётся ссылкой на голову (первый узел), пустой список - None. Голова может смениться (например, при добавлении в начало), поэтому функции возвращают новую голову, и вызывать их нужно как head = ll_prepend(head, x).

| Операция | Сложность |
|---|---|
| стек: `push`, `pop`, `peek` | `O(1)` |
| очередь на `deque`: `enqueue`, `dequeue`, `peek` | `O(1)` |
| очередь на `list`: `pop(0)` | `O(n)` |
| список: `ll_prepend` | `O(1)` |
| список: `ll_append`, `ll_insert`, `ll_remove`, доступ по индексу, `ll_length` | `O(n)` |
| список: `ll_reverse`, `ll_to_list`, `ll_from_list`, `ll_repr` | `O(n)` |
| `list.insert(0, x)` | `O(n)` |

## structures.py
```
from collections import deque


def stack_push(st: list, item) -> None:
    """добавить элемент на вершину стека"""
    st.append(item)


def stack_pop(st: list):
    """снять верхний элемент стека и вернуть его

    если стек пуст - IndexError с сообщением
    """
    if stack_is_empty(st):
        raise IndexError(
            "stack is empty: невозможно снять элемент из пустого стека")
    return st.pop()


def stack_peek(st: list):
    """вернуть верхний элемент без удаления, для пустого стека - None"""
    if stack_is_empty(st):
        return None
    return st[-1]


def stack_is_empty(st: list) -> bool:
    """вернуть True, если стек пуст, иначе False"""
    return len(st) == 0


def queue_enqueue(q: deque, item) -> None:
    """добавить элемент в конец очереди"""
    q.append(item)


def queue_dequeue(q: deque):
    """взять элемент из начала очереди и вернуть его

    если очередь пустая - IndexError с сообщением
    """
    if queue_is_empty(q):
        raise IndexError(
            "queue is empty: невозможно извлечь элемент из пустой очереди")
    return q.popleft()


def queue_peek(q: deque):
    """вернуть первый элемент без удаления, для пустой очереди - None"""
    if queue_is_empty(q):
        return None
    return q[0]


def queue_is_empty(q: deque) -> bool:
    """вернуть True, если очередь пуста, иначе False"""
    return len(q) == 0


def is_balanced(s: str) -> bool:
    """проверить правильность скобочной последовательности (), [], {}
    остальные символы игнорируются, пустая строка считается правильной
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    opening = set(pairs.values())
    stack = []

    for ch in s:
        if ch in opening:
            stack_push(stack, ch)
        elif ch in pairs:
            if stack_is_empty(stack) or stack_pop(stack) != pairs[ch]:
                return False
    return stack_is_empty(stack)
```

## linked_list.py
```
class Node:
    """узел односвязного списка: значение и ссылка на следующий узел"""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_from_list(values) -> Node | None:
    """собрать односвязный список из обычного list, для пустого списка вернуть None"""
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head) -> list:
    """собрать обычный list из значений односвязного списка"""
    values = []
    current = head
    while current is not None:
        values.append(current.value)
        current = current.next
    return values


def ll_length(head) -> int:
    """вернуть количество узлов"""
    count = 0
    current = head
    while current is not None:
        count += 1
        current = current.next
    return count


def ll_prepend(head, value) -> Node:
    """добавить элемент в начало за O(1), вернуть новую голову"""
    return Node(value, head)


def ll_append(head, value) -> Node:
    """добавить элемент в конец проходом от головы за O(n), вернуть голову

    для пустого списка новый узел становится головой
    """
    new_node = Node(value)
    if head is None:
        return new_node
    current = head
    while current.next is not None:
        current = current.next
    current.next = new_node
    return head


def ll_insert(head, idx: int, value) -> Node:
    """вставить элемент по индексу idx, вернуть голову

    допустимы idx == 0 (начало) и idx == ll_length(head) (конец),
    при индексе вне диапазона [0, ll_length] - IndexError
    """
    if idx < 0:
        raise IndexError("negative index is not supported")
    if idx == 0:
        return ll_prepend(head, value)
    if idx > ll_length(head):
        raise IndexError(
            f"index {idx} out of range for list of length {ll_length(head)}")

    current = head
    for _ in range(idx - 1):
        current = current.next
    current.next = Node(value, current.next)
    return head


def ll_remove(head, value) -> Node | None:
    """удалить первое вхождение значения value, вернуть голову

    если значения нет в списке - ValueError, как у list.remove
    """
    if head is None:
        raise ValueError(f"{value!r} is not in list")
    if head.value == value:
        return head.next

    prev = head
    current = head.next
    while current is not None:
        if current.value == value:
            prev.next = current.next
            return head
        prev = current
        current = current.next
    raise ValueError(f"{value!r} is not in list")


def ll_reverse(head) -> Node | None:
    """развернуть список, вернуть новую голову"""
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head) -> str:
    """вернуть строковое представление списка вида [1] -> [2] -> None, для пустого - None"""
    parts = []
    current = head
    while current is not None:
        parts.append(f"[{current.value!r}]")
        current = current.next
    parts.append("None")
    return " -> ".join(parts)
```

## примеры использования
```
    st = []
    print(stack_is_empty(st))
    stack_push(st, "a")
    stack_push(st, "b")
    print(st)
    print(stack_peek(st))
    print(stack_is_empty(st))
    print(stack_pop(st))
    print(stack_pop(st))
    print(st)

    q = deque()
    print(queue_is_empty(q))
    queue_enqueue(q, 1)
    queue_enqueue(q, 2)
    queue_enqueue(q, 3)
    print(list(q))
    print(queue_peek(q))
    print(list(q))
    print(queue_dequeue(q))
    print(queue_dequeue(q))
    print(list(q))

    print(is_balanced("([]{})"))
    print(is_balanced("([)]"))
    print(is_balanced("(("))
    print(is_balanced(""))
    print(is_balanced("def f(a[0]): pass"))
```
![alt text](../../images/lab10/image2.png)

```
    head = ll_from_list([1, 2, 3])
    print(ll_repr(head))
    print(ll_from_list([]))

    print(ll_length(head))
    print(ll_to_list(head))

    head = ll_prepend(head, 0)
    print(ll_repr(head))

    head = ll_append(head, 4)
    print(ll_repr(head))

    head = ll_insert(head, 2, 99)
    print(ll_repr(head))

    head = ll_remove(head, 99)
    print(ll_repr(head))

    head = ll_reverse(head)
    print(ll_repr(head))

    print(ll_repr(None))
```
![alt text](../../images/lab10/image3.png)

## bench.py
```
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
```

## бенчмарк
`bench.csv`
```
операция,n,"list, сек","deque/ll, сек",во сколько раз
queue,10000,0.006284100003540516,0.0006164999213069677,10.2
prepend,10000,0.015440099872648716,0.0016919998452067375,9.1
queue,100000,1.018934000050649,0.009482999797910452,107.4
prepend,100000,1.8723542999941856,0.016316700028255582,114.8
```

![alt text](../../images/lab10/image1.png)

## выводы по бенчмаркам
list.pop(0) медленнее deque.popleft() примерно в 20 раз при n = 10 000 и примерно в 200 раз при n = 100 000. list хранит элементы в непрерывном массиве, поэтому удаление первого элемента требует сдвига всех оставшихся - O(n) на операцию, O(n²) на n операций. У deque popleft() меняет только указатель на начало - O(1), время растёт линейно.

list.insert(0, x) медленнее ll_prepend примерно в 5–6 раз при n = 10 000 и примерно в 50 раз при n = 100 000. Причина та же: вставка в начало list требует сдвига всех элементов - O(n). ll_prepend создаёт узел и меняет одну ссылку - O(1) при любой длине списка.