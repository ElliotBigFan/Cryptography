import hashlib

# Info lấy từ SQLi (ví dụ)
hash_from_db = "0d077969d5ad5db659cc5bcaaccf4108"  # MD5("admin123XyZ9!")
salt_from_db = "XyZ9!"

wordlist = ["123456", "password", "admin", "qwerty", "letmein", "admin123"]

for word in wordlist:
    test_hash = hashlib.md5((word + salt_from_db).encode()).hexdigest()
    if test_hash == hash_from_db:
        print(f"[+] Password found: {word}")
        break
