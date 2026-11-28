import tkinter as tk
from tkinter import ttk, messagebox

from main import fcfs, sjf, srtf, priority_scheduling

# COLORS
BG = "#E6E6E6"
WHITE = "#FFFFFF"
NAVY = "#14213D"
GOLD = "#D4AF37"
LIGHT_GREY = "#F4F4F4"

# MAIN WINDOW
root = tk.Tk()
root.title("CPU Scheduling Simulator")
root.geometry("1050x650")
root.configure(bg=BG)

processes = []
next_pid_var = None

# ALGORITHM VARIABLE
algorithm_var = tk.StringVar(root)
algorithm_var.set("Select Algorithm")

last_run_algorithm = None
# Algorithm selection can be changed at any time; existing inputs are preserved.

def add_process():
    pid = f"P{len(processes) + 1}"
    at_text = at_entry.get().strip()
    bt_text = bt_entry.get().strip()
    priority_text = priority_entry.get().strip()

    # Arrival Time and Burst Time are required.
    # Process ID is assigned automatically by the system.
    if not at_text or not bt_text:
        messagebox.showerror(
            "Error",
            "Please enter Arrival Time and Burst Time."
        )
        return

    try:
        at = int(at_text)
        bt = int(bt_text)

        # Priority is optional when adding a process
        if priority_text == "":
            priority = 0
        else:
            priority = int(priority_text)

        if at < 0 or bt <= 0 or priority < 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Arrival Time must be 0 or higher.\n"
            "Burst Time must be greater than 0.\n"
            "Priority must be 0 or higher."
        )
        return

    processes.append({
        "pid": pid,
        "at": at,
        "bt": bt,
        "priority": priority
    })

    process_table.insert(
        "",
        "end",
        iid=pid,
        values=(pid, at, bt, priority)
    )

    # Update the next automatically generated Process ID display.
    next_pid_var.set(f"P{len(processes) + 1}")

    # Clear input fields
    at_entry.delete(0, tk.END)
    bt_entry.delete(0, tk.END)
    priority_entry.delete(0, tk.END)

# CLEAR ALL
def clear_all():
    global last_run_algorithm
    last_run_algorithm = None
    processes.clear()
    next_pid_var.set("P1")

    for item in process_table.get_children():
        process_table.delete(item)

    for item in result_table.get_children():
        result_table.delete(item)

    gantt_canvas.delete("all")

    avg_wt_label.config(text="Average WT: 0.00")
    avg_tat_label.config(text="Average TAT: 0.00")
    avg_rt_label.config(text="Average RT: 0.00")

    # Reset algorithm
    algorithm_var.set("Select Algorithm")

