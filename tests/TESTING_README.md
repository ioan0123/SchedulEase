# ScheduleEase Test Cases

This folder contains automated test cases for the four CPU scheduling algorithms in `PT101/main.py`.

## Algorithms covered

- FCFS (First-Come, First-Served)
- SJF (Non-Preemptive Shortest Job First)
- SRTF (Preemptive Shortest Remaining Time First)
- Priority Scheduling (Non-Preemptive; smaller number means higher priority)

## Test scenarios

1. **Basic competing processes** – verifies that the algorithms choose different processes when multiple processes are ready.
2. **Different arrival times and CPU idle time** – checks that the CPU waits when no process has arrived yet.
3. **Equal arrival times and tie-breaking** – checks the tie-breaking behavior used by the current implementation.

Each scenario is tested with all four algorithms. The tests compare the Gantt chart intervals and the per-process Completion Time (CT), Turnaround Time (TAT), Waiting Time (WT), and Response Time (RT).

## How to run

Open a terminal in the repository root and run:

```bash
python -m unittest discover -s tests -v
```

Make sure Python is installed. The tests use only Python's standard library and your existing `PT101/main.py`; no additional package is required.

## Notes

- These expected values are based on the current implementation of `PT101/main.py`.
- Priority values in the test data start at 1 because the current GUI treats priority `0` as missing.
- The tests validate the scheduling functions directly; they do not automate clicks or visual checks in the Tkinter GUI.
