# FinTrack – Personal Finance Manager

FinTrack is a personal finance management application built using Python. It helps users track income and expenses, manage budgets, and analyse their spending habits through an interactive dashboard.

## Features

- Add, edit and delete transactions.
- Track income and expenses.
- Store transaction data using SQLite.
- View transaction history.
- Filter transactions by category, type and date.
- Create and manage monthly budgets.
- Monitor budget usage.
- View financial summaries and analytics.
- Visualise spending through charts.

## Technologies Used

- Python
- SQLite
- Streamlit
- Pandas
- NumPy
- Matplotlib

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/pt967837-max/FinTrack
   ```

2. Navigate to the project folder:

   ```bash
   cd FinanceManager
   ```

3. Install dependencies:

   ```bash
   py -m pip install -r requirements.txt
   ```

## Running the Application

To launch the Streamlit application:

```bash
py -m streamlit run app.py
```

To run the command-line version:

```bash
py main.py
```

## Database

FinTrack uses SQLite to store transactions and budget information. The database is created automatically when the application runs.

## Author

Developed as a Python portfolio project.

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Transaction History
![Transaction History](screenshots/transactions.png)

### Analytics
![Analytics](screenshots/analytics.png)