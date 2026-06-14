# Expense Tracker

A Flask app for tracking daily expenses, categories, summaries, authentication, and CSV export.

## Features

- User registration and login
- Add and view expenses
- Create and manage expense categories
- Daily and monthly spending summary
- Export expenses as CSV
- Dashboard with chart view

## Setup

1. Create and activate the virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
$env:FLASK_APP = "app.py"
python -m flask run
```

4. Open http://127.0.0.1:5000/ in your browser.
