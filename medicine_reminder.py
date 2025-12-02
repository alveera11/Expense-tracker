import tkinter as tk
from tkinter import messagebox
import sqlite3
import threading
import time
from datetime import datetime
import pygame

# ------------------------- DATABASE SETUP --------------------------
def create_table():
    conn = sqlite3.connect('medicines.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    ''')
    conn.commit()
    conn.close()

create_table()

# ------------------------- ADD MEDICINE --------------------------
def add_medicine():
    name = med_name_entry.get()
    time_str = med_time_entry.get()

    if not name or not time_str:
        messagebox.showwarning("Input Error", "Please fill all fields!")
        return

    conn = sqlite3.connect('medicines.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO medicines (name, time) VALUES (?, ?)", (name, time_str))
    conn.commit()
    conn.close()
    messagebox.showinfo("Success", f"Medicine '{name}' added for {time_str}")
    med_name_entry.delete(0, tk.END)
    med_time_entry.delete(0, tk.END)
    load_medicines()

# ------------------------- LOAD MEDICINES --------------------------
def load_medicines():
    conn = sqlite3.connect('medicines.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name, time, status FROM medicines")
    rows = cursor.fetchall()
    conn.close()

    listbox.delete(0, tk.END)
    for row in rows:
        listbox.insert(tk.END, f"{row[0]} - {row[1]} - {row[2]}")

# ------------------------- SOUND ALERT --------------------------
def play_alert_sound():
    pygame.mixer.init()
    pygame.mixer.music.load("alert.mp3")  # ensure this file exists in the same folder
    pygame.mixer.music.play()
    time.sleep(5)
    pygame.mixer.music.stop()

# ------------------------- RESET STATUS DAILY --------------------------
def reset_status_daily():
    conn = sqlite3.connect('medicines.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE medicines SET status='Pending'")
    conn.commit()
    conn.close()

# ------------------------- CHECK REMINDERS --------------------------
def check_reminders():
    while True:
        now = datetime.now().strftime("%H:%M")

        conn = sqlite3.connect('medicines.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name, time FROM medicines WHERE status='Pending'")
        rows = cursor.fetchall()

        for row in rows:
            if now == row[1]:
                messagebox.showinfo("Medicine Reminder", f"Time to take: {row[0]}")
                play_alert_sound()
                cursor.execute("UPDATE medicines SET status='Taken' WHERE name=?", (row[0],))
                conn.commit()

        conn.close()
        time.sleep(60)

# ------------------------- SCHEDULER THREAD --------------------------
def start_scheduler():
    while True:
        reset_status_daily()   # Resets every check interval
        check_reminders()

# ------------------------- UI --------------------------
root = tk.Tk()
root.title("💊 Medicine Reminder App")
root.geometry("400x450")

tk.Label(root, text="Medicine Name:").pack(pady=5)
med_name_entry = tk.Entry(root, width=30)
med_name_entry.pack(pady=5)

tk.Label(root, text="Time (HH:MM, 24-hr):").pack(pady=5)
med_time_entry = tk.Entry(root, width=30)
med_time_entry.pack(pady=5)

tk.Button(root, text="Add Medicine", command=add_medicine, bg="lightblue").pack(pady=10)
tk.Button(root, text="Refresh List", command=load_medicines, bg="lightgreen").pack(pady=5)

listbox = tk.Listbox(root, width=50, height=10)
listbox.pack(pady=10)

load_medicines()

# Run the scheduler in a thread
threading.Thread(target=check_reminders, daemon=True).start()

root.mainloop()
