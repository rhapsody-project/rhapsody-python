from .models.object import ObjectDefinition


class Queue:

    def __init__(self) -> None:
        self.position = 0
        self._queue: list[ObjectDefinition] = []

    def add(self, obj: ObjectDefinition) -> None:
        self._queue.append(obj)

    def clear(self) -> None:
        self._queue.clear()
        self.position = 0

    def count(self) -> int:
        return len(self._queue)

    def current(self) -> ObjectDefinition:
        return self._queue[self.position]

    def key(self) -> int:
        return self.position

    def next(self) -> None:
        self.position = self.position + 1

    def rewind(self) -> None:
        self.position = 0
