import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import os

# Database setup
db_path = os.path.join(os.path.dirname(__file__), "expenses.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    category TEXT,
    amount REAL,
    description TEXT
)
""")
conn.commit()

# Functions
def add_expense():
    date = date_entry.get()
    category = category_entry.get()
    amount = amount_entry.get()
    description = desc_entry.get()

    if not (date and category and amount):
        messagebox.showwarning("Input Error", "Please fill all required fields!")
        return

    # Validate date format
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror("Invalid Date", "Please use format YYYY-MM-DD!")
        return

    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Invalid Amount", "Amount must be greater than 0!")
            return
    except ValueError:
        messagebox.showerror("Invalid Input", "Amount must be a number!")
        return

    cursor.execute("INSERT INTO expenses (date, category, amount, description) VALUES (?, ?, ?, ?)",
                   (date, category, amount, description))
    conn.commit()
    load_expenses()
    clear_fields()
    messagebox.showinfo("Success", "Expense added successfully!")

def delete_expense():
    selected_item = tree.focus()
    if not selected_item:
        messagebox.showwarning("Select Item", "Please select an expense to delete!")
        return

    item_values = tree.item(selected_item, 'values')
    cursor.execute("DELETE FROM expenses WHERE id=?", (item_values[0],))
    conn.commit()
    load_expenses()
    messagebox.showinfo("Success", "Expense deleted successfully!")

def clear_fields():
    date_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

def load_expenses():
    for i in tree.get_children():
        tree.delete(i)

    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    rows = cursor.fetchall()
    total = 0
    for row in rows:
        tree.insert("", tk.END, values=row)
        total += row[3]
    total_label.config(text=f"Total Spent: ₹{total:.2f}")

def show_pie_chart():
    cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    data = cursor.fetchall()

    if not data:
        messagebox.showinfo("No Data", "No expenses found to display chart.")
        return

    categories = [row[0] for row in data]
    amounts = [row[1] for row in data]

    plt.figure(figsize=(6, 6))
    plt.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=140)
    plt.title("Expense Breakdown by Category")
    plt.show()

def show_monthly_chart():
    cursor.execute("""
        SELECT SUBSTR(date, 1, 7) AS month, SUM(amount)
        FROM expenses
        GROUP BY month
        ORDER BY month
    """)
    data = cursor.fetchall()

    if not data:
        messagebox.showinfo("No Data", "No expenses found to display chart.")
        return

    months = [row[0] for row in data]
    totals = [row[1] for row in data]

    plt.figure(figsize=(8, 5))
    plt.bar(months, totals, color="#42a5f5")
    plt.xlabel("Month (YYYY-MM)")
    plt.ylabel("Total Expense (₹)")
    plt.title("Monthly Expense Summary")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.show()

def on_closing():
    conn.close()
    root.destroy()

# GUI Setup
root = tk.Tk()
root.title("💰 Advanced Expense Tracker")
root.geometry("750x600")
root.resizable(False, False)
root.protocol("WM_DELETE_WINDOW", on_closing)

# --- Input Frame ---
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
date_entry = tk.Entry(frame)
date_entry.grid(row=0, column=1, padx=5, pady=5)
date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

tk.Label(frame, text="Category:").grid(row=0, column=2, padx=5, pady=5)
category_entry = tk.Entry(frame)
category_entry.grid(row=0, column=3, padx=5, pady=5)

tk.Label(frame, text="Amount (₹):").grid(row=1, column=0, padx=5, pady=5)
amount_entry = tk.Entry(frame)
amount_entry.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame, text="Description:").grid(row=1, column=2, padx=5, pady=5)
desc_entry = tk.Entry(frame)
desc_entry.grid(row=1, column=3, padx=5, pady=5)

add_btn = tk.Button(frame, text="Add Expense", bg="#4CAF50", fg="white", command=add_expense)
add_btn.grid(row=2, column=1, pady=10)

del_btn = tk.Button(frame, text="Delete Selected", bg="#E53935", fg="white", command=delete_expense)
del_btn.grid(row=2, column=2, pady=10)

chart_btn = tk.Button(frame, text="Pie Chart", bg="#2196F3", fg="white", command=show_pie_chart)
chart_btn.grid(row=2, column=3, pady=10)

monthly_btn = tk.Button(frame, text="Monthly Chart", bg="#9C27B0", fg="white", command=show_monthly_chart)
monthly_btn.grid(row=2, column=4, pady=10)

# --- Table Frame ---
tree_frame = tk.Frame(root)
tree_frame.pack(pady=10)

columns = ("ID", "Date", "Category", "Amount", "Description")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=14)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor=tk.CENTER, width=120)
tree.pack()

# --- Total Label ---
total_label = tk.Label(root, text="Total Spent: ₹0.00", font=("Arial", 14, "bold"), fg="#333")
total_label.pack(pady=10)

load_expenses()

root.mainloop()
