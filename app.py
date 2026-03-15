from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import base64

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------------------
# Database Model
# -------------------------------
class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_number = db.Column(db.String(10), unique=True, nullable=False)
    password = db.Column(db.String(20), nullable=False)
    balance = db.Column(db.Float, nullable=False)

# -------------------------------
# Create Database (Manual Initialization)
# -------------------------------
with app.app_context():
    db.create_all()

    if not Account.query.first():
        acc1 = Account(account_number="1001", password="1234", balance=5000)
        acc2 = Account(account_number="2001", password="1234", balance=3000)
        db.session.add(acc1)
        db.session.add(acc2)
        db.session.commit()

# -------------------------------
# Home Route
# -------------------------------
@app.route('/')
def home():
    return render_template("login.html")

# -------------------------------
# Login Route
# -------------------------------
@app.route('/login', methods=["POST"])
def login():
    acc_no = request.form['account']
    password = request.form['password']

    user = Account.query.filter_by(account_number=acc_no, password=password).first()

    if user:
        session['account'] = user.account_number
        return redirect('/dashboard')
    else:
        return "Invalid Account or Password"

# -------------------------------
# Dashboard
# -------------------------------
@app.route('/dashboard')
def dashboard():
    account = session.get('account')

    if not account:
        return redirect('/')

    user = Account.query.filter_by(account_number=account).first()

    return render_template("dashboard.html", user=user)

# -------------------------------
# Transaction
# -------------------------------
@app.route('/transaction', methods=["GET", "POST"])
def transaction():
    account = session.get('account')

    if not account:
        return redirect('/')

    sender = Account.query.filter_by(account_number=account).first()

    if request.method == "POST":
        receiver_acc = request.form['receiver']
        amount = float(request.form['amount'])

        receiver = Account.query.filter_by(account_number=receiver_acc).first()

        if receiver and sender.balance >= amount:
            sender.balance -= amount
            receiver.balance += amount
            db.session.commit()

            packet = f"{sender.account_number}->{receiver.account_number}:{amount}"
            encrypted_packet = base64.b64encode(packet.encode()).decode()

            return render_template("transaction.html",
                                   user=sender,
                                   message="Transaction Successful",
                                   encrypted=encrypted_packet)
        else:
            return render_template("transaction.html",
                                   user=sender,
                                   message="Transaction Failed",
                                   encrypted=None)

    return render_template("transaction.html", user=sender)

# -------------------------------
# Logout
# -------------------------------
@app.route('/logout')
def logout():
    session.pop('account', None)
    return redirect('/')

# -------------------------------
# Run App
# -------------------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
