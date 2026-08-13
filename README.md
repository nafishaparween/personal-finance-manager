# Personal Finance Manager

A web-based Personal Finance Manager built using FastAPI, SQLite, Jinja2, and HTML.

The application allows users to create an account, log in securely, manage their income and expenses, and view a financial summary from their dashboard.

## Features

### User Authentication
- User registration
- Duplicate email validation
- Password hashing
- User login
- Password verification
- Session-based authentication
- Protected routes
- Logout functionality

### Transaction Management
- Add income and expense transactions
- View all transactions
- Edit transactions
- Delete transactions
- Delete confirmation
- Each user can access only their own transactions

### Dashboard
- Displays logged-in username
- Total income
- Total expenses
- Current balance
- Latest 5 transactions
- Handles empty transaction records

## Technologies Used

- Python
- FastAPI
- SQLite
- Jinja2 Templates
- HTML
- Basic CSS
- Passlib / bcrypt
- Starlette SessionMiddleware

## Project Structure

```text
personal-finance-manager/
│
├── app/
│   ├── main.py
│   ├── database.py
│   └── security.py
│
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── add_transactions.html
│   ├── edit_transaction.html
│   └── transactions.html
│
├── static/
│   └── style.css
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Database

The project uses SQLite with two main tables.

### Users

- `id`
- `username`
- `email`
- `password`

Passwords are hashed before being stored in the database.

### Transactions

- `id`
- `type`
- `amount`
- `category`
- `date`
- `description`
- `user_id`

`user_id` connects each transaction to its owner.

## Financial Summary

The dashboard calculates:

```text
Total Income   = Sum of all income transactions
Total Expenses = Sum of all expense transactions
Balance        = Total Income - Total Expenses
```

The dashboard also displays the user's latest five transactions.

## Security

Protected pages check the logged-in user's session.

Transaction operations use both the transaction ID and logged-in user ID to prevent users from editing or deleting another user's transactions.

## Installation

Clone the repository:

```bash
git clone https://github.com/nafishaparween/personal-finance-manager
cd personal-finance-manager
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
uvicorn app.main:app --reload
```

Open the application in your browser.

## What I Practiced

While building this project, I practiced:

- FastAPI routes
- GET and POST requests
- HTML form handling
- Jinja2 templates
- SQLite database operations
- SQL CRUD operations
- Foreign key relationships
- Password hashing and verification
- Session-based authentication
- Route protection
- User-specific database records
- SQL aggregate functions such as `SUM()`
- Redirect responses
- Serving static CSS files with FastAPI

## Future Improvements

Possible future improvements include:

- Transaction filtering
- Monthly financial reports
- Expense charts
- More transaction categories
- Improved form validation
- Responsive UI
- PostgreSQL support