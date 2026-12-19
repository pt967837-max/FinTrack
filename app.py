import sqlite3
import uuid
from datetime import date as date_cls

import pandas as pd
import streamlit as st

import database
from database import (
    add_budget,
    delete_budget,
    get_budgets,
    get_monthly_expenses,
)

# Page configuration must come first
st.set_page_config(page_title="FinTrack", page_icon="💰", layout="wide")

INCOME_CATEGORIES = ["salary", "freelance", "business", "investment", "other"]
EXPENSE_CATEGORIES = ["food", "travel", "shopping", "entertainment",
                      "bills", "education", "healthcare", "other"]


def categories_for(transaction_type):
    return INCOME_CATEGORIES if transaction_type == "income" else EXPENSE_CATEGORIES


def show_df(data):
    """st.dataframe wrapper that works on old and new Streamlit versions."""
    try:
        st.dataframe(data, width="stretch")
    except TypeError:
        st.dataframe(data, use_container_width=True)


def load_data():
    conn = sqlite3.connect(database.DB_PATH)
    try:
        return pd.read_sql_query("SELECT * FROM transactions", conn)
    finally:
        conn.close()


def run_sql(query, params=()):
    conn = sqlite3.connect(database.DB_PATH)
    try:
        conn.execute(query, params)
        conn.commit()
    finally:
        conn.close()


# Initialize database (transactions + budgets tables)
database.init_db()

df = load_data()

# ---------------- Sidebar navigation (created first so every page can use it) ----------------
st.sidebar.title("FinTrack Menu")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Add Transaction", "Transaction History", "Analytics", "Budgets"]
)

# ---------------- Dashboard ----------------
if page == "Dashboard":

    st.title("💰 FinTrack")
    st.caption("Your personal finance dashboard")
    st.divider()

    if df.empty:
        total_income = 0
        total_expenses = 0
        total_transactions = 0
        st.info("No transactions yet. Start adding income and expenses!")
    else:
        total_income = df[df["transaction_type"] == "income"]["amount"].sum()
        total_expenses = df[df["transaction_type"] == "expense"]["amount"].sum()
        total_transactions = len(df)

    balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"₹{total_income:,.2f}")
    col2.metric("Total Expenses", f"₹{total_expenses:,.2f}")
    col3.metric("Current Balance", f"₹{balance:,.2f}")

    with st.expander("View Summary"):
        st.write(f"Total Transactions: {total_transactions}")
        st.write(f"Total Income: ₹{total_income:,.2f}")
        st.write(f"Total Expenses: ₹{total_expenses:,.2f}")
        st.write(f"Current Balance: ₹{balance:,.2f}")

    st.subheader("Recent Transactions")

    if df.empty:
        st.write("No transactions available.")
    else:
        show_df(df.sort_values("date", ascending=False).head(10))

