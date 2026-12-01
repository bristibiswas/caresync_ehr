import jwt

from app.core.security import create_access_token, decode_access_token

token = create_access_token(user_id=1, role="admin")
print("Token:", token)
print("Decoded:", decode_access_token(token))

tampered = token[:-5] + "XXXXX"
try:
    decode_access_token(tampered)
except jwt.InvalidTokenError as error:
    print("Tampered token rejected:", type(error).__name__)