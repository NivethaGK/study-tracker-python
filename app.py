import csv
import sqlite3
import matplotlib.pyplot as plt
from colorama import Fore, Style

DB_PATH = "../data/study_logs.db"

# ---------------------------------------------------
# Utility: Safe integer input
# ---------------------------------------------------
def input_int(prompt, min_val=None, max_val=None):
    while True:
        value = input(prompt).strip()
        if not value.isdigit():
            print("❌ Please enter a valid number.")
            continue

        value = int(value)

        if min_val is not None and value < min_val:
            print(f"❌ Value must be at least {min_val}.")
            continue

        if max_val is not None and value > max_val:
            print(f"❌ Value must be at most {max_val}.")
            continue

        return value

# ---------------------------------------------------
# Export to CSV
# ---------------------------------------------------
def export_to_csv():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM study_sessions")
    rows = cursor.fetchall()

    if not rows:
        print("No data available to export.")
        conn.close()
        return

    with open("study_export.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Subject", "Minutes", "Difficulty", "Notes", "Date"])
        writer.writerows(rows)

    conn.close()
    print(Fore.GREEN + "✔ Data exported to study_export.csv" + Style.RESET_ALL)

# ---------------------------------------------------
# Graphs
# ---------------------------------------------------
def graph_daily_study():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT date, SUM(minutes) FROM study_sessions GROUP BY date")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No data available.")
        return

    dates = [r[0] for r in rows]
    minutes = [r[1] for r in rows]

    plt.plot(dates, minutes, marker="o")
    plt.title("Daily Study Time")
    plt.xlabel("Date")
    plt.ylabel("Minutes")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def graph_subject_wise():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT subject, SUM(minutes) FROM study_sessions GROUP BY subject")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No data available.")
        return

    subjects = [r[0] for r in rows]
    minutes = [r[1] for r in rows]

    plt.bar(subjects, minutes)
    plt.title("Subject-wise Study Time")
    plt.xlabel("Subject")
    plt.ylabel("Minutes")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# ---------------------------------------------------
# CRUD Operations
# ---------------------------------------------------
def add_session():
    subject = input("Enter subject: ")
    minutes = input_int("Minutes studied: ", 1)
    difficulty = input_int("Difficulty (1-5): ", 1, 5)
    notes = input("Enter notes: ")
    date = input("Enter date (YYYY-MM-DD): ")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO study_sessions (subject, minutes, difficulty, notes, date)
        VALUES (?, ?, ?, ?, ?)
    """, (subject, minutes, difficulty, notes, date))

    conn.commit()
    conn.close()
    print(Fore.BLUE + "✔ Study session added!" + Style.RESET_ALL)

def view_sessions():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM study_sessions")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No sessions found.")
        return

    print("\n--- All Study Sessions ---")
    for r in rows:
        print(f"ID:{r[0]} | {r[1]} | {r[2]} mins | Diff:{r[3]} | {r[4]} | {r[5]}")
    print("--------------------------")

def delete_session():
    view_sessions()
    session_id = input("Enter ID to delete: ").strip()

    if not session_id.isdigit():
        print("Invalid ID.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM study_sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()

    print(Fore.RED + "❌ Session deleted!" + Style.RESET_ALL)

def edit_session():
    view_sessions()
    edit_id = input("Enter ID to edit: ").strip()

    if not edit_id.isdigit():
        print("Invalid ID.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_sessions WHERE id = ?", (edit_id,))
    row = cursor.fetchone()

    if not row:
        print("Session not found.")
        conn.close()
        return

    print("Leave blank to keep old value.")

    new_subject = input("New subject: ").strip()
    new_minutes = input("New minutes: ").strip()
    new_difficulty = input("New difficulty (1-5): ").strip()
    new_notes = input("New notes: ").strip()
    new_date = input("New date (YYYY-MM-DD): ").strip()

    subject = new_subject if new_subject else row[1]
    minutes = int(new_minutes) if new_minutes.isdigit() else row[2]
    difficulty = int(new_difficulty) if new_difficulty.isdigit() else row[3]
    notes = new_notes if new_notes else row[4]
    date = new_date if new_date else row[5]

    cursor.execute("""
        UPDATE study_sessions
        SET date=?, subject=?, minutes=?, difficulty=?, notes=?
        WHERE id=?
    """, (date, subject, minutes, difficulty, notes, edit_id))

    conn.commit()
    conn.close()
    print(Fore.GREEN + "✔ Session updated!" + Style.RESET_ALL)

# ---------------------------------------------------
# Analytics
# ---------------------------------------------------
def total_study_time():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(minutes) FROM study_sessions")
    total = cursor.fetchone()[0]
    conn.close()

    print(f"📊 Total Study Time: {total or 0} minutes")

def subject_wise_time():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT subject, SUM(minutes) FROM study_sessions GROUP BY subject")
    rows = cursor.fetchall()
    conn.close()

    for r in rows:
        print(f"{r[0]}: {r[1]} minutes")

def average_difficulty():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(difficulty) FROM study_sessions")
    avg = cursor.fetchone()[0]
    conn.close()

    print(f"📈 Average Difficulty: {round(avg,2) if avg else 0}/5")

# ---------------------------------------------------
# Menu
# ---------------------------------------------------
def menu():
    while True:
        print("\n📘 STUDY TRACKER MENU")
        print("1. Add Session")
        print("2. View Sessions")
        print("3. Edit Session")
        print("4. Delete Session")
        print("5. Total Study Time")
        print("6. Subject-wise Time")
        print("7. Average Difficulty")
        print("8. Export to CSV")
        print("9. Daily Graph")
        print("10. Subject Graph")
        print("11. Exit")

        choice = input("Choose: ")

        if choice == "1": add_session()
        elif choice == "2": view_sessions()
        elif choice == "3": edit_session()
        elif choice == "4": delete_session()
        elif choice == "5": total_study_time()
        elif choice == "6": subject_wise_time()
        elif choice == "7": average_difficulty()
        elif choice == "8": export_to_csv()
        elif choice == "9": graph_daily_study()
        elif choice == "10": graph_subject_wise()
        elif choice == "11":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

# ---------------------------------------------------
# Main
# ---------------------------------------------------
if __name__ == "__main__":
    menu()



