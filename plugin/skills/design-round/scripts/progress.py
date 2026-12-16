import sys
import time


class Progress:
    def __init__(self, name, *, clock=time.monotonic):
        self.name, self.clock, self.began = name, clock, clock()

    def tick(self, **units):
        done = ", ".join(f"{unit} {n}/{total}" for unit, (n, total) in units.items())
        print(
            f"{self.name}: {done}, {self.clock() - self.began:.0f} s",
            file=sys.stderr,
            flush=True,
        )
