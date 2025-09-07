from flask import Flask, request, jsonify
import sqlite3, hashlib, time

app = Flask(__name__)
DB = "ctf.db"

failed_attempts = 0
blocked_until = 0

@app.route("/")
def index():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Welcome to Blog</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {
                background: #f8f9fa;
                font-family: Arial, sans-serif;
            }
            .container {
                max-width: 700px;
                margin-top: 100px;
                text-align: center;
            }
            .card {
                border-radius: 15px;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }
            .card h1 {
                color: #0d6efd;
                margin-bottom: 20px;
            }
            .links a {
                display: block;
                margin: 10px 0;
                text-decoration: none;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card p-5">
                <h1>Welcome to Blog!</h1>
                <p class="text-muted">Explore posts or try searching for something interesting.</p>
                <div class="links">
                    <a href="/search?title=test" class="btn btn-outline-primary">🔍 Search posts</a>
                    <a href="/flag?key=demo" class="btn btn-outline-danger">🚩 Submit flag</a>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

@app.route("/search")
def search():
    title = request.args.get("title", "")
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    # ❌ dễ bị SQL Injection
    query = f"SELECT id, title, content FROM posts WHERE title LIKE '%{title}%'"
    print("[DEBUG QUERY]", query)
    try:
        c.execute(query)
        rows = c.fetchall()
    except Exception as e:
        rows = [("Error", str(e))]
    conn.close()
    return jsonify(rows)

@app.route("/flag")
def flag():
    global failed_attempts, blocked_until

    now = time.time()
    if now < blocked_until:
        return jsonify({"msg": "Too many attempts. Try again later."}), 429

    key = request.args.get("key", "")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT password, salt FROM users WHERE username='admin'")
    row = c.fetchone()
    conn.close()

    if not row:
        return jsonify({"msg": "No admin user"}), 500

    stored_hash, salt = row
    test_hash = hashlib.md5((key + salt).encode()).hexdigest()

    if test_hash == stored_hash:
        failed_attempts = 0
        return jsonify({"flag": "CTF{sql_injection_to_hash_cracking}"})

    failed_attempts += 1
    if failed_attempts >= 3:
        blocked_until = now + 120  # block 1 min
        return jsonify({"msg": "Too many failed attempts. Endpoint blocked for 2 minute."}), 429

    return jsonify({"msg": f"Wrong key. Attempts left: {3 - failed_attempts}"}), 403

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
