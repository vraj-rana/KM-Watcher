# test_fleet_report.py
from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_no_last_service_reading_does_not_crash_report():
    # A car with no "last_service_km" key must not raise a KeyError.
    fleet = [
        {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
        {"id": "VOS-7788", "odometer": 92000},   # no last_service_km
    ]
    result = fleet_summary(fleet)
    assert "average_wear" in result


def test_wear_math_is_correct():
    # 14900 km out of 15000 km interval = 99.333...%
    # 3400 km out of 15000 km interval  = 22.666...%
    # average = (99.333 + 22.666) / 2   = 61.0%
    fleet = [
        {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
        {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
    ]
    result = fleet_summary(fleet)
    assert abs(result["average_wear"] - 61.0) < 0.01
