"""Shared top-view quarter-turn contract used by the Python reference tests."""
import math

def rotate_y_quarters(turns: int, vector=(1.0, 0.0, 0.0)):
    angle = math.radians(90 * (turns % 4))
    x, y, z = vector
    return (
        round(math.cos(angle) * x + math.sin(angle) * z, 6),
        round(y, 6),
        round(-math.sin(angle) * x + math.cos(angle) * z, 6),
    )
