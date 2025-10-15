# Virtual Points Bank

This project provides a lightweight, fully virtualized bank platform intended for application configuration practice. It uses a Flask web application with a SQLite database to model user registration, virtual point purchases, and point transfers between accounts. Only integer point balances are supported so the platform can focus on deterministic test data.

## Features

- **User registration** with automatic creation of an associated points account.
- **Simulated purchases** that add virtual points to an account (e.g., to mirror prepaid point packages).
- **Point transfers** between users that always deduct whole-number points from the sender and credit the recipient.
- **Account dashboards** summarizing balances, purchase history, and transfer history.

## Getting Started

1. Create and activate a Python virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the development server:

   ```bash
   flask --app run:app --debug run
   ```

   The application will be available at http://127.0.0.1:5000/.

4. Register a few users, simulate point purchases, and perform transfers to exercise the virtual banking workflow.

## Project Structure

```
app/
  __init__.py        # Flask app factory and database initialization
  models.py          # SQLAlchemy models for users, accounts, transfers, purchases
  routes.py          # Blueprint with routes and business logic
  templates/         # Jinja templates for the UI
  static/            # Static assets such as CSS
run.py               # Entry point for running the app directly
requirements.txt     # Python dependency list
```

## Notes

- The system is designed for local, closed environments and does not send or receive real payments.
- Balances and transaction history reset when the SQLite database in the `instance/` directory is removed.
