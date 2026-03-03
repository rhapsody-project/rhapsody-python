from .models.object import ObjectDefinition


class Queue:

    def __init__(self):
        self.position = 0
        self._queue = []

    def add(self, obj: ObjectDefinition):
        self._queue.append(obj)

    def clear(self):
        self._queue.clear()
        self.position = 0

    def count(self) -> int:
        return len(self._queue)

    def current(self) -> ObjectDefinition:
        return self._queue[self.position]

    def key(self):
        return self.position

    def next(self):
        self.position = self.position + 1

    def rewind(self):
        self.position = 0
