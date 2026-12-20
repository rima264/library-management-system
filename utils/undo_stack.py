"""Undo support built on a Stack (LIFO).

Every change pushes a small "undo action" (a description + a function that
reverses the change). Undo pops the LAST action first, which is exactly the
behaviour of a stack: last in, first out.
"""


class UndoStack:
    def __init__(self):
        self._items = []  # a Python list used as a stack

    def push(self, description, undo_function):
        self._items.append((description, undo_function))

    def pop(self):
        return self._items.pop() if self._items else None

    def is_empty(self):
        return not self._items

    def __len__(self):
        return len(self._items)
