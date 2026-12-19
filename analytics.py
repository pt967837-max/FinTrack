import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from database import DB_PATH


def load_data():
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query("SELECT * FROM transactions", conn)
    finally:
        conn.close()


def _expenses(df):
    return df[df["transaction_type"] == "expense"].copy()


def _with_month(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")
    return df


def _monthly_totals(df):
    """Month x (income, expense) table; both columns always present."""
    df = _with_month(df)
    monthly = df.groupby(["month", "transaction_type"])["amount"].sum().unstack(fill_value=0)
    return monthly.reindex(columns=["income", "expense"], fill_value=0)


def _finish_chart(filename):
    """Save first, then show (show() closes the figure, so saving after it gives a blank image)."""
    plt.savefig(filename)
    plt.show()
    plt.close()


# ---------- text reports ----------

def basic_summary():
    df = load_data()

    print("\nAll Transactions:")
    print(df)

    print("\nTotal Income:")
    print(df[df["transaction_type"] == "income"]["amount"].sum())

    print("\nTotal Expenses:")
    print(df[df["transaction_type"] == "expense"]["amount"].sum())


def expenses_by_category():
    expenses = _expenses(load_data())

    print("\nExpenses by Category:")
    print(expenses.groupby("category")["amount"].sum())


def highest_spending_category():
    expenses = _expenses(load_data())
    category_totals = expenses.groupby("category")["amount"].sum()

    if category_totals.empty:
        print("No expenses found.")
        return

    print("Highest spending category:", category_totals.idxmax())
    print("Amount spent:", category_totals.max())


def highest_expenses():
    expenses = _expenses(load_data())
    print(expenses.sort_values(by="amount", ascending=False))


def top_expenses(n=3):
    expenses = _expenses(load_data())

    # sort FIRST, then take the top n
    top = expenses.sort_values(by="amount", ascending=False).head(n)

    print(f"\nTop {n} Expenses:")
    print(top)


def average_expense():
    expenses = _expenses(load_data())

    if expenses.empty:
        print("No expenses found.")
        return

    print("Average expense amount:", expenses["amount"].mean())


def number_of_expense_transactions():
    expenses = _expenses(load_data())
    print("Total number of expense transactions:", expenses["amount"].count())


def monthly_summary():
    df = load_data()

    if df.empty:
        print("No transactions found.")
        return

    print("\nMonthly Financial Summary:")
    print(_monthly_totals(df))


def monthly_savings():
    df = load_data()

    if df.empty:
        print("No transactions found.")
        return

    monthly = _monthly_totals(df)
    monthly["savings"] = monthly["income"] - monthly["expense"]

    print("\nMonthly Savings:")
    print(monthly[["savings"]])


def average_transaction():
    df = load_data()

    if df.empty:
        print("No transactions found.")
        return

    print("Average transaction amount:", np.mean(df["amount"].to_numpy()))


def expense_std():
    amounts = _expenses(load_data())["amount"].to_numpy()

    if len(amounts) < 2:
        print("Need at least 2 expenses to compute a standard deviation.")
        return

    # ddof=1 -> sample standard deviation
    print("Standard deviation:", np.std(amounts, ddof=1))


def highest_expense_month():
    expenses = _expenses(load_data())

    if expenses.empty:
        print("No expenses found.")
        return

    monthly_expenses = _with_month(expenses).groupby("month")["amount"].sum()

    print("Highest expense month:", monthly_expenses.idxmax())
    print("Total expenses:", monthly_expenses.max())


def total_savings():
    df = load_data()

    total_income = df[df["transaction_type"] == "income"]["amount"].sum()
    total_expenses = df[df["transaction_type"] == "expense"]["amount"].sum()

    print("Total Savings:", total_income - total_expenses)


# ---------- charts ----------

def expense_pie_chart():
    expenses = _expenses(load_data())
    category_totals = expenses.groupby("category")["amount"].sum()

    if category_totals.empty:
        print("No expenses found.")
        return

    plt.figure(figsize=(8, 8))
    plt.pie(category_totals, labels=category_totals.index, autopct="%1.1f%%")
    plt.title("Expense Distribution")

    _finish_chart("expense_distribution.png")


def monthly_expense_chart():
    expenses = _expenses(load_data())

    if expenses.empty:
        print("No expenses found.")
        return

    monthly = _with_month(expenses).groupby("month")["amount"].sum()

    plt.figure(figsize=(10, 5))
    plt.plot(monthly.index.astype(str), monthly.values, marker="o")
    plt.xlabel("Month")
    plt.ylabel("Expenses (₹)")
    plt.title("Monthly Expenses")
    plt.xticks(rotation=45)
    plt.tight_layout()

    _finish_chart("monthly_expenses.png")


def income_expense_chart():
    df = load_data()

    summary = df.groupby("transaction_type")["amount"].sum()
    income = summary.get("income", 0)
    expenses = summary.get("expense", 0)

    plt.figure(figsize=(7, 5))
    plt.bar(["Income", "Expenses"], [income, expenses])
    plt.ylabel("Amount (₹)")
    plt.title("Income vs Expenses")

    _finish_chart("income_expense.png")


def top_expense_categories_chart(n=5):
    expenses = _expenses(load_data())
    top_categories = expenses.groupby("category")["amount"].sum().nlargest(n)

    if top_categories.empty:
        print("No expenses found.")
        return

    plt.figure(figsize=(10, 5))
    plt.bar(top_categories.index, top_categories.values)
    plt.xlabel("Category")
    plt.ylabel("Total Expenses (₹)")
    plt.title(f"Top {n} Expense Categories")
    plt.xticks(rotation=45)
    plt.tight_layout()

    _finish_chart("top_expense_categories.png")
