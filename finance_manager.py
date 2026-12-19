import database
import transactions


class FinanceManager:
    def __init__(self, conn):
        self.conn = conn
        self.transactions = []
        self.load_transactions()

    # ---------- loading ----------

    def load_transactions(self):
        rows = database.get_all_transactions(self.conn)

        self.transactions = []

        if rows is None:
            print("Could not load transactions.")
            return

        for row in rows:
            try:
                transaction = transactions.Transaction(
                    amount=row[1],
                    category=row[2],
                    date=row[3],
                    description=row[4],
                    transaction_type=row[5],
                    transaction_id=row[0]
                )
            except (ValueError, TypeError) as e:
                print(f"Skipping invalid row {row[0]}: {e}")
                continue

            self.transactions.append(transaction)

    # ---------- create / update / delete ----------

    def add_transaction(self, transaction):
        if database.insert_transaction(self.conn, transaction):
            self.transactions.append(transaction)
            return True
        print("Could not save transaction.")
        return False

    def get_transaction(self, transaction_id):
        for t in self.transactions:
            if t.transaction_id == transaction_id:
                return t
        return None

    def delete_transaction(self, transaction_id):
        if database.delete_transaction(self.conn, transaction_id):
            self.transactions = [
                t for t in self.transactions
                if t.transaction_id != transaction_id
            ]
            return True
        return False

    def update_transaction(self, transaction_id, updated):
        updated.transaction_id = transaction_id

        if database.update_transaction(self.conn, updated):
            self.load_transactions()
            return True
        return False

    # ---------- display ----------

    def display_transactions(self):
        if not self.transactions:
            print("No transactions to display.")
            return

        for transaction in self.transactions:
            transaction.display()

    def display_income(self):
        income = [t for t in self.transactions if t.is_income()]

        if not income:
            print("No income transactions found.")
            return

        for transaction in income:
            transaction.display()

    def display_expenses(self):
        expenses = [t for t in self.transactions if not t.is_income()]

        if not expenses:
            print("No expense transactions found.")
            return

        for transaction in expenses:
            transaction.display()

    def display_by_category(self, category):
        found = False

        for transaction in self.transactions:
            if transaction.category.lower() == category.lower().strip():
                transaction.display()
                found = True

        if not found:
            print("No transactions found in this category.")

    def display_by_date(self, date):
        found = False

        for transaction in self.transactions:
            if transaction.date == date:
                transaction.display()
                found = True

        if not found:
            print("No transactions found for this date.")

    # ---------- calculations (return values; the caller prints) ----------

    def calculate_total_income(self):
        return sum(t.amount for t in self.transactions if t.is_income())

    def calculate_total_expenses(self):
        return sum(t.amount for t in self.transactions if not t.is_income())

    def calculate_balance(self):
        return self.calculate_total_income() - self.calculate_total_expenses()

    def category_expenses(self):
        """Return {category: total expense amount}."""
        expenses = {}

        for t in self.transactions:
            if not t.is_income():
                expenses[t.category] = expenses.get(t.category, 0) + t.amount

        return expenses

    def highest_expense(self):
        """Return the largest expense Transaction, or None."""
        expenses = [t for t in self.transactions if not t.is_income()]

        if not expenses:
            return None

        return max(expenses, key=lambda t: t.amount)

    def most_used_category(self):
        """Return (category, count) for the most frequent expense category, or None."""
        counts = {}

        for t in self.transactions:
            if not t.is_income():
                counts[t.category] = counts.get(t.category, 0) + 1

        if not counts:
            return None

        category = max(counts, key=counts.get)
        return category, counts[category]
