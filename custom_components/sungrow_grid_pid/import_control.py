"""Bounded, bidirectional import compensation; no forced discharge commands."""
import math

def next_limit(import_w, target, band, current, baseline, low, high, step):
    """Adjust only outside the dead band, never below the original limit."""
    if not all(math.isfinite(x) for x in (import_w,target,band,current,baseline,low,high,step)):
        raise ValueError("Invalid import control values")
    if low < 0 or high < low or step <= 0 or band < 0 or target < 0 or import_w < 0:
        raise ValueError("Invalid import control range")
    error = import_w - target
    if abs(error) <= band:
        return current
    floor = min(high,max(low,baseline))
    desired = max(floor,min(high,current+error))
    rounded = low + round((desired-low)/step)*step
    return max(floor,min(high,rounded))
