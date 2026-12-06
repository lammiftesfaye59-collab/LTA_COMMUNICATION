
from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "LTA_COMMUNICATION_SECRET_2026"

os.makedirs("instance", exist_ok=True)
DB = "instance/lta_communication.db"

def connect():
    return sqlite3.connect(DB)

def setup():
    con = connect()
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT, name TEXT, phone TEXT, grade TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recipient TEXT, subject TEXT, body TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, body TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    con.commit()
    con.close()

setup()

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{background:#102b55;color:white;font-family:Arial;text-align:center;padding:15px}
.card{background:white;color:#102b55;padding:20px;margin:15px auto;border-radius:14px;max-width:450px}
input,textarea,select{box-sizing:border-box;width:95%;padding:12px;margin:8px;border:1px solid #aaa;border-radius:7px}
button,.link{background:#ef3340;color:white;padding:12px 18px;border:0;border-radius:8px;text-decoration:none;display:inline-block;margin:6px}
</style>
"""

def page(content, **data):
    return render_template_string(STYLE + content, **data)

def admin():
    return session.get("admin")

@app.route("/", methods=["GET","POST"])
def home():
    if admin():
        return redirect("/dashboard")
    error = ""
    if request.method == "POST":
        if request.form.get("username") == "admin" and request.form.get("password") == "LTA@2026":
            session["admin"] = True
            return redirect("/dashboard")
        error = "Username yookaan password sirrii miti"
    return page("""
    <div class="card">
    <h1 style="color:#ef3340">LTA DIGITAL COMMUNICATION</h1>
    <h3>ADMIN LOGIN</h3>
    <form method="POST">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>LOGIN</button></form>
    <p>{{error}}</p></div>
    """, error=error)

@app.route("/dashboard")
def dashboard():
    if not admin():
        return redirect("/")
    con=connect()
    total=con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    con.close()
    return page("""
    <h1>LTA DIGITAL COMMUNICATION</h1>
    <div class="card">
    <h2>ADMIN DASHBOARD</h2>
    <p>LELISIE'S TALENT ACADEMY</p>
    <h3>Registered users: {{total}}</h3>
    <a class="link" href="/register/Teacher">Register Teacher</a>
    <a class="link" href="/register/Student">Register Student</a>
    <a class="link" href="/register/Parent">Register Parent</a>
    <a class="link" href="/users">View Users</a>
    <hr>
    <a class="link" href="/messages">Send Message</a>
    <a class="link" href="/announcements">School Announcement</a>
    <a class="link" href="/logout">Logout</a>
    </div>
    """,total=total)

@app.route("/register/<role>",methods=["GET","POST"])
def register(role):
    if not admin():
        return redirect("/")
    if role not in ["Teacher","Student","Parent"]:
        return redirect("/dashboard")
    message=""
    if request.method=="POST":
        con=connect()
        con.execute("INSERT INTO users(role,name,phone,grade) VALUES(?,?,?,?)",
        (role,request.form.get("name","").strip(),
        request.form.get("phone","").strip(),
        request.form.get("grade","").strip()))
        con.commit()
        con.close()
        message="Registration successful!"
    return page("""
    <div class="card"><h2>Register {{role}}</h2>
    <form method="POST">
    <input name="name" placeholder="Full name" required>
    <input name="phone" placeholder="Phone number">
    <input name="grade" placeholder="Grade / Class">
    <button>SAVE</button></form>
    <p>{{message}}</p>
    <a class="link" href="/dashboard">Back</a></div>
    """,role=role,message=message)

@app.route("/users")
def users():
    if not admin():
        return redirect("/")
    con=connect()
    records=con.execute("SELECT role,name,phone,grade FROM users ORDER BY id DESC").fetchall()
    con.close()
    return page("""
    <div class="card"><h2>Registered Users</h2>
    {% for u in records %}
    <p><b>{{u[0]}}</b> — {{u[1]}} — {{u[2]}} — {{u[3]}}</p><hr>
    {% else %}<p>No users registered.</p>{% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """,records=records)

@app.route("/messages",methods=["GET","POST"])
def messages():
    if not admin():
        return redirect("/")
    notice=""
    if request.method=="POST":
        con=connect()
        con.execute("INSERT INTO messages(recipient,subject,body) VALUES(?,?,?)",
        (request.form["recipient"],request.form["subject"],request.form["body"]))
        con.commit()
        con.close()
        notice="Message saved successfully!"
    con=connect()
    records=con.execute("SELECT recipient,subject,body,created_at FROM messages ORDER BY id DESC").fetchall()
    con.close()
    return page("""
    <div class="card"><h2>Send Message</h2>
    <form method="POST">
    <select name="recipient">
    <option>All</option><option>Teacher</option>
    <option>Student</option><option>Parent</option>
    </select>
    <input name="subject" placeholder="Message subject" required>
    <textarea name="body" placeholder="Write your message" rows="5" required></textarea>
    <button>SAVE MESSAGE</button></form>
    <p>{{notice}}</p><hr><h3>Message History</h3>
    {% for m in records %}
    <p><b>{{m[1]}}</b><br>To: {{m[0]}}<br>{{m[2]}}<br>{{m[3]}}</p><hr>
    {% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """,notice=notice,records=records,replies=replies)

@app.route("/announcements",methods=["GET","POST"])
def announcements():
    if not admin():
        return redirect("/")
    notice=""
    if request.method=="POST":
        con=connect()
        con.execute("INSERT INTO announcements(title,body) VALUES(?,?)",
        (request.form["title"],request.form["body"]))
        con.commit()
        con.close()
        notice="Announcement saved successfully!"
    con=connect()
    records=con.execute("SELECT title,body,created_at FROM announcements ORDER BY id DESC").fetchall()
    con.close()
    return page("""
    <div class="card"><h2>School Announcement</h2>
    <form method="POST">
    <input name="title" placeholder="Announcement title" required>
    <textarea name="body" rows="5" placeholder="Write announcement" required></textarea>
    <button>PUBLISH</button></form>
    <p>{{notice}}</p><hr><h3>Published Announcements</h3>
    {% for a in records %}
    <p><b>{{a[0]}}</b><br>{{a[1]}}<br>{{a[2]}}</p><hr>
    {% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """,notice=notice,records=records)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__=="__main__":
    app.run(host="0.0.0.0",port=8000,debug=False)



from flask import Flask, request, redirect, session, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "LTA_COMMUNICATION_SECRET_2026"

os.makedirs("instance", exist_ok=True)
DB = "instance/lta_communication.db"

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def setup():
    con = connect()
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT, name TEXT, phone TEXT, grade TEXT)""")
    columns = [r["name"] for r in con.execute("PRAGMA table_info(users)")]
    if "username" not in columns:
        con.execute("ALTER TABLE users ADD COLUMN username TEXT")
    if "password_hash" not in columns:
        con.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
    con.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recipient TEXT, subject TEXT, body TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, body TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    con.commit()
    con.close()

setup()

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{background:#102b55;color:white;font-family:Arial;text-align:center;padding:15px}
.card{background:white;color:#102b55;padding:20px;margin:15px auto;border-radius:14px;max-width:450px}
input,textarea,select{box-sizing:border-box;width:95%;padding:12px;margin:8px;border:1px solid #aaa;border-radius:7px}
button,.link{background:#ef3340;color:white;padding:12px 18px;border:0;border-radius:8px;text-decoration:none;display:inline-block;margin:6px}
</style>
"""

def page(content, **data):
    return render_template_string(STYLE + content, **data)

def is_admin():
    return session.get("admin") is True

@app.route("/", methods=["GET","POST"])
def home():
    if is_admin():
        return redirect("/dashboard")
    if session.get("user_id"):
        return redirect("/portal")
    error = ""
    if request.method == "POST":
        if request.form.get("username") == "admin" and request.form.get("password") == "LTA@2026":
            session["admin"] = True
            return redirect("/dashboard")
        error = "Login sirrii miti."
    return page("""
    <div class="card">
    <h1 style="color:#ef3340">LTA DIGITAL COMMUNICATION</h1>
    <h3>ADMIN LOGIN</h3>
    <form method="POST">
    <input name="username" placeholder="Admin username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>LOGIN</button></form><p>{{error}}</p>
    <hr><a class="link" href="/portal-login">Teacher / Student / Parent Login</a>
    </div>
    """, error=error)

@app.route("/dashboard")
def dashboard():
    if not is_admin():
        return redirect("/")
    return page("""
    <div class="card">
    <h1>LTA DIGITAL COMMUNICATION</h1>
    <h2>ADMIN DASHBOARD</h2>
    <a class="link" href="/register/Teacher">Register Teacher</a>
    <a class="link" href="/register/Student">Register Student</a>
    <a class="link" href="/register/Parent">Register Parent</a>
    <a class="link" href="/users">Manage Users / Accounts</a>
    <a class="link" href="/messages">Send Message</a>
    <a class="link" href="/announcements">School Announcement</a>
    <a class="link" href="/logout">Logout</a>
    </div>
    """)

@app.route("/register/<role>", methods=["GET","POST"])
def register(role):
    if not is_admin():
        return redirect("/")
    if role not in ["Teacher","Student","Parent"]:
        return redirect("/dashboard")
    notice = ""
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        con = connect()
        exists = con.execute(
            "SELECT id FROM users WHERE username=?",(username,)
        ).fetchone()
        if exists:
            notice = "Username kana duraan jira. Kan biraa filadhu."
        else:
            con.execute("""
            INSERT INTO users(role,name,phone,grade,username,password_hash)
            VALUES(?,?,?,?,?,?)
            """, (
                role, request.form["name"].strip(),
                request.form.get("phone","").strip(),
                request.form.get("grade","").strip(),
                username, generate_password_hash(password)
            ))
            con.commit()
            notice = "Account milkaa'inaan uumameera."
        con.close()
    return page("""
    <div class="card"><h2>Register {{role}}</h2>
    <form method="POST">
    <input name="name" placeholder="Full name" required>
    <input name="phone" placeholder="Phone number">
    <input name="grade" placeholder="Grade / Class">
    <input name="username" placeholder="Create username" required>
    <input name="password" type="password" placeholder="Create password" minlength="6" required>
    <button>SAVE ACCOUNT</button>
    </form>
    <p>{{notice}}</p>
    <a class="link" href="/dashboard">Back</a></div>
    """, role=role, notice=notice)

@app.route("/users")
def users():
    if not is_admin():
        return redirect("/")
    con = connect()
    records = con.execute(
        "SELECT id,role,name,phone,grade,username FROM users ORDER BY id DESC"
    ).fetchall()
    con.close()
    return page("""
    <div class="card"><h2>Users and Accounts</h2>
    {% for u in records %}
    <p><b>{{u['role']}}:</b> {{u['name']}}<br>
    Grade: {{u['grade']}}<br>
    Username: {{u['username'] or 'Not assigned'}}</p>
    <a class="link" href="/account/{{u['id']}}">Set / Update Account</a><hr>
    {% else %}<p>No users.</p>{% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """, records=records)

@app.route("/account/<int:user_id>", methods=["GET","POST"])
def account(user_id):
    if not is_admin():
        return redirect("/")
    con = connect()
    user = con.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if user is None:
        con.close()
        return redirect("/users")
    notice = ""
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        duplicate = con.execute(
            "SELECT id FROM users WHERE username=? AND id!=?",
            (username,user_id)
        ).fetchone()
        if duplicate:
            notice = "Username kana nama biraatiin qabameera."
        elif len(password) < 6:
            notice = "Password yoo xiqqaate qubee 6 qabaachuu qaba."
        else:
            con.execute(
                "UPDATE users SET username=?,password_hash=? WHERE id=?",
                (username,generate_password_hash(password),user_id)
            )
            con.commit()
            notice = "Account updated successfully."
    con.close()
    return page("""
    <div class="card"><h2>Set User Account</h2>
    <p>{{user['name']}} — {{user['role']}}</p>
    <form method="POST">
    <input name="username" placeholder="Username" value="{{user['username'] or ''}}" required>
    <input name="password" type="password" placeholder="New password (minimum 6)" minlength="6" required>
    <button>UPDATE ACCOUNT</button></form>
    <p>{{notice}}</p>
    <a class="link" href="/users">Back</a></div>
    """,user=user,notice=notice)

@app.route("/portal-login", methods=["GET","POST"])
def portal_login():
    if session.get("user_id"):
        return redirect("/portal")
    notice = ""
    if request.method == "POST":
        con = connect()
        user = con.execute(
            "SELECT * FROM users WHERE username=?",
            (request.form["username"].strip(),)
        ).fetchone()
        con.close()
        if user and user["password_hash"] and check_password_hash(
            user["password_hash"],request.form["password"]
        ):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["name"] = user["name"]
            return redirect("/portal")
        notice = "Username yookaan password sirrii miti."
    return page("""
    <div class="card"><h2>LTA USER LOGIN</h2>
    <form method="POST">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>LOGIN</button></form>
    <p>{{notice}}</p><a class="link" href="/">Home</a></div>
    """,notice=notice)

@app.route("/portal")
def portal():
    if not session.get("user_id"):
        return redirect("/portal-login")
    role = session["role"]
    con = connect()
    messages = con.execute(
        "SELECT * FROM messages WHERE recipient IN (?, 'All') ORDER BY id DESC",
        (role,)
    ).fetchall()
    announcements = con.execute(
        "SELECT * FROM announcements ORDER BY id DESC"
    ).fetchall()
    con.close()
    return page("""
    <div class="card"><h2>Welcome {{name}}</h2>
    <p>{{role}} Portal</p><hr>
    <h3>Messages</h3>
    {% for m in messages %}
<form method="POST" action="/reply/{{m['id']}}">
<textarea name="body" placeholder="Write your reply..." required></textarea>
<button type="submit">SEND REPLY</button>
</form><p><b>{{m['subject']}}</b><br>{{m['body']}}<br><small>{{m['created_at']}}</small></p>
<form method="POST" action="/reply/{{m['id']}}">
<textarea name="body" placeholder="Write your reply..." required></textarea>
<button type="submit">SEND REPLY</button>
</form><hr>
<p><b>{{m['subject']}}</b><br>{{m['body']}}<br><small>{{m['created_at']}}</small></p><hr>
<p><b>{{m['subject']}}</b><br>{{m['body']}}<br><small>{{m['created_at']}}</small></p>
<form method="POST" action="/reply/{{m['id']}}">
<textarea name="body" placeholder="Write your reply..." required></textarea>
<button type="submit">SEND REPLY</button>
</form><hr>
    <p><b>{{m['subject']}}</b><br>{{m['body']}}<br><small>{{m['created_at']}}</small></p><hr>
    {% else %}<p>No messages yet.</p>{% endfor %}
    <h3>School Announcements</h3>
    {% for a in announcements %}
    <p><b>{{a['title']}}</b><br>{{a['body']}}<br><small>{{a['created_at']}}</small></p><hr>
    {% else %}<p>No announcements yet.</p>{% endfor %}
    <a class="link" href="/user-logout">Logout</a></div>
    """,name=session["name"],role=role,messages=messages,announcements=announcements)
@app.route("/reply/<int:message_id>", methods=["POST"])
def reply_message(message_id):
    if "user_id" not in session:
        return redirect("/portal-login")

    body = request.form.get("body", "").strip()
    if not body:
        return redirect("/portal")

    con = connect()
    con.execute("""
        CREATE TABLE IF NOT EXISTS replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            body TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    con.execute(
        "INSERT INTO replies(message_id,user_id,body) VALUES(?,?,?)",
        (message_id, session["user_id"], body)
    )
    con.commit()
    con.close()
    return redirect("/portal")

@app.route("/messages", methods=["GET","POST"])
def messages():
    if not is_admin():
        return redirect("/")
    notice = ""
    if request.method == "POST":
        con = connect()
        con.execute(
            "INSERT INTO messages(recipient,subject,body) VALUES(?,?,?)",
            (request.form["recipient"],request.form["subject"],request.form["body"])
        )
        con.commit()
        con.close()
        notice = "Message saved."
    con = connect()
    records = con.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    replies = con.execute("""
        SELECT replies.*, users.name
        FROM replies JOIN users ON replies.user_id=users.id
        ORDER BY replies.id DESC
    """).fetchall()
    con.close()
    return page("""
    <div class="card"><h2>Send Message</h2>
    <form method="POST">
    <select name="recipient">
    <option>All</option><option>Teacher</option><option>Student</option><option>Parent</option>
    </select>
    <input name="subject" placeholder="Subject" required>
    <textarea name="body" placeholder="Message" required></textarea>
    <button>SAVE MESSAGE</button></form>
    <p>{{notice}}</p><h3>Message History</h3>
    {% for m in records %}<p><b>{{m['subject']}}</b> — {{m['recipient']}}<br>{{m['body']}}</p>
    {% for r in replies if r['message_id']==m['id'] %}
    <p>↳ <b>{{r['name']}}</b>: {{r['body']}} <small>{{r['created_at']}}</small></p>
    {% endfor %}<hr>{% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """,notice=notice,records=records)

@app.route("/announcements", methods=["GET","POST"])
def announcements():
    if not is_admin():
        return redirect("/")
    notice = ""
    if request.method == "POST":
        con = connect()
        con.execute(
            "INSERT INTO announcements(title,body) VALUES(?,?)",
            (request.form["title"],request.form["body"])
        )
        con.commit()
        con.close()
        notice = "Announcement saved."
    con = connect()
    records = con.execute("SELECT * FROM announcements ORDER BY id DESC").fetchall()
    con.close()
    return page("""
    <div class="card"><h2>School Announcement</h2>
    <form method="POST">
    <input name="title" placeholder="Title" required>
    <textarea name="body" placeholder="Announcement" required></textarea>
    <button>PUBLISH</button></form>
    <p>{{notice}}</p>
    {% for a in records %}<p><b>{{a['title']}}</b><br>{{a['body']}}</p><hr>{% endfor %}
    <a class="link" href="/dashboard">Back</a></div>
    """,notice=notice,records=records)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/user-logout")
def user_logout():
    session.clear()
    return redirect("/portal-login")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)


