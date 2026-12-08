from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

# TODO: GET /matkul dan POST /matkul memakai basis data (409 bila kode sudah ada)
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

try:
    from .database import Base, engine, get_db
    from .models import Matkul
except ImportError:
    from database import Base, engine, get_db
    from models import Matkul

Base.metadata.create_all(bind=engine)


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=5, max_length=15)
    nama: str = Field(..., min_length=3, max_length=100)
    sks: int = Field(..., ge=1, le=6)


class MatkulOut(MatkulIn):
    model_config = {"from_attributes": True}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = 14, db: Session = Depends(get_db)):
    stmt = select(Matkul)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    return db.scalars(stmt.limit(batas)).all()


@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah_matkul(payload: MatkulIn, db: Session = Depends(get_db)):
    sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == payload.kode))
    if sudah_ada:
        raise HTTPException(status_code=409, detail=f"Kode mata kuliah '{payload.kode}' sudah ada")
    matkul_baru = Matkul(**payload.model_dump())
    db.add(matkul_baru)
    db.commit()
    db.refresh(matkul_baru)
    return matkul_baru