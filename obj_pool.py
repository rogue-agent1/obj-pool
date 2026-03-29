#!/usr/bin/env python3
"""obj_pool - Object pool for efficient allocation and reuse."""
import sys

class ObjectPool:
    def __init__(self, factory, initial=0, max_size=None):
        self.factory = factory
        self.max_size = max_size
        self._pool = [factory() for _ in range(initial)]
        self._active = []
        self.created = initial
        self.reused = 0
    def acquire(self):
        if self._pool:
            obj = self._pool.pop()
            self.reused += 1
        else:
            if self.max_size and self.created >= self.max_size:
                raise RuntimeError("Pool exhausted")
            obj = self.factory()
            self.created += 1
        self._active.append(obj)
        return obj
    def release(self, obj):
        if obj in self._active:
            self._active.remove(obj)
            self._pool.append(obj)
    def active_count(self): return len(self._active)
    def available_count(self): return len(self._pool)

def test():
    pool = ObjectPool(lambda: {"x": 0, "y": 0}, initial=3)
    assert pool.available_count() == 3
    o1 = pool.acquire()
    o2 = pool.acquire()
    assert pool.available_count() == 1
    assert pool.active_count() == 2
    pool.release(o1)
    assert pool.available_count() == 2
    assert pool.active_count() == 1
    assert pool.reused == 2
    # Exhaust + grow
    pool2 = ObjectPool(lambda: [], initial=1, max_size=2)
    pool2.acquire()
    pool2.acquire()
    try: pool2.acquire(); assert False
    except RuntimeError: pass
    print("obj_pool: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: obj_pool.py --test")