# GANTT CHART DRAWING
def draw_gantt(gantt):
    """Draw the Gantt chart in wrapped rows so every process is visible."""
    gantt_canvas.delete("all")

    if not gantt:
        gantt_canvas.configure(scrollregion=(0, 0, 0, 0))
        return

    gantt_canvas.update_idletasks()

    canvas_width = gantt_canvas.winfo_width()
    if canvas_width <= 1:
        canvas_width = 450

    left_margin = 25
    right_margin = 25
    usable_width = max(150, canvas_width - left_margin - right_margin)

    # Limit the number of blocks per row to keep process names and
    # timeline labels readable. Remaining blocks continue below.
    blocks_per_row = max(1, int(usable_width // 85))
    row_height = 115
    block_top = 25
    block_bottom = 70
    label_y = 88

    colors = [
        "#14213D", "#D4AF37", "#24456F",
        "#B8962E", "#355C7D", "#C5A52E"
    ]

    # Split the Gantt intervals into consecutive rows.
    rows = [
        gantt[i:i + blocks_per_row]
        for i in range(0, len(gantt), blocks_per_row)
    ]

    for row_index, row in enumerate(rows):
        y_offset = row_index * row_height
        row_start = row[0][1]
        row_end = row[-1][2]
        row_duration = row_end - row_start

        if row_duration <= 0:
            continue

        scale = usable_width / row_duration

        # Draw the process blocks for this row.
        for i, (pid, start, end) in enumerate(row):
            x1 = left_margin + ((start - row_start) * scale)
            x2 = left_margin + ((end - row_start) * scale)

            gantt_canvas.create_rectangle(
                x1, y_offset + block_top,
                x2, y_offset + block_bottom,
                fill=colors[(row_index * blocks_per_row + i) % len(colors)],
                outline=NAVY,
                width=2
            )

            gantt_canvas.create_text(
                (x1 + x2) / 2,
                y_offset + (block_top + block_bottom) / 2,
                text=pid,
                fill=WHITE,
                font=("Arial", 9, "bold")
            )

        # Show the start and end time of every block in this row.
        row_times = [row[0][1]] + [item[2] for item in row]

        for time_index, time in enumerate(row_times):
            x = left_margin + ((time - row_start) * scale)

            if time_index == 0:
                anchor = "w"
            elif time_index == len(row_times) - 1:
                anchor = "e"
            else:
                anchor = "center"

            gantt_canvas.create_text(
                x,
                y_offset + label_y,
                text=str(time),
                fill=NAVY,
                font=("Arial", 9, "bold"),
                anchor=anchor
            )

    total_height = max(row_height, len(rows) * row_height)
    gantt_canvas.configure(
        scrollregion=(0, 0, canvas_width, total_height)
    )
    gantt_canvas.yview_moveto(0)


# RUN SIMULATION
def run_simulation():
    global last_run_algorithm

    if not processes:
        messagebox.showerror(
            "Error",
            "Please add at least one process."
        )
        return

    selected = algorithm_var.get().split(" (")[0]

    # Placeholder check
    if selected == "Select Algorithm":
        messagebox.showerror(
            "Algorithm Required",
            "Please select a scheduling algorithm first."
        )
        return

    # Priority is required ONLY for Priority Scheduling
    if selected == "Priority Scheduling":
        for p in processes:
            if p["priority"] == 0:
                messagebox.showwarning(
                    "Missing Priority",
                    f"Please enter a Priority for Process {p['pid']}."
                )
                return

    # Create fresh data
    data = [
        {
            "pid": p["pid"],
            "at": p["at"],
            "bt": p["bt"],
            "priority": p["priority"]
        }
        for p in processes
    ]

    # Select algorithm
    if selected == "FCFS":
        results, gantt = fcfs(data)

    elif selected == "SJF":
        results, gantt = sjf(data)

    elif selected == "SRTF":
        results, gantt = srtf(data)

    elif selected == "Priority Scheduling":
        results, gantt = priority_scheduling(data)

    else:
        messagebox.showerror(
            "Error",
            "Invalid scheduling algorithm."
        )
        return

    # Update the heading and columns without changing the results layout.
    # Priority is shown only for Priority Scheduling.
    if selected == "Priority Scheduling":
        result_frame.config(text=" Priority Scheduling Results ")
        result_columns = ("PID", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT")
    else:
        result_frame.config(text=f" {selected} Scheduling Results ")
        result_columns = ("PID", "AT", "BT", "CT", "TAT", "WT", "RT")

    result_table.configure(columns=result_columns)
    for col in result_columns:
        result_table.heading(col, text=col)
        result_table.column(col, width=70, minwidth=45, anchor="center", stretch=True)

    # Clear old results
    for item in result_table.get_children():
        result_table.delete(item)

    total_wt = 0
    total_tat = 0
    total_rt = 0

    # Sort by Process ID
    results = sorted(
        results,
        key=lambda x: x["pid"]
    )

    # Display results
    for i, p in enumerate(results):

        result_table.insert(
            "",
            "end",
            values=(
                (
                    p["pid"], p["at"], p["bt"], p["priority"],
                    p["ct"], p["tat"], p["wt"], p["rt"]
                )
                if selected == "Priority Scheduling"
                else (
                    p["pid"], p["at"], p["bt"],
                    p["ct"], p["tat"], p["wt"], p["rt"]
                )
            ),
            tags=(
                "even"
                if i % 2 == 0
                else "odd",
            )
        )

        total_wt += p["wt"]
        total_tat += p["tat"]
        total_rt += p["rt"]

    count = len(results)

    # Average WT
    avg_wt_label.config(
        text=f"Average WT: {total_wt / count:.2f}"
    )

    # Average TAT
    avg_tat_label.config(
        text=f"Average TAT: {total_tat / count:.2f}"
    )

    # Average RT
    avg_rt_label.config(
        text=f"Average RT: {total_rt / count:.2f}"
    )

    draw_gantt(gantt)
    last_run_algorithm = selected

# ALGORITHM COMPARISON
def compare_algorithms():
    if not processes:
        messagebox.showerror(
            "Error",
            "Please add at least one process before comparing algorithms."
        )
        return

    for p in processes:
        if p["priority"] == 0:
            messagebox.showwarning(
                "Missing Priority",
                f"Please enter a Priority for Process {p['pid']} "
                "before comparing all algorithms."
            )
            return

    algorithms = [
        ("FCFS", fcfs),
        ("SJF", sjf),
        ("SRTF", srtf),
        ("Priority Scheduling", priority_scheduling)
    ]

    comparison_results = []

    for algorithm_name, algorithm_function in algorithms:
        data = [
            {
                "pid": p["pid"],
                "at": p["at"],
                "bt": p["bt"],
                "priority": p["priority"]
            }
            for p in processes
        ]

        results, gantt = algorithm_function(data)
        count = len(results)
        comparison_results.append((
            algorithm_name,
            sum(p["wt"] for p in results) / count,
            sum(p["tat"] for p in results) / count,
            sum(p["rt"] for p in results) / count
        ))

    comparison_window = tk.Toplevel(root)
    comparison_window.title("CPU Scheduling Algorithm Comparison")
    comparison_window.geometry("760x390")
    comparison_window.configure(bg=BG)
    comparison_window.transient(root)

    tk.Label(
        comparison_window,
        text="CPU SCHEDULING ALGORITHM COMPARISON",
        font=("Arial", 15, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(pady=(15, 5))

    tk.Label(
        comparison_window,
        text="All four algorithms use the same process inputs.",
        font=("Arial", 9),
        bg=BG,
        fg=NAVY
    ).pack(pady=(0, 12))

    frame = tk.Frame(comparison_window, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=18, pady=5)

    columns = ("Algorithm", "Average WT", "Average TAT", "Average RT")
    table = ttk.Treeview(frame, columns=columns, show="headings", height=4)

    for col in columns:
        table.heading(col, text=col)
        table.column(col, width=165 if col == "Algorithm" else 145, anchor="center")

    table.pack(fill="both", expand=True, padx=8, pady=8)

    for row in comparison_results:
        table.insert("", "end", values=(
            row[0], f"{row[1]:.2f}", f"{row[2]:.2f}", f"{row[3]:.2f}"
        ))

    best_wt = min(comparison_results, key=lambda x: x[1])
    best_tat = min(comparison_results, key=lambda x: x[2])
    best_rt = min(comparison_results, key=lambda x: x[3])

    summary_text = (
        f"Lowest Average WT: {best_wt[0]} ({best_wt[1]:.2f})   |   "
        f"Lowest Average TAT: {best_tat[0]} ({best_tat[2]:.2f})   |   "
        f"Lowest Average RT: {best_rt[0]} ({best_rt[3]:.2f})"
    )

    tk.Label(
        comparison_window,
        text=summary_text,
        font=("Arial", 9, "bold"),
        bg=BG,
        fg=NAVY,
        wraplength=710,
        justify="center"
    ).pack(pady=12)

    tk.Button(
        comparison_window,
        text="Close",
        command=comparison_window.destroy,
        bg=GOLD,
        fg=NAVY,
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=20
    ).pack(pady=(0, 12))


# TITLE
title = tk.Label(
    root,
    text="CPU SCHEDULING SIMULATOR",
    font=("Arial", 20, "bold"),
    bg=BG,
    fg=NAVY
)
title.pack(pady=10)

# TOP FRAME
top_frame = tk.Frame(
    root,
    bg=BG
)
top_frame.pack(
    fill="x",
    padx=15
)

# PROCESS INPUT
input_frame = tk.LabelFrame(
    top_frame,
    text=" Process Input ",
    font=("Arial", 11, "bold"),
    bg=WHITE,
    fg=NAVY,
    padx=10,
    pady=8
)
input_frame.pack(
    side="left",
    fill="y",
    padx=(0, 10)
)

def create_label(frame, text, row):
    tk.Label(
        frame,
        text=text,
        bg=WHITE,
        fg=NAVY,
        font=("Arial", 9, "bold")
    ).grid(
        row=row,
        column=0,
        sticky="w",
        pady=3
    )

create_label(input_frame, "Process ID", 0)
create_label(input_frame, "Arrival Time", 1)
create_label(input_frame, "Burst Time", 2)
create_label(input_frame, "Priority", 3)

# Process ID is displayed as plain text and generated automatically.
next_pid_var = tk.StringVar(value="P1")
pid_display = tk.Label(
    input_frame,
    textvariable=next_pid_var,
    width=15,
    anchor="w",
    bg=WHITE,
    fg=NAVY,
    font=("Arial", 9)
)
pid_display.grid(row=0, column=1, pady=3, sticky="w")

at_entry = tk.Entry(input_frame, width=15, relief="solid")
at_entry.grid(row=1, column=1, pady=3)

bt_entry = tk.Entry(input_frame, width=15, relief="solid")
bt_entry.grid(row=2, column=1, pady=3)

priority_entry = tk.Entry(input_frame, width=15, relief="solid")
priority_entry.grid(row=3, column=1, pady=3)

add_button = tk.Button(
    input_frame,
    text="Add Process",
    command=add_process,
    bg=GOLD,
    fg=NAVY,
    font=("Arial", 9, "bold"),
    relief="flat",
    padx=10
)
add_button.grid(
    row=4,
    column=0,
    columnspan=2,
    pady=8
)

# PROCESS TABLE
process_frame = tk.LabelFrame(
    top_frame,
    text=" Processes ",
    font=("Arial", 11, "bold"),
    bg=WHITE,
    fg=NAVY
)
process_frame.pack(
    side="left",
    fill="both",
    expand=True
)

process_table = ttk.Treeview(
    process_frame,
    columns=(
        "PID",
        "AT",
        "BT",
        "Priority"
    ),
    show="headings",
    height=6
)

for col in (
    "PID",
    "AT",
    "BT",
    "Priority"
):

    process_table.heading(
        col,
        text=col
    )

    process_table.column(
        col,
        width=80,
        anchor="center"
    )

process_table.pack(
    fill="both",
    expand=True,
    padx=5,
    pady=5
)

# Edit Arrival Time, Burst Time, and Priority by double-clicking a cell.
active_cell_editor = None

def invalidate_results_after_edit():
    """Remove results that no longer match the edited process inputs."""
    result_frame.config(text=" Scheduling Results ")
    default_columns = ("PID", "AT", "BT", "CT", "TAT", "WT", "RT")
    result_table.configure(columns=default_columns)
    for col in default_columns:
        result_table.heading(col, text=col)
        result_table.column(col, width=70, minwidth=45, anchor="center", stretch=True)
    global last_run_algorithm
    last_run_algorithm = None
    for item in result_table.get_children():
        result_table.delete(item)
    gantt_canvas.delete("all")
    avg_wt_label.config(text="Average WT: 0.00")
    avg_tat_label.config(text="Average TAT: 0.00")
    avg_rt_label.config(text="Average RT: 0.00")
    algorithm_var.set("Select Algorithm")

def edit_process_cell(event):
    global active_cell_editor
    if active_cell_editor is not None:
        active_cell_editor.destroy()
        active_cell_editor = None

    region = process_table.identify("region", event.x, event.y)
    if region != "cell":
        return

    row_id = process_table.identify_row(event.y)
    column_id = process_table.identify_column(event.x)
    if not row_id or column_id not in ("#2", "#3", "#4"):
        return  # Process ID is not editable.

    column_index = int(column_id[1:]) - 1
    column_name = ("PID", "AT", "BT", "Priority")[column_index]
    bounds = process_table.bbox(row_id, column_id)
    if not bounds:
        return
    x, y, width, height = bounds
    old_value = process_table.set(row_id, column_name)

    editor = tk.Entry(process_table, justify="center")
    editor.insert(0, old_value)
    editor.select_range(0, tk.END)
    editor.place(x=x, y=y, width=width, height=height)
    editor.focus_set()
    active_cell_editor = editor

    def save_edit(_event=None):
        global active_cell_editor
        if active_cell_editor is not editor:
            return
        new_text = editor.get().strip()
        try:
            new_value = int(new_text)
            if (column_name == "AT" and new_value < 0) or (column_name == "BT" and new_value <= 0) or (column_name == "Priority" and new_value < 0):
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Arrival Time must be 0 or higher.\n"
                "Burst Time must be greater than 0.\n"
                "Priority must be 0 or higher."
            )
            editor.focus_set()
            return "break"

        process_table.set(row_id, column_name, str(new_value))
        process = next((item for item in processes if item["pid"] == row_id), None)
        if process is not None:
            key = {"AT": "at", "BT": "bt", "Priority": "priority"}[column_name]
            process[key] = new_value
            invalidate_results_after_edit()
        editor.destroy()
        active_cell_editor = None
        return "break"

    def cancel_edit(_event=None):
        global active_cell_editor
        if active_cell_editor is editor:
            editor.destroy()
            active_cell_editor = None
        return "break"

    editor.bind("<Return>", save_edit)
    editor.bind("<FocusOut>", save_edit)
    editor.bind("<Escape>", cancel_edit)

process_table.bind("<Double-1>", edit_process_cell)

# ALGORITHM SELECTION
algorithm_frame = tk.Frame(
    root,
    bg=BG
)
algorithm_frame.pack(
    fill="x",
    padx=15,
    pady=8
)

tk.Label(
    algorithm_frame,
    text="Algorithm:",
    bg=BG,
    fg=NAVY,
    font=("Arial", 10, "bold")
).pack(
    side="left",
    padx=(0, 5)
)

# Option Menu
algorithm_menu = tk.OptionMenu(
    algorithm_frame,
    algorithm_var,
    "Select Algorithm",
    "FCFS (First-Come, First-Served)",
    "SJF (Shortest Job First)",
    "SRTF (Shortest Remaining Time First)",
    "Priority Scheduling"
)

algorithm_menu.config(
    width=38,
    bg=WHITE,
    fg=NAVY,
    activebackground=GOLD,
    activeforeground=NAVY,
    font=("Arial", 9, "bold"),
    relief="solid",
    bd=1,
    highlightthickness=0
)

algorithm_menu["menu"].config(
    bg=WHITE,
    fg=NAVY,
    activebackground=GOLD,
    activeforeground=NAVY,
    font=("Arial", 9)
)

algorithm_menu.pack(
    side="left"
)

# RUN BUTTON
run_button = tk.Button(
    algorithm_frame,
    text="Run Simulation",
    command=run_simulation,
    bg=NAVY,
    fg=WHITE,
    font=("Arial", 9, "bold"),
    relief="flat",
    padx=15
)
run_button.pack(
    side="left",
    padx=8
)

# CLEAR BUTTON
clear_button = tk.Button(
    algorithm_frame,
    text="Clear",
    command=clear_all,
    bg=GOLD,
    fg=NAVY,
    font=("Arial", 9, "bold"),
    relief="flat",
    padx=15
)
clear_button.pack(
    side="left"
)

# COMPARE ALGORITHMS BUTTON
compare_button = tk.Button(
    algorithm_frame,
    text="Compare Algorithms",
    command=compare_algorithms,
    bg=NAVY,
    fg=WHITE,
    font=("Arial", 9, "bold"),
    relief="flat",
    padx=12
)
compare_button.pack(
    side="left",
    padx=8
)

# BOTTOM FRAME
bottom_frame = tk.Frame(
    root,
    bg=BG
)
bottom_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=5
)

# GANTT CHART
gantt_frame = tk.LabelFrame(
    bottom_frame,
    text=" Gantt Chart ",
    font=("Arial", 11, "bold"),
    bg=WHITE,
    fg=NAVY
)
gantt_frame.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 10)
)

gantt_canvas = tk.Canvas(
    gantt_frame,
    bg=WHITE,
    height=150,
    highlightthickness=0
)
gantt_scrollbar = ttk.Scrollbar(
    gantt_frame,
    orient="vertical",
    command=gantt_canvas.yview
)
gantt_canvas.configure(yscrollcommand=gantt_scrollbar.set)

gantt_canvas.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(5, 0),
    pady=5
)

