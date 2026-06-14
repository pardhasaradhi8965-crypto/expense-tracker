from flask import Flask, render_template, redirect, url_for, request, flash, Response
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import csv
from io import StringIO
from models import db, User, Expense, Category

app = Flask(__name__)
app.config.from_object('config')

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    today = datetime.utcnow().date()
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    total_today = sum(expense.amount for expense in expenses if expense.date == today)
    total_month = sum(expense.amount for expense in expenses if expense.date.year == today.year and expense.date.month == today.month)
    categories = Category.query.order_by(Category.name).all()

    monthly_data = {}
    for expense in expenses:
        key = expense.date.strftime('%Y-%m')
        monthly_data[key] = monthly_data.get(key, 0) + expense.amount

    monthly_labels = sorted(monthly_data)
    monthly_values = [monthly_data[key] for key in monthly_labels]

    return render_template(
        'dashboard.html',
        total_today=total_today,
        total_month=total_month,
        categories=categories,
        monthly_labels=monthly_labels,
        monthly_values=monthly_values,
        expenses=expenses,
    )

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        if User.query.filter_by(username=username).first():
            flash('Username already exists')
        else:
            new_user = User(username=username, password=password)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/expenses')
@login_required
def list_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    return render_template('expenses.html', expenses=expenses)

@app.route('/expenses/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    categories = Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        title = request.form['title']
        amount = float(request.form['amount'] or 0)
        date_value = request.form.get('date') or datetime.utcnow().strftime('%Y-%m-%d')
        date = datetime.strptime(date_value, '%Y-%m-%d').date()
        category_id = request.form.get('category_id')
        category_id = int(category_id) if category_id else None

        expense = Expense(
            title=title,
            amount=amount,
            date=date,
            user_id=current_user.id,
            category_id=category_id,
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added successfully')
        return redirect(url_for('list_expenses'))

    return render_template('add_expense.html', categories=categories, current_date=datetime.utcnow().strftime('%Y-%m-%d'))

@app.route('/categories', methods=['GET', 'POST'])
@login_required
def manage_categories():
    categories = Category.query.order_by(Category.name).all()
    if request.method == 'POST':
        name = request.form['name'].strip()
        if not name:
            flash('Category name is required')
        elif Category.query.filter_by(name=name).first():
            flash('Category already exists')
        else:
            db.session.add(Category(name=name))
            db.session.commit()
            flash('Category added successfully')
            return redirect(url_for('manage_categories'))
    return render_template('categories.html', categories=categories)

@app.route('/export')
@login_required
def export_expenses():
    expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc()).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Title', 'Amount', 'Date', 'Category'])
    for expense in expenses:
        writer.writerow([
            expense.title,
            '{:.2f}'.format(expense.amount),
            expense.date.strftime('%Y-%m-%d'),
            expense.category.name if expense.category else 'Uncategorized',
        ])
    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = 'attachment; filename=expenses.csv'
    return response

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