# ---------------- Add Transaction ----------------
elif page == "Add Transaction":

    st.title("Add New Transaction")

    transaction_type = st.selectbox("Transaction Type", ["income", "expense"])

    amount = st.number_input("Amount (₹)", min_value=0.01, step=100.0)

    category = st.selectbox("Category", categories_for(transaction_type))

    date = st.date_input("Date")

    description = st.text_input("Description")

    if st.button("Save Transaction"):

        if not description.strip():
            st.error("Please enter a description.")
        else:
            run_sql(
                """
                INSERT INTO transactions
                (transaction_id, amount, category, date, description, transaction_type)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    amount,
                    category,
                    date.isoformat(),
                    description.strip(),
                    transaction_type,
                )
            )
            st.success("Transaction saved successfully!")

# ---------------- Transaction History ----------------
elif page == "Transaction History":

    st.title("Transaction History")

    if df.empty:
        st.info("No transactions available.")
    else:
        view = df.copy()

        transaction_filter = st.selectbox("Filter by Type", ["All", "Income", "Expense"])

        if transaction_filter == "Income":
            view = view[view["transaction_type"] == "income"]
        elif transaction_filter == "Expense":
            view = view[view["transaction_type"] == "expense"]

        categories = ["All"] + sorted(view["category"].dropna().unique().tolist())
        selected_category = st.selectbox("Filter by Category", categories)

        if selected_category != "All":
            view = view[view["category"] == selected_category]

        search_query = st.text_input("Search by Description")

        if search_query:
            view = view[
                view["description"].str.contains(search_query, case=False, na=False, regex=False)
            ]

        st.subheader("Filter by Date")

        if st.checkbox("Only show a specific date"):
            selected_date = st.date_input("Select Transaction Date")
            view = view[pd.to_datetime(view["date"]).dt.date == selected_date]

        view = view.sort_values("date", ascending=False)

        if view.empty:
            st.warning("No transactions match your filters.")
        else:
            show_df(view)

            transaction_ids = view["transaction_id"].tolist()
            by_id = view.set_index("transaction_id")

            def label(tid):
                row = by_id.loc[tid]
                return f"{row['date']} | {row['transaction_type']} | {row['category']} | ₹{row['amount']:,.2f} | {row['description']}"

            # ----- Delete -----
            st.subheader("Delete Transaction")

            selected_id = st.selectbox(
                "Select Transaction to Delete",
                transaction_ids,
                format_func=label,
                key="delete_transaction"
            )

            confirm_delete = st.checkbox("I'm sure I want to delete this transaction")

            if st.button("Delete Transaction"):
                if confirm_delete:
                    run_sql("DELETE FROM transactions WHERE transaction_id = ?", (selected_id,))
                    st.toast("Transaction deleted successfully!")
                    st.rerun()
                else:
                    st.warning("Tick the confirmation box first.")

            # ----- Edit -----
            st.subheader("Edit Transaction")

            edit_id = st.selectbox(
                "Select Transaction to Edit",
                transaction_ids,
                format_func=label,
                key="edit_transaction"
            )

            current = by_id.loc[edit_id]

            new_type = st.selectbox(
                "Type",
                ["income", "expense"],
                index=0 if current["transaction_type"] == "income" else 1,
                key=f"edit_type_{edit_id}"
            )

            new_amount = st.number_input(
                "New Amount",
                min_value=0.01,
                value=float(current["amount"]),
                key=f"edit_amount_{edit_id}"
            )

            options = categories_for(new_type)
            new_category = st.selectbox(
                "New Category",
                options,
                index=options.index(current["category"]) if current["category"] in options else 0,
                key=f"edit_category_{edit_id}_{new_type}"
            )

            new_date = st.date_input(
                "New Date",
                value=pd.to_datetime(current["date"]).date(),
                key=f"edit_date_{edit_id}"
            )

            new_description = st.text_input(
                "New Description",
                value=current["description"] or "",
                key=f"edit_description_{edit_id}"
            )

            if st.button("Update Transaction"):
                if not new_description.strip():
                    st.error("Description cannot be empty.")
                else:
                    run_sql(
                        """
                        UPDATE transactions
                        SET amount = ?, category = ?, date = ?,
                            description = ?, transaction_type = ?
                        WHERE transaction_id = ?
                        """,
                        (
                            new_amount,
                            new_category,
                            new_date.isoformat(),
                            new_description.strip(),
                            new_type,
                            edit_id,
                        )
                    )
                    st.toast("Transaction updated successfully!")
                    st.rerun()

# ---------------- Analytics ----------------
elif page == "Analytics":

    st.title("Analytics")

    expenses = df[df["transaction_type"] == "expense"].copy()

    tab1, tab2, tab3 = st.tabs([
        "Category Spending",
        "Monthly Expenses",
        "Income vs Expenses"
    ])

    with tab1:
        st.subheader("Expense Distribution")

        if not expenses.empty:
            st.bar_chart(expenses.groupby("category")["amount"].sum())
        else:
            st.info("No expense data available.")

    with tab2:
        st.subheader("Monthly Expenses")

        if not expenses.empty:
            expenses["month"] = pd.to_datetime(expenses["date"]).dt.to_period("M").astype(str)
            st.line_chart(expenses.groupby("month")["amount"].sum())
        else:
            st.info("No expense data available.")

    with tab3:
        st.subheader("Income vs Expenses")

        if not df.empty:
            summary = df.groupby("transaction_type")["amount"].sum()

            comparison_df = pd.DataFrame({
                "Type": ["Income", "Expenses"],
                "Amount": [summary.get("income", 0), summary.get("expense", 0)]
            })

            st.bar_chart(comparison_df.set_index("Type"))
        else:
            st.info("No data available.")

    st.divider()
    st.subheader("Recent Transactions")

    if not df.empty:
        show_df(df.sort_values("date", ascending=False).head(5))
    else:
        st.info("No transactions available.")

# ---------------- Budgets ----------------
elif page == "Budgets":

    st.title("Monthly Budgets")
    st.caption("Set spending limits for your expenses.")

    selected_month = st.date_input(
        "Select Month",
        value=date_cls.today().replace(day=1)
    ).strftime("%Y-%m")

    with st.form("budget_form"):

        budget_category = st.selectbox("Select Category", EXPENSE_CATEGORIES)

        budget_input = st.number_input(
            "Monthly Budget (₹)",
            min_value=1.0,
            step=100.0
        )

        submitted = st.form_submit_button("Save Budget")

    if submitted:
        add_budget(budget_category, budget_input, selected_month)
        st.success("Budget saved successfully!")

    budgets = get_budgets(selected_month)

    st.divider()
    st.subheader(f"Budgets for {selected_month}")

    if budgets:
        for category, budget_amount in budgets:
            st.write(f"**{category}:** ₹{budget_amount:,.2f}")
    else:
        st.info("No budgets created for this month.")

    st.divider()
    st.subheader("Budget Progress")

    spent_by_category = dict(get_monthly_expenses(selected_month))

    if budgets:

        for category, budget_amount in budgets:

            spent = spent_by_category.get(category, 0)
            remaining = budget_amount - spent
            progress = min(spent / budget_amount, 1.0) if budget_amount else 1.0

            st.write(f"### {category}")
            st.progress(progress)

            c1, c2, c3 = st.columns(3)
            c1.metric("Budget", f"₹{budget_amount:,.2f}")
            c2.metric("Spent", f"₹{spent:,.2f}")
            c3.metric("Remaining", f"₹{remaining:,.2f}")

            if remaining < 0:
                st.error("Budget exceeded!")
            elif progress >= 0.8:
                st.warning("You're approaching your budget limit!")
            else:
                st.success("You're within your budget.")
    else:
        st.info("Create a budget to track your spending.")

    st.divider()
    st.subheader("Manage Budgets")

    if budgets:

        to_delete = st.selectbox(
            "Select budget to delete",
            [category for category, _ in budgets]
        )

        if st.button("Delete Budget"):
            delete_budget(to_delete, selected_month)
            st.toast("Budget deleted successfully!")
            st.rerun()
    else:
        st.info("No budgets available to delete.")
