"""Automated tests for ScheduleEase CPU scheduling algorithms.

Run from the repository root:
    python -m unittest discover -s tests -v

The expected results below follow the current implementation in PT101/main.py:
- FCFS: sort by arrival time, then process ID.
- SJF: non-preemptive; shortest burst among arrived processes.
- SRTF: preemptive; shortest remaining time, then arrival time, then PID.
- Priority: non-preemptive; smaller priority number means higher priority.
"""
import copy
import sys
import unittest
from pathlib import Path

# Allow this test file to import the project module from PT101/.
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "PT101"))

from main import fcfs, sjf, srtf, priority_scheduling


CASES = {
    "basic_competing_processes": [
        {"pid": "P1", "at": 0, "bt": 5, "priority": 2},
        {"pid": "P2", "at": 1, "bt": 3, "priority": 1},
        {"pid": "P3", "at": 2, "bt": 1, "priority": 3},
    ],
    "different_arrivals_and_idle_time": [
        {"pid": "P1", "at": 2, "bt": 4, "priority": 2},
        {"pid": "P2", "at": 5, "bt": 2, "priority": 1},
        {"pid": "P3", "at": 10, "bt": 3, "priority": 3},
    ],
    "equal_arrivals_and_tie_breaking": [
        {"pid": "P1", "at": 0, "bt": 3, "priority": 2},
        {"pid": "P2", "at": 0, "bt": 3, "priority": 1},
        {"pid": "P3", "at": 0, "bt": 2, "priority": 1},
    ],
}

# Each expected tuple is (PID, CT, TAT, WT, RT), sorted by PID.
EXPECTED = {
    "basic_competing_processes": {
        "FCFS": {
            "gantt": [("P1", 0, 5), ("P2", 5, 8), ("P3", 8, 9)],
            "rows": [("P1", 5, 5, 0, 0), ("P2", 8, 7, 4, 4), ("P3", 9, 7, 6, 6)],
        },
        "SJF": {
            "gantt": [("P1", 0, 5), ("P3", 5, 6), ("P2", 6, 9)],
            "rows": [("P1", 5, 5, 0, 0), ("P2", 9, 8, 5, 5), ("P3", 6, 4, 3, 3)],
        },
        "SRTF": {
            "gantt": [("P1", 0, 1), ("P2", 1, 2), ("P3", 2, 3), ("P2", 3, 5), ("P1", 5, 9)],
            "rows": [("P1", 9, 9, 4, 0), ("P2", 5, 4, 1, 0), ("P3", 3, 1, 0, 0)],
        },
        "Priority": {
            "gantt": [("P1", 0, 5), ("P2", 5, 8), ("P3", 8, 9)],
            "rows": [("P1", 5, 5, 0, 0), ("P2", 8, 7, 4, 4), ("P3", 9, 7, 6, 6)],
        },
    },
    "different_arrivals_and_idle_time": {
        "FCFS": {
            "gantt": [("P1", 2, 6), ("P2", 6, 8), ("P3", 10, 13)],
            "rows": [("P1", 6, 4, 0, 0), ("P2", 8, 3, 1, 1), ("P3", 13, 3, 0, 0)],
        },
        "SJF": {
            "gantt": [("P1", 2, 6), ("P2", 6, 8), ("P3", 10, 13)],
            "rows": [("P1", 6, 4, 0, 0), ("P2", 8, 3, 1, 1), ("P3", 13, 3, 0, 0)],
        },
        "SRTF": {
            "gantt": [("P1", 2, 6), ("P2", 6, 8), ("P3", 10, 13)],
            "rows": [("P1", 6, 4, 0, 0), ("P2", 8, 3, 1, 1), ("P3", 13, 3, 0, 0)],
        },
        "Priority": {
            "gantt": [("P1", 2, 6), ("P2", 6, 8), ("P3", 10, 13)],
            "rows": [("P1", 6, 4, 0, 0), ("P2", 8, 3, 1, 1), ("P3", 13, 3, 0, 0)],
        },
    },
    "equal_arrivals_and_tie_breaking": {
        "FCFS": {
            "gantt": [("P1", 0, 3), ("P2", 3, 6), ("P3", 6, 8)],
            "rows": [("P1", 3, 3, 0, 0), ("P2", 6, 6, 3, 3), ("P3", 8, 8, 6, 6)],
        },
        "SJF": {
            "gantt": [("P3", 0, 2), ("P1", 2, 5), ("P2", 5, 8)],
            "rows": [("P1", 5, 5, 2, 2), ("P2", 8, 8, 5, 5), ("P3", 2, 2, 0, 0)],
        },
        "SRTF": {
            "gantt": [("P3", 0, 2), ("P1", 2, 5), ("P2", 5, 8)],
            "rows": [("P1", 5, 5, 2, 2), ("P2", 8, 8, 5, 5), ("P3", 2, 2, 0, 0)],
        },
        "Priority": {
            "gantt": [("P2", 0, 3), ("P3", 3, 5), ("P1", 5, 8)],
            "rows": [("P1", 8, 8, 5, 5), ("P2", 3, 3, 0, 0), ("P3", 5, 5, 3, 3)],
        },
    },
}

ALGORITHMS = {
    "FCFS": fcfs,
    "SJF": sjf,
    "SRTF": srtf,
    "Priority": priority_scheduling,
}


class TestScheduleEaseAlgorithms(unittest.TestCase):
    def test_all_expected_schedules_and_metrics(self):
        """Check Gantt intervals and CT, TAT, WT, and RT for all 12 runs."""
        for case_name, processes in CASES.items():
            for algorithm_name, algorithm in ALGORITHMS.items():
                with self.subTest(case=case_name, algorithm=algorithm_name):
                    results, gantt = algorithm(copy.deepcopy(processes))
                    expected = EXPECTED[case_name][algorithm_name]

                    self.assertEqual(gantt, expected["gantt"])

                    actual_rows = [
                        (
                            p["pid"],
                            p["ct"],
                            p["tat"],
                            p["wt"],
                            p["rt"],
                        )
                        for p in sorted(results, key=lambda item: item["pid"])
                    ]
                    self.assertEqual(actual_rows, expected["rows"])

    def test_metric_formulas(self):
        """Check TAT = CT - AT and WT = TAT - BT for every returned process."""
        for case_name, processes in CASES.items():
            for algorithm_name, algorithm in ALGORITHMS.items():
                with self.subTest(case=case_name, algorithm=algorithm_name):
                    results, _ = algorithm(copy.deepcopy(processes))
                    for p in results:
                        self.assertEqual(p["tat"], p["ct"] - p["at"])
                        self.assertEqual(p["wt"], p["tat"] - p["bt"])
                        self.assertGreaterEqual(p["rt"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
