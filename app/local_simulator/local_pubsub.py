from collections import deque

class LocalPubSub:
    def __init__(self):
        self.deque = deque()

    def publish(self,message: dict)->None:
        self.deque.append(message)

    def pull(self):
        if self.deque:
            return self.deque.popleft()
        return None

    def size(self)-> int:
        return len(self.deque)