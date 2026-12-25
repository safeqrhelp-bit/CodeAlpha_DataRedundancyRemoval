import os
import re
from difflib import SequenceMatcher

from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)
url = os.getenv("DATABASE_URL", "sqlite:///data.db")
app.config["SQLALCHEMY_DATABASE_URI"] = url.replace("postgres://", "postgresql://", 1)
db = SQLAlchemy(app)


class Record(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(10), unique=True, nullable=False)


with app.app_context():
    db.create_all()


def clean(data):
    name = " ".join(str(data.get("name", "")).split()).title()
    email = str(data.get("email", "")).strip().lower()
    phone = re.sub(r"\D", "", str(data.get("phone", "")))
    if len(phone) == 12 and phone.startswith("91"):
        phone = phone[2:]
    return name, email, phone


def reply(status, message, code):
    return jsonify(status=status, message=message), code


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/records")
def add_record():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return reply("invalid", "Send a JSON object.", 400)
    name, email, phone = clean(data)
    if not (2 <= len(name) <= 100 and len(email) <= 120
            and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
            and len(phone) == 10):
        return reply("invalid", "Enter a valid name, email and 10 digit phone.", 400)

    if Record.query.filter((Record.email == email) | (Record.phone == phone)).first():
        return reply("redundant", "Email or phone already exists. Not added.", 409)

    similar = any(
        SequenceMatcher(None, name, r.name).ratio() >= 0.85 for r in Record.query.all()
    )
    if similar and data.get("confirm") is not True:
        return reply("review", "A similar name exists. Confirm if this is a different person.", 202)

    db.session.add(Record(name=name, email=email, phone=phone))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return reply("redundant", "Email or phone already exists. Not added.", 409)
    return reply("unique", "Record added.", 201)


if __name__ == "__main__":
    app.run()
