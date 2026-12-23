"""
Database Viewer Utility for Smart Expense Tracker.
Run this script to display registered users, active sessions, and transactions
stored inside expense_tracker.db (useful for viva/teacher demonstration).
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expense_tracker.db")


def show_database():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database file not found at: {DB_PATH}")
        return

    print("=" * 75)
    print(f"DATABASE FILE LOCATION: {DB_PATH}")
    print("=" * 75)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # 1. List all tables
    tables = [r["name"] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    print(f"\nTables in Database ({len(tables)}): {', '.join(tables)}")

    # 2. Show Registered Users
    print("\n--- 1. REGISTERED USERS (Table: users) ---")
    users = cur.execute("SELECT id, full_name, email, password_hash, created_at FROM users").fetchall()
    if not users:
        print("  (No users registered yet. Register on the website to see rows here!)")
    else:
        for u in users:
            pwd_preview = u["password_hash"][:28] + "..."
            print(f"  ID: {u['id']} | Name: {u['full_name']} | Email: {u['email']} | Hash: {pwd_preview} | Created: {u['created_at']}")

    # 3. Show Active Sessions
    print("\n--- 2. ACTIVE LOGIN SESSIONS (Table: sessions) ---")
    sessions = cur.execute("SELECT token, user_id, created_at, expires_at FROM sessions").fetchall()
    if not sessions:
        print("  (No active sessions)")
    else:
        for s in sessions:
            tok_preview = s["token"][:18] + "..."
            print(f"  User ID: {s['user_id']} | Token: {tok_preview} | Expires: {s['expires_at']}")

    # 4. Show Transactions Summary per User
    print("\n--- 3. TRANSACTIONS SUMMARY (Table: transactions) ---")
    tx_summary = cur.execute("""
        SELECT user_id, COUNT(*) as total_tx, COALESCE(SUM(amount), 0) as total_amt
        FROM transactions GROUP BY user_id
    """).fetchall()
    if not tx_summary:
        print("  (No transactions recorded yet)")
    else:
        for row in tx_summary:
            print(f"  User ID: {row['user_id']} | Transactions: {row['total_tx']} | Total Volume: Rs.{row['total_amt']:.2f}")

    conn.close()
    print("\n" + "=" * 75)


if __name__ == "__main__":
    show_database()
