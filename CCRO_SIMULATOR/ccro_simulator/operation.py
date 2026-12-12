"""Explicit mode labels; no inferred valve positions or automatic guards."""
from enum import Enum
class Mode(str, Enum):
    FILTRATION='filtration'
    DRAINAGE='drainage'
    UNKNOWN='unknown'
