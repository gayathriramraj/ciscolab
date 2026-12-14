# One CPU-bound operation in a limited training container, for 90 seconds.
import time
end=time.monotonic()+90
while time.monotonic()<end:
    sum(range(10000))
