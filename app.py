from flask import Flask, jsonify, render_template
import sqlite3

app = Flask(__name__)
DB = "coffee.db"

COFFEES = [
    ("Ethiopian Yirgacheffe", "Bright and floral with notes of lemon and jasmine."),
    ("Sumatra Mandheling", "Earthy and full-bodied with a smooth, low acidity."),
    ("Cold Brew Nitro", "Silky, naturally sweet and served ice cold."),
    ("Vanilla Latte", "Creamy espresso with a smooth vanilla finish."),
    ("Mexican Chiapas", "Mild and nutty with hints of chocolate."),
]

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""CREATE TABLE IF NOT EXISTS coffees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT NOT NULL,
        votes INTEGER NOT NULL DEFAULT 0
    )""")
    count = conn.execute("SELECT COUNT(*) FROM coffees").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO coffees (name, description) VALUES (?, ?)", COFFEES
        )
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/coffees", methods=["GET"])
def get_coffees():
    conn = get_db()
    rows = conn.execute("SELECT * FROM coffees ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/vote/<int:coffee_id>", methods=["POST"])
def vote(coffee_id):
    conn = get_db()
    conn.execute("UPDATE coffees SET votes = votes + 1 WHERE id = ?", (coffee_id,))
    conn.commit()
    row = conn.execute("SELECT * FROM coffees WHERE id = ?", (coffee_id,)).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Coffee not found"}), 404
    return jsonify(dict(row))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)