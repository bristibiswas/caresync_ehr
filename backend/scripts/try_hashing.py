from app.core.security import hash_password, verify_password

first = hash_password("Secret#123")
second = hash_password("Secret#123")

print("Hash 1:", first)
print("Hash 2:", second)
print("Same password, different hashes?", first != second)
print("Correct password verifies:", verify_password("Secret#123", first))
print("Wrong password verifies:", verify_password("wrong", first))