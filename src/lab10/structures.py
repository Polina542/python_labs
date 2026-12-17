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


def main():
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


if __name__ == "__main__":
    main()
