from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime
import urllib.parse

app = Flask(__name__)

PASSWORD = "123456"

# ================== قاعدة البيانات ==================
def init_db():
    conn = sqlite3.connect("database.db")
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            phone TEXT,
            expiry_date TEXT
        )
    ''')
    conn.close()

init_db()

# ================== توليد لينك واتساب ==================
def generate_whatsapp_link(phone, message):
    phone = phone.replace("+", "").strip()
    encoded_message = urllib.parse.quote(message)
    return f"https://wa.me/{phone}?text={encoded_message}"

# ================== تحديد مين محتاج رسالة ==================
def get_notifications(users):
    today = datetime.now().date()
    result = []

    for user in users:
        id, email, phone, expiry = user
        expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
        diff = (expiry_date - today).days

        if diff == 3:
            msg = "أهلاً 👋\nباقي 3 أيام على انتهاء اشتراك Canva\nيرجى التجديد"
            link = generate_whatsapp_link(phone, msg)
            result.append((user, "قبل 3 أيام", link))

        elif diff == 0:
            msg = "تنبيه ⚠️\nتم انتهاء اشتراكك اليوم\nيرجى التجديد"
            link = generate_whatsapp_link(phone, msg)
            result.append((user, "انتهى اليوم", link))

    return result

# ================== حماية بسيطة ==================
@app.before_request
def check_login():
    if request.args.get("pass") != PASSWORD:
        return "Unauthorized"

# ================== الصفحة الرئيسية ==================
@app.route('/')
def index():
    conn = sqlite3.connect("database.db")
    users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()

    notifications = get_notifications(users)

    return render_template("index.html", users=users, notifications=notifications)

# ================== إضافة ==================
@app.route('/add', methods=['POST'])
def add_user():
    email = request.form['email']
    phone = request.form['phone']
    expiry = request.form['expiry']

    conn = sqlite3.connect("database.db")
    conn.execute(
        "INSERT INTO users (email, phone, expiry_date) VALUES (?, ?, ?)",
        (email, phone, expiry)
    )
    conn.commit()
    conn.close()

    return redirect(f"/?pass={PASSWORD}")

# ================== حذف ==================
@app.route('/delete/<int:id>')
def delete_user(id):
    conn = sqlite3.connect("database.db")
    conn.execute("DELETE FROM users WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(f"/?pass={PASSWORD}")

# ================== تشغيل ==================


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)