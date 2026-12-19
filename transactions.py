import uuid


class Transaction:
    VALID_TYPES = ("income", "expense")

    def __init__(self, amount, category, date, description, transaction_type, transaction_id=None):
        transaction_type = str(transaction_type).lower().strip()

        if transaction_type not in self.VALID_TYPES:
            raise ValueError(f"transaction_type must be one of {self.VALID_TYPES}")

        amount = float(amount)
        if amount <= 0:
            raise ValueError("amount must be greater than zero")

        self.amount = amount
        self.category = category
        self.date = date
        self.description = description
        self.transaction_type = transaction_type
        self.transaction_id = transaction_id or str(uuid.uuid4())

    def display(self):
        print(f"Transaction ID: {self.transaction_id}")
        print(f"Amount: ₹{self.amount:,.2f}")
        print(f"Category: {self.category}")
        print(f"Date: {self.date}")
        print(f"Description: {self.description}")
        print(f"Transaction Type: {self.transaction_type}")
        print("-" * 30)

    def is_income(self):
        return self.transaction_type == "income"
