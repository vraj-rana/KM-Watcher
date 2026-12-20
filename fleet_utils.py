# fleet_utils.py
# Helper utilities for Vossberg Mobility's fleet tooling.

MILES_PER_KM: float = 0.621371   # was 1.609 (km-per-mile) — inverted since 2015


def km_to_miles(km: float) -> float:
    """Convert kilometres to miles for the UK partner report."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a float to one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a number as a whole-percent string."""
    return f"{int(value)}%"
