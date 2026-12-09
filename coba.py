from sqlalchemy import select
from sqlalchemy.orm import Session

try:
    from app.database import Base, engine
    from app.models import Matkul
except ImportError:
    from database import Base, engine
    from models import Matkul

Base.metadata.create_all(bind=engine)

with Session(engine) as db:
    cek = db.scalar(select(Matkul).where(Matkul.kode == "IF25-23001"))
    if not cek:
        mk_baru = Matkul(kode="IF25-23001", nama="Kecerdasan Buatan", sks=3)
        db.add(mk_baru)
        db.commit()
        print("Berhasil menambah mata kuliah baru!\n")

    stmt = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    daftar_matkul = db.scalars(stmt).all()

    print("=== Daftar Mata Kuliah 3 SKS (Urut Nama) ===")
    for m in daftar_matkul:
        print(f"{m.kode} - {m.nama} ({m.sks} SKS)")