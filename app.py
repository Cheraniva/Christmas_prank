
import os
import turso_serverless
from flask import Flask, render_template, request, redirect, flash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "christmas-demo-local-key")


def get_db():
    return turso_serverless.connect(
        os.environ["TURSO_DATABASE_URL"],
        auth_token=os.environ["TURSO_AUTH_TOKEN"]
    )


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS prank_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instagram_id TEXT NOT NULL,
            prank_password TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/submit", methods=["POST"])
def submit():
    instagram_id = request.form.get("username", "").strip()
    prank_password = request.form.get("demo_word", "")

    if not instagram_id or not prank_password:
        flash("Please fill both fields.")
        return redirect("/login")

    if len(instagram_id) > 100 or len(prank_password) > 100:
        flash("Input is too long.")
        return redirect("/login")

    # Create the table if it doesn't exist
    init_db()

    conn = get_db()

    conn.execute(
        """INSERT INTO prank_entries
        (instagram_id, prank_password)
        VALUES (?, ?)""",
        (instagram_id, prank_password)
    )

    conn.commit()
    conn.close()

    return redirect("/surprise")


@app.route("/surprise")
def surprise():
    return render_template("surprise.html")


if __name__ == "__main__":
    app.run(debug=True)
