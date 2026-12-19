from datetime import datetime

import analytics
import database
import finance_manager
import transactions

INCOME_CATEGORIES = ["salary", "freelance", "business", "investment", "other"]
EXPENSE_CATEGORIES = ["food", "travel", "shopping", "entertainment",
                      "bills", "education", "healthcare", "other"]


# ---------- input helpers ----------

def get_valid_amount():
    while True:
        try:
            amount = float(input("Enter amount: "))

            if amount <= 0:
                print("Amount must be greater than zero.")
                continue

            return amount

        except ValueError:
            print("Invalid amount! Please enter a number.")


def get_valid_date():
    while True:
        date = input("Enter date (YYYY-MM-DD): ").strip()

        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date

        except ValueError:
            print("Invalid date! Use YYYY-MM-DD.")


def get_valid_description():
    while True:
        description = input("Enter description: ").strip()

        if description:
            return description

        print("Description cannot be empty.")


def get_valid_transaction_type():
    while True:
        transaction_type = input("Enter transaction type (income/expense): ").lower().strip()

        if transaction_type in ("income", "expense"):
            return transaction_type

        print("Invalid type! Enter income or expense.")


def get_valid_category(transaction_type):
    categories = INCOME_CATEGORIES if transaction_type == "income" else EXPENSE_CATEGORIES

    while True:
        category = input(f"Enter category {categories}: ").lower().strip()

        if category in categories:
            return category

        print("Invalid category! Choose from the list.")


def get_menu_choice(prompt, low, high):
    while True:
        try:
            choice = int(input(prompt))
        except ValueError:
            print("Please enter a number.")
            continue

        if low <= choice <= high:
            return choice

        print(f"Invalid choice. Please select a number between {low} and {high}.")


# ---------- analytics sub-menu ----------

ANALYTICS_OPTIONS = [
    ("Basic Financial Summary", analytics.basic_summary),
    ("Expenses by Category", analytics.expenses_by_category),
    ("Highest Spending Category", analytics.highest_spending_category),
    ("Monthly Summary", analytics.monthly_summary),
    ("Monthly Savings", analytics.monthly_savings),
    ("Top 3 Expenses", analytics.top_expenses),
    ("Average Expense", analytics.average_expense),
    ("Highest Expense Month", analytics.highest_expense_month),
    ("Expense Pie Chart", analytics.expense_pie_chart),
    ("Monthly Expense Graph", analytics.monthly_expense_chart),
    ("Income vs Expenses Chart", analytics.income_expense_chart),
    ("Top Expense Categories Chart", analytics.top_expense_categories_chart),
]


def analytics_menu():
    back = len(ANALYTICS_OPTIONS) + 1

    while True:
        print("\n===== FINANCIAL ANALYTICS =====")
        for i, (label, _) in enumerate(ANALYTICS_OPTIONS, start=1):
            print(f"{i}. {label}")
        print(f"{back}. Back to Main Menu")

        choice = get_menu_choice("Enter choice: ", 1, back)

        if choice == back:
            return

        ANALYTICS_OPTIONS[choice - 1][1]()


# ---------- main menu ----------

MENU = """
===== FINANCE MANAGER =====
1. Add income
2. Add expense
3. View transactions
4. View income transactions
5. View expense transactions
6. Delete transaction
7. View financial summary
8. View most used category
9. View highest expense
10. View category-wise expenses
11. View transactions by category
12. View transactions by date
13. Edit transaction
14. Analytics
15. Exit
"""


def add_transaction(manager, transaction_type):
    amount = get_valid_amount()
    date = get_valid_date()
    description = get_valid_description()
    category = get_valid_category(transaction_type)

    transaction = transactions.Transaction(amount, category, date, description, transaction_type)

    if manager.add_transaction(transaction):
        print(f"{transaction_type.capitalize()} added successfully!")


def delete_transaction(manager):
    transaction_id = input("Enter transaction ID: ").strip()

    if manager.get_transaction(transaction_id) is None:
        print("No transaction found with that ID.")
        return

    confirmation = input("Are you sure you want to delete this transaction? (yes/no): ").lower().strip()

    if confirmation != "yes":
        print("Deletion cancelled.")
        return

    if manager.delete_transaction(transaction_id):
        print("Transaction deleted successfully!")
    else:
        print("Could not delete transaction.")


def edit_transaction(manager):
    transaction_id = input("Enter transaction ID to edit: ").strip()
    existing = manager.get_transaction(transaction_id)

    if existing is None:
        print("No transaction found with that ID.")
        return

    print("\nCurrent transaction:")
    existing.display()
    print("Enter the new details:")

    amount = get_valid_amount()
    date = get_valid_date()
    description = get_valid_description()
    transaction_type = get_valid_transaction_type()   # ask type BEFORE category
    category = get_valid_category(transaction_type)

    updated = transactions.Transaction(amount, category, date, description,
                                       transaction_type, transaction_id)

    if manager.update_transaction(transaction_id, updated):
        print("Transaction updated successfully!")
    else:
        print("Could not update transaction.")


def show_summary(manager):
    print("\nFinancial Summary:")
    print(f"Total Income:   ₹{manager.calculate_total_income():,.2f}")
    print(f"Total Expenses: ₹{manager.calculate_total_expenses():,.2f}")
    print(f"Balance:        ₹{manager.calculate_balance():,.2f}")


def show_most_used_category(manager):
    result = manager.most_used_category()

    if result is None:
        print("No expense transactions found.")
        return

    category, count = result
    print(f"Most frequently used category: {category}")
    print(f"Number of transactions: {count}")


def show_highest_expense(manager):
    highest = manager.highest_expense()

    if highest is None:
        print("No expense transactions found.")
        return

    print("Highest Expense:")
    highest.display()


def show_category_expenses(manager):
    totals = manager.category_expenses()

    if not totals:
        print("No expense transactions found.")
        return

    print("Category-wise Expenses:")
    for category, total in totals.items():
        print(f"{category}: ₹{total:,.2f}")


def main():
    conn = database.create_connection()

    if conn is None:
        print("Could not open the database. Exiting.")
        return

    database.create_table(conn)
    manager = finance_manager.FinanceManager(conn)

    try:
        while True:
            print(MENU)
            choice = get_menu_choice("Enter your choice (1-15): ", 1, 15)

            if choice == 1:
                add_transaction(manager, "income")
            elif choice == 2:
                add_transaction(manager, "expense")
            elif choice == 3:
                manager.display_transactions()
            elif choice == 4:
                manager.display_income()
            elif choice == 5:
                manager.display_expenses()
            elif choice == 6:
                delete_transaction(manager)
            elif choice == 7:
                show_summary(manager)
            elif choice == 8:
                show_most_used_category(manager)
            elif choice == 9:
                show_highest_expense(manager)
            elif choice == 10:
                show_category_expenses(manager)
            elif choice == 11:
                manager.display_by_category(input("Enter the category to view transactions: "))
            elif choice == 12:
                manager.display_by_date(get_valid_date())
            elif choice == 13:
                edit_transaction(manager)
            elif choice == 14:
                analytics_menu()
            elif choice == 15:
                print("Exiting the Finance Manager. Goodbye!")
                break
    finally:
        conn.close()


if __name__ == "__main__":
    main()
