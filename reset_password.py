
from getpass import getpass

from backend.app.database import SessionLocal
from backend.app.models import User
from backend.app.core.security import hash_password

db = SessionLocal()

try:
    email = input("Enter your registered owner email: ").strip()

    user = db.query(User).filter(
        User.email == email,
        User.role == "ORG_OWNER"
    ).first()

    if not user:
        print("Owner account not found!")
    else:
        new_password = getpass("Enter your new password: ")
        confirm_password = getpass("Confirm your new password: ")

        if len(new_password) < 12:
            print("Password must contain at least 12 characters.")

        elif new_password != confirm_password:
            print("Passwords do not match!")

        else:
            user.password_hash = hash_password(new_password)
            db.commit()

            print("Password updated successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
