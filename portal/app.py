"""Governance Portal: Assignment 9 Pipeline Rescue.

Week 9: nobody deploys this by hand any more. GitHub Actions lints, tests, builds,
deploys to dev, waits for an approval, deploys to prod and cuts a release.
Your lab stories (#1 /version, #2 CSV export) are added here through pull requests.

Four users, two access-control ideas from tonight's governance half:
  RBAC  - what you see depends on your ROLE (owner, steward, analyst)
  ABAC  - an EU analyst only sees EU rows: a policy on USER and DATA attributes
Every page shows which container served it, so you can watch replicas take turns.
"""
import datetime
import json
import os
import socket
from functools import wraps
from flask import Flask, request, session, redirect, url_for, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "week8-demo-only")
PASSWORD = os.environ.get("PORTAL_PASSWORD", "bigdata")
TARGET = os.environ.get("DEPLOY_TARGET", "local docker run")
HOST = socket.gethostname()

USERS = {  # username: attributes (the "A" in ABAC)
    "olivia": {"role": "owner",   "region": "US", "title": "Data owner (Head of Customer Analytics)"},
    "sam":    {"role": "steward", "region": "US", "title": "Data steward (Customer domain)"},
    "ana":    {"role": "analyst", "region": "US", "title": "Analyst, Chicago"},
    "eva":    {"role": "analyst", "region": "EU", "title": "Analyst, Dublin"},
}
CUSTOMERS = [  # synthetic rows, Sakila-style
    (1, "Mary Smith", "mary.smith@example.com", "US", 118.68),
    (2, "Patricia Johnson", "patricia.j@example.com", "US", 128.73),
    (3, "Linda Williams", "linda.w@example.com", "US", 135.74),
    (4, "Barbara Jones", "barbara.j@example.com", "US", 81.78),
    (5, "Aoife Murphy", "aoife.m@example.ie", "EU", 144.62),
    (6, "Lukas Schmidt", "lukas.s@example.de", "EU", 93.78),
    (7, "Chloe Martin", "chloe.m@example.fr", "EU", 151.67),
    (8, "Giulia Rossi", "giulia.r@example.it", "EU", 76.83),
]
AUDIT = []  # in-memory on purpose: each replica keeps its own (lesson: containers are ephemeral)

def mask(email):
    name, _, domain = email.partition("@")
    return name[0] + "***@" + domain

def visible_rows(user):
    a = USERS[user]
    rows = []
    for cid, name, email, region, ltv in CUSTOMERS:
        if a["role"] == "analyst" and a["region"] == "EU" and region != "EU":
            continue                       # ABAC: EU analysts see EU rows only
        shown = email if a["role"] in ("owner", "steward", "analyst") else mask(email)  # RBAC: analysts see masked email
        rows.append((cid, name, shown, region, ltv))
    return rows

def login_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*a, **k)
    return wrapper

PAGE = """<!doctype html><title>Governance Portal</title>
<style>body{font-family:Arial,sans-serif;margin:32px;color:#333}h1{color:#800000;font-family:Georgia}
.bar{background:#F2F3F4;border-left:6px solid #800000;padding:10px 14px;margin:12px 0}
table{border-collapse:collapse}td,th{border:1px solid #C9CED3;padding:6px 10px}th{background:#800000;color:#fff}
.chip{display:inline-block;background:#C99A2E;color:#fff;border-radius:10px;padding:2px 10px;font-size:13px}</style>
<h1>Governance Portal</h1>
<div class=bar>Served by container <b>{{host}}</b> &middot; running on <span class=chip>{{target}}</span></div>
{{body|safe}}"""

@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        u = request.form.get("username", "").strip().lower()
        if u in USERS and request.form.get("password") == PASSWORD:
            session["user"] = u
            AUDIT.append((datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), u, "login"))
            return redirect(url_for("home"))
        msg = "<p style='color:#B02A2A'>Wrong user or password.</p>"
    body = msg + """<form method=post><p>User: <input name=username placeholder='olivia, sam, ana or eva'></p>
    <p>Password: <input name=password type=password></p><button>Log in</button></form>
    <p>Users: olivia (owner), sam (steward), ana (US analyst), eva (EU analyst). The password is on the board.</p>"""
    return render_template_string(PAGE, host=HOST, target=TARGET, body=body)

@app.route("/")
@login_required
def home():
    u = session["user"]
    a = USERS[u]
    rows = visible_rows(u)
    AUDIT.append((datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), u, f"read customers ({len(rows)} rows)"))
    table = "<table><tr><th>id</th><th>name</th><th>email</th><th>region</th><th>lifetime value</th></tr>" + "".join(
        f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>${r[4]:.2f}</td></tr>" for r in rows) + "</table>"
    body = (f"<p>Logged in as <b>{u}</b>, {a['title']} &middot; role <b>{a['role']}</b>, region <b>{a['region']}</b> "
            f"&middot; <a href='/audit'>audit log</a> &middot; <a href='/logout'>log out</a></p>{table}")
    return render_template_string(PAGE, host=HOST, target=TARGET, body=body)

@app.route("/audit")
@login_required
def audit():
    if USERS[session["user"]]["role"] not in ("owner", "steward"):
        return render_template_string(PAGE, host=HOST, target=TARGET, body="<p>Only the owner and the steward can read the audit log.</p><a href='/'>back</a>"), 403
    items = "".join(f"<li>{t} &middot; {u} &middot; {w}</li>" for t, u, w in AUDIT[-50:])
    return render_template_string(PAGE, host=HOST, target=TARGET, body=f"<p>This container's audit log ({len(AUDIT)} events):</p><ul>{items}</ul><a href='/'>back</a>")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/healthz")
def healthz():
    return {"status": "ok", "host": HOST, "target": TARGET}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
