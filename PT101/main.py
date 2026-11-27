"""CPU scheduling algorithms for the CPU Scheduling Simulator.
This file contains the processing logic; the interface is in ui.py.
"""

# FCFS
def fcfs(data):
    data = sorted(
        data,
        key=lambda x: (x["at"], x["pid"])
    )

    time = 0
    gantt = []

    for p in data:

        if time < p["at"]:
            time = p["at"]

        start = time

        # Response Time
        p["rt"] = time - p["at"]

        # Run process
        time += p["bt"]

        # Completion Time
        p["ct"] = time

        # Turnaround Time
        p["tat"] = p["ct"] - p["at"]

        # Waiting Time
        p["wt"] = p["tat"] - p["bt"]

        gantt.append(
            (p["pid"], start, time)
        )

    return data, gantt

# SJF
def sjf(data):
    time = 0
    completed = []
    remaining = data.copy()
    gantt = []

    while remaining:
        available = [
            p for p in remaining
            if p["at"] <= time
        ]

        if not available:
            time = min(
                p["at"] for p in remaining
            )
            continue

        current = min(
            available,
            key=lambda x: (
                x["bt"],
                x["at"],
                x["pid"]
            )
        )

        if time < current["at"]:
            time = current["at"]

        start = time
        current["rt"] = time - current["at"]
        time += current["bt"]

        # CT
        current["ct"] = time

        # TAT
        current["tat"] = (
            current["ct"] -
            current["at"]
        )

        # WT
        current["wt"] = (
            current["tat"] -
            current["bt"]
        )

        gantt.append(
            (current["pid"], start, time)
        )

        completed.append(current)
        remaining.remove(current)
    return completed, gantt

# PRIORITY SCHEDULING
def priority_scheduling(data):
    time = 0
    completed = []
    remaining = data.copy()
    gantt = []

    while remaining:
        available = [
            p for p in remaining
            if p["at"] <= time
        ]

        if not available:
            time = min(
                p["at"] for p in remaining
            )
            continue

        # Smaller number = higher priority
        current = min(
            available,
            key=lambda x: (
                x["priority"],
                x["at"],
                x["pid"]
            )
        )

        if time < current["at"]:
            time = current["at"]

        start = time
        current["rt"] = time - current["at"]
        time += current["bt"]

        # CT
        current["ct"] = time

        # TAT
        current["tat"] = (
            current["ct"] -
            current["at"]
        )

        # WT
        current["wt"] = (
            current["tat"] -
            current["bt"]
        )

        gantt.append(
            (current["pid"], start, time)
        )

        completed.append(current)
        remaining.remove(current)
    return completed, gantt

# SRTF
def srtf(data):
    time = 0
    completed = []
    gantt = []

    for p in data:
        p["remaining"] = p["bt"]
        p["rt"] = None
        p["ct"] = None

    current_pid = None
    start_time = 0

    while len(completed) < len(data):

        available = [
            p for p in data
            if p["at"] <= time
            and p["remaining"] > 0
        ]

        if not available:
            time += 1
            continue

        current = min(
            available,
            key=lambda x: (
                x["remaining"],
                x["at"],
                x["pid"]
            )
        )

        # First response time
        if current["rt"] is None:
            current["rt"] = (
                time - current["at"]
            )

        # New Gantt section
        if current_pid != current["pid"]:

            if current_pid is not None:
                gantt.append(
                    (
                        current_pid,
                        start_time,
                        time
                    )
                )

            current_pid = current["pid"]
            start_time = time

        # Run one time unit
        current["remaining"] -= 1
        time += 1

        # Process completed
        if current["remaining"] == 0:

            # CT
            current["ct"] = time

            # TAT
            current["tat"] = (
                current["ct"] -
                current["at"]
            )

            # WT
            current["wt"] = (
                current["tat"] -
                current["bt"]
            )

            completed.append(current)

            gantt.append(
                (
                    current["pid"],
                    start_time,
                    time
                )
            )

            current_pid = None
            start_time = time

    return completed, gantt
