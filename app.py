from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

DB_NAME = "data.db"


# ---------- INIT DB ----------
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                amount INTEGER,
                date TEXT
            )
        """)
        conn.commit()

init_db()


# ---------- HOME ----------
@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':
        t_type = request.form.get('type')
        amount = request.form.get('amount')
        date = datetime.now().strftime("%Y-%m-%d")

        if t_type and amount:
            with sqlite3.connect(DB_NAME) as conn:
                c = conn.cursor()
                c.execute(
                    "INSERT INTO transactions (type, amount, date) VALUES (?, ?, ?)",
                    (t_type, int(amount), date)
                )
                conn.commit()

        return redirect('/')

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM transactions ORDER BY id DESC")
        data = c.fetchall()

    income = sum(t[2] for t in data if t[1] == 'income')
    expense = sum(t[2] for t in data if t[1] == 'expense')
    balance = income - expense

    return render_template(
        "index.html",
        data=data,
        income=income,
        expense=expense,
        balance=balance
    )


# ---------- DELETE ----------
@app.route('/delete/<int:id>')
def delete(id):
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM transactions WHERE id=?", (id,))
        conn.commit()

    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)