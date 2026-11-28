# SchedulEase
### CPU Scheduling Simulator

A Python-based CPU Scheduling Simulator that demonstrates how an operating system schedules processes for CPU execution using four scheduling algorithms.

## Project Overview

SchedulEase is a desktop application developed using Python and Tkinter for the PT 101 – Platform Technologies Final Project.

It allows users to input process information, simulate CPU scheduling algorithms, visualize process execution through a Gantt Chart, calculate scheduling performance metrics, and compare the results of different algorithms.

## Scheduling Algorithms

This simulator implements the following algorithms:

1. **First-Come, First-Served (FCFS)** – Non-preemptive that executes processes according to their arrival order.
2. **Shortest Job First (SJF)** – Non-preemptive scheduling that selects the arrived process with the shortest burst time.
3. **Shortest Remaining Time First (SRTF)** – Preemptive scheduling that selects the process with the shortest remaining execution time.
4. **Priority Scheduling** – Non-preemptive scheduling that selects the arrived process with the highest priority. A smaller priority number represents a higher priority.

## Features

- Automatic Process ID generation (P1, P2, P3, and so on).
- Process input for Arrival Time, Burst Time, and Priority.
- Editable process information in the Processes table.
- Interactive selection of scheduling algorithms.
- Gantt Chart visualization.
- Automatic calculation of Completion Time, Turnaround Time, Waiting Time, and Response Time.
- Average Waiting Time, Turnaround Time, and Response Time.
- Algorithm comparison using the same process inputs.
- Dynamic Scheduling Results heading and Priority column.
- Ability to switch algorithms without clearing process inputs.

## Technologies Used

- **Programming Language:** Python
- **Graphical User Interface:** Tkinter
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub

## Project Structure

```text
ScheduleEase/
│
├── PT101/
│   ├── main.py
│   └── ui.py
│
├── tests/
│   ├── README.md
│   └── test_algorithms.py
│
├── results/
│   └── README.md
│
├── docs/
│   ├── README.md
│   └── PT_Final_Project.pdf
│
└── README.md
```

## Requirements

- Python 3 installed on your computer.
- Tkinter available in your Python installation.
- Both `main.py` and `ui.py` must remain in the same `PT101` folder.

## How to Run the Program

1. Download or clone this repository.
2. Open the project folder in Visual Studio Code.
3. Open the terminal.
4. Navigate to the PT101 folder:

```bash
cd PT101
```

5. Run the application:

```bash
python ui.py
```

If necessary, use:

```bash
py ui.py
```

## How to Use

1. Enter the Arrival Time, Burst Time, and Priority of a process.
2. Click **Add Process** to add it to the Processes table.
3. Repeat until all processes have been entered.
4. Select a scheduling algorithm.
5. Click **Run Simulation** to view the Gantt Chart and Scheduling Results.
6. Click **Compare Algorithms** to compare all four scheduling algorithms.
7. Use **Clear** to reset the simulator and begin a new test.

**Note:** Use positive priority values for all processes when running Priority Scheduling or Compare Algorithms. Priority 0 is treated as missing by the current implementation.

## Performance Metrics

| Metric | Formula |
|---|---|
| Completion Time (CT) | Time when a process finishes |
| Turnaround Time (TAT) | CT − AT |
| Waiting Time (WT) | TAT − BT |
| Response Time (RT) | First Start Time − AT |

## Project Documentation

The project documentation and testing materials are available in the following folders:

- **docs/** – Contains the final project PDF, including the project documentation, user guide, and sample outputs.
- **tests/** – Contains the algorithm testing files and instructions.
- **results/** – Contains information about the sample simulation results.

## Developers

**Group 5: Schedulizers**  
PT 101 – Platform Technologies

- Dubla, Althea Necole O.
- Malabanan, Erlane Foreign H.
- Cabral, Darlo S.
- Medrano, Angelica Mae E.

**Institution:** Batangas State University – The National Engineering University  
**Campus:** Alangilan Campus

---

*ScheduleEase – Making CPU Scheduling Easier to Understand.*
