import sqlite3, hashlib

DB = "ctf.db"
conn = sqlite3.connect(DB)
c = conn.cursor()

c.execute("DROP TABLE IF EXISTS posts")
c.execute("DROP TABLE IF EXISTS users")

c.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, title TEXT, content TEXT)")
c.execute("CREATE TABLE users (username TEXT, password TEXT, salt TEXT)")

posts = [
    ("First Post", "Hello world!"),
    ("CTF Tips", "Try SQL Injection to explore."),
    ("Random", "This is just a filler post."),
]
for t, ct in posts:
    c.execute("INSERT INTO posts (title, content) VALUES (?, ?)", (t, ct))

salt = "XyZ9!"
password = "admin123"
hash_val = hashlib.md5((password + salt).encode()).hexdigest()

c.execute("INSERT INTO users VALUES (?, ?, ?)", ("admin", hash_val, salt))

conn.commit()
conn.close()
print("[+] Database initialized")
