from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

try:
    from .database import Base
except ImportError:
    from database import Base


class Matkul(Base):
    __tablename__ = "matkul"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kode: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(String(100), nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(String(255), nullable=True)