gantt_scrollbar.pack(
    side="right",
    fill="y",
    pady=5
)

# RESULTS
result_frame = tk.LabelFrame(
    bottom_frame,
    text=" Scheduling Results ",
    font=("Arial", 11, "bold"),
    bg=WHITE,
    fg=NAVY
)
result_frame.pack(
    side="left",
    fill="both",
    expand=True
)

columns = (
    "PID",
    "AT",
    "BT",
    "CT",
    "TAT",
    "WT",
    "RT"
)

result_table = ttk.Treeview(
    result_frame,
    columns=columns,
    show="headings",
    height=7
)

for col in columns:
    result_table.heading(
        col,
        text=col
    )

    result_table.column(
        col,
        width=70,
        minwidth=45,
        anchor="center",
        stretch=True
    )

result_table.pack(
    fill="both",
    expand=True,
    padx=5,
    pady=5
)

# TABLE STYLE
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview.Heading",
    background=NAVY,
    foreground=WHITE,
    font=("Arial", 9, "bold")
)

style.configure(
    "Treeview",
    background=WHITE,
    foreground=NAVY,
    rowheight=25,
    fieldbackground=WHITE,
    font=("Arial", 9)
)

style.map(
    "Treeview",
    background=[
        ("selected", GOLD)
    ],
    foreground=[
        ("selected", NAVY)
    ]
)

result_table.tag_configure(
    "even",
    background=WHITE
)

result_table.tag_configure(
    "odd",
    background=LIGHT_GREY
)

# AVERAGES
average_frame = tk.Frame(
    result_frame,
    bg=WHITE
)
average_frame.pack(
    fill="x",
    pady=5
)

avg_wt_label = tk.Label(
    average_frame,
    text="Average WT: 0.00",
    bg=WHITE,
    fg=NAVY,
    font=("Arial", 9, "bold")
)
avg_wt_label.pack(
    side="left",
    padx=10
)

avg_tat_label = tk.Label(
    average_frame,
    text="Average TAT: 0.00",
    bg=WHITE,
    fg=NAVY,
    font=("Arial", 9, "bold")
)
avg_tat_label.pack(
    side="left",
    padx=10
)

avg_rt_label = tk.Label(
    average_frame,
    text="Average RT: 0.00",
    bg=WHITE,
    fg=NAVY,
    font=("Arial", 9, "bold")
)
avg_rt_label.pack(
    side="left",
    padx=10
)

# START PROGRAM
root.mainloop()
