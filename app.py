from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expense.db'

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# -------------------- DATABASE MODELS --------------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float)
    category = db.Column(db.String(100))
    transaction_type = db.Column(db.String(20))
    user_id = db.Column(db.Integer)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# -------------------- ROUTES --------------------

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User(
            username=username,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        flash("Account created!")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            login_user(user)
            return redirect(url_for('dashboard'))

        flash("Invalid credentials")

    return render_template('login.html')


@app.route('/dashboard')
@login_required
def dashboard():

    transactions = Transaction.query.filter_by(
        user_id=current_user.id
    ).all()

    income = sum(
        t.amount
        for t in transactions
        if t.transaction_type == "Income"
    )

    expense = sum(
        t.amount
        for t in transactions
        if t.transaction_type == "Expense"
    )

    balance = income - expense

    return render_template(
        'dashboard.html',
        transactions=transactions,
        income=income,
        expense=expense,
        balance=balance
    )


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add():

    if request.method == 'POST':

        amount = float(request.form['amount'])
        category = request.form['category']
        transaction_type = request.form['type']

        t = Transaction(
            amount=amount,
            category=category,
            transaction_type=transaction_type,
            user_id=current_user.id
        )

        db.session.add(t)
        db.session.commit()

        return redirect(url_for('dashboard'))

    return render_template('add_transaction.html')


@app.route('/delete/<int:id>')
@login_required
def delete(id):

    t = Transaction.query.get_or_404(id)

    if t.user_id == current_user.id:
        db.session.delete(t)
        db.session.commit()

    return redirect(url_for('dashboard'))


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)