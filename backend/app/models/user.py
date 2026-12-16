from datetime import datetime

import bcrypt
from sqlalchemy import DateTime, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.data.database import Base

# bcrypt only uses the first 72 bytes of a password; longer input is truncated.
_BCRYPT_MAX_BYTES = 72
_BCRYPT_ROUNDS = 11


class User(Base):
    __tablename__ = "Users"

    id: Mapped[int] = mapped_column("Id", primary_key=True)
    email: Mapped[str] = mapped_column("Email", String(100))
    password_hash: Mapped[str] = mapped_column("PasswordHash", String(255))
    role: Mapped[str] = mapped_column("Role", String(20))
    name: Mapped[str] = mapped_column("Name", String(100))
    created_at: Mapped[datetime] = mapped_column("CreatedAt", DateTime, default=datetime.now)

    def set_password(self, password: str) -> None:
        secret = password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
        self.password_hash = bcrypt.hashpw(secret, bcrypt.gensalt(rounds=_BCRYPT_ROUNDS)).decode("utf-8")

    def verify_password(self, password: str) -> bool:
        secret = password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
        try:
            return bcrypt.checkpw(secret, self.password_hash.encode("utf-8"))
        except ValueError:
            return False


Index("IX_Users_Email", User.email, unique=True)
