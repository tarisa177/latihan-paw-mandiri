from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

try:
    from .database import get_db
    from .models import Matkul
except ImportError:
    from database import get_db
    from models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=5, max_length=15)
    nama: str = Field(..., min_length=3, max_length=100)
    sks: int = Field(..., ge=1, le=6)
    deskripsi: str | None = Field(default=None, max_length=255)


class MatkulOut(MatkulIn):
    id: int
    model_config = {"from_attributes": True}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = 14, db: Session = Depends(get_db)):
    stmt = select(Matkul)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    return db.scalars(stmt.limit(batas)).all()


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(status_code=404, detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan")
    return matkul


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


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, payload: MatkulIn, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(status_code=404, detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan")

    if payload.kode != kode:
        bentrok = db.scalar(select(Matkul).where(Matkul.kode == payload.kode))
        if bentrok:
            raise HTTPException(status_code=409, detail=f"Kode mata kuliah '{payload.kode}' sudah digunakan")

    matkul.kode = payload.kode
    matkul.nama = payload.nama
    matkul.sks = payload.sks
    matkul.deskripsi = payload.deskripsi
    db.commit()
    db.refresh(matkul)
    return matkul


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str, db: Session = Depends(get_db)):
    matkul = db.scalar(select(Matkul).where(Matkul.kode == kode))
    if not matkul:
        raise HTTPException(status_code=404, detail=f"Mata kuliah dengan kode '{kode}' tidak ditemukan")
    db.delete(matkul)
    db.commit()