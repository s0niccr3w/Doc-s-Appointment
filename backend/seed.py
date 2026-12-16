"""Create three demo accounts (one per role) if they do not exist yet.

Usage (from the backend folder, after `alembic upgrade head`):

    python seed.py
"""

from app.data.database import SessionLocal
from app.models import User

DEMO_USERS = [
    ("admin@test.com", "Admin@123", "Admin User", "Admin"),
    ("doctor@test.com", "Doctor@123", "Doctor User", "Doctor"),
    ("patient@test.com", "Patient@123", "Patient User", "Patient"),
]


def main() -> None:
    with SessionLocal() as db:
        for email, password, name, role in DEMO_USERS:
            if db.query(User).filter(User.email == email).first():
                print(f"exists   {role:<8} {email}")
                continue
            user = User(email=email, name=name, role=role, password_hash="")
            user.set_password(password)
            db.add(user)
            db.commit()
            print(f"created  {role:<8} {email} / {password}")


if __name__ == "__main__":
    main()
