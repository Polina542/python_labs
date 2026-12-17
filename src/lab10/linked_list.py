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


def main():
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


if __name__ == "__main__":
    main()
