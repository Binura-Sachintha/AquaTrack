import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, date
import os

# File to save data
DATA_FILE = "aqua_data.txt"

# Global state
daily_goal = 0
total_intake = 0
intake_logs = []

# Dark mode colors
BG_COLOR = "#222222"
FG_COLOR = "#eeeeee"
BTN_COLOR = "#444444"
ENTRY_BG = "#333333"
ENTRY_FG = "#ffffff"
PROGRESS_COLOR = "#4caf50"

# ========== Data Persistence Functions ==========
def save_data():
    with open(DATA_FILE, "w") as f:
        f.write(f"{daily_goal}\n")
        f.write(f"{total_intake}\n")
        for amount, time in intake_logs:
            f.write(f"{amount},{time}\n")

def load_data():
    global daily_goal, total_intake, intake_logs
    if not os.path.exists(DATA_FILE):
        return
    with open(DATA_FILE, "r") as f:
        lines = f.readlines()
        if len(lines) < 2:
            return
        try:
            file_date = None
            # Optional: could store date in file for daily reset
            # For now, we just load if file exists
            daily_goal = int(lines[0].strip())
            total_intake = int(lines[1].strip())
            intake_logs.clear()
            for line in lines[2:]:
                amount, time = line.strip().split(",")
                intake_logs.append((int(amount), time))
        except Exception as e:
            print("Error loading data:", e)

# ========== Core Functions ==========
def set_goal():
    global daily_goal
    try:
        goal = int(goal_entry.get())
        if goal <= 0:
            raise ValueError("Goal must be positive")
        daily_goal = goal
        progress_bar["maximum"] = daily_goal
        update_progress()
        save_data()
        messagebox.showinfo("Success", f"Daily goal set to {daily_goal} ml")
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter a positive integer for the goal")

def log_intake():
    global total_intake
    try:
        amount = int(intake_entry.get())
        if amount <= 0:
            raise ValueError("Amount must be positive")
        time = datetime.now().strftime("%H:%M")
        intake_logs.append((amount, time))
        total_intake += amount
        update_progress()
        update_log_display()
        intake_entry.delete(0, tk.END)
        save_data()
        if daily_goal > 0 and total_intake >= daily_goal:
            messagebox.showinfo("Congrats!", "🎉 You have reached your daily water intake goal!")
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter a positive integer for intake amount")

def update_progress():
    progress_bar["value"] = total_intake
    percent = (total_intake / daily_goal) * 100 if daily_goal > 0 else 0
    progress_label.config(text=f"{total_intake} / {daily_goal} ml ({percent:.1f}%)")

def update_log_display():
    log_text.config(state=tk.NORMAL)
    log_text.delete("1.0", tk.END)
    for amount, time in intake_logs:
        log_text.insert(tk.END, f"{amount} ml at {time}\n")
    log_text.config(state=tk.DISABLED)

def reset_day():
    global total_intake, intake_logs
    if messagebox.askyesno("Reset Confirmation", "Are you sure you want to reset the daily log?"):
        total_intake = 0
        intake_logs.clear()
        update_progress()
        update_log_display()
        save_data()
        messagebox.showinfo("Reset", "Daily intake log has been reset")

# ========== Reminder Function ==========
def reminder_popup():
    messagebox.showinfo("Hydration Reminder", "💧 Time to drink some water!")
    # Schedule next reminder in 3600000 ms = 1 hour
    root.after(3600000, reminder_popup)

# ========== GUI Setup ==========
root = tk.Tk()
root.title("AquaTrack - Water Intake Tracker")
root.geometry("420x550")
root.resizable(False, False)
root.configure(bg=BG_COLOR)

# Title
title_label = tk.Label(root, text="💧 AquaTrack", font=("Arial", 18, "bold"), bg=BG_COLOR, fg=FG_COLOR)
title_label.pack(pady=10)

# Goal Frame
goal_frame = tk.Frame(root, bg=BG_COLOR)
goal_frame.pack(pady=5)

goal_label = tk.Label(goal_frame, text="Set Daily Goal (ml):", bg=BG_COLOR, fg=FG_COLOR)
goal_label.grid(row=0, column=0, padx=5)

goal_entry = tk.Entry(goal_frame, width=10, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=FG_COLOR)
goal_entry.grid(row=0, column=1, padx=5)

goal_btn = tk.Button(goal_frame, text="Set", command=set_goal, bg=BTN_COLOR, fg=FG_COLOR)
goal_btn.grid(row=0, column=2, padx=5)

# Intake Frame
intake_frame = tk.Frame(root, bg=BG_COLOR)
intake_frame.pack(pady=10)

intake_label = tk.Label(intake_frame, text="Log Intake (ml):", bg=BG_COLOR, fg=FG_COLOR)
intake_label.grid(row=0, column=0, padx=5)

intake_entry = tk.Entry(intake_frame, width=10, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=FG_COLOR)
intake_entry.grid(row=0, column=1, padx=5)

intake_btn = tk.Button(intake_frame, text="Add", command=log_intake, bg=BTN_COLOR, fg=FG_COLOR)
intake_btn.grid(row=0, column=2, padx=5)

# Progress Label and Bar
progress_label = tk.Label(root, text="0 / 0 ml (0%)", font=("Arial", 12), bg=BG_COLOR, fg=FG_COLOR)
progress_label.pack()

style = ttk.Style()
style.theme_use('clam')  # Use 'clam' theme so we can style progressbar
style.configure("green.Horizontal.TProgressbar", troughcolor=BG_COLOR, background=PROGRESS_COLOR)
progress_bar = ttk.Progressbar(root, orient="horizontal", length=300, mode="determinate", style="green.Horizontal.TProgressbar")
progress_bar.pack(pady=10)

# Logged Intake Text Box (read-only)
log_label = tk.Label(root, text="Logged Intakes:", bg=BG_COLOR, fg=FG_COLOR)
log_label.pack()

log_text = tk.Text(root, height=10, width=50, state=tk.DISABLED, bg=ENTRY_BG, fg=ENTRY_FG)
log_text.pack(pady=5)

# Reset Button
reset_btn = tk.Button(root, text="🔄 Reset Day", command=reset_day, bg="#aa2222", fg="white")
reset_btn.pack(pady=10)

# Load previous data if exists
load_data()
update_progress()
update_log_display()

# Start the hourly reminder popup after 1 hour (3600000 ms)
root.after(3600000, reminder_popup)

root.mainloop()
