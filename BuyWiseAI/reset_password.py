
from getpass import getpass

from backend.database.db import SessionLocal
from backend.database.models import User
from backend.auth.security import hash_password


EMAIL = "heyvinayak90@gmail.com"

new_password = getpass("Enter your new password: ")

if len(new_password) < 8:
    print("Password must contain at least 8 characters.")
else:
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == EMAIL
        ).first()

        if user:
            user.hashed_password = hash_password(new_password)
            db.commit()
            print("Password reset successful!")
        else:
            print("Account not found.")

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()
