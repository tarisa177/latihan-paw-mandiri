from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
@app.get("/matkul")
def daftar_matkul(
    sks: int | None = Query(default=None, ge=1),
    batas: int = Query(default=5, ge=1),
):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]

# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
class MatkulIn(BaseModel):
    kode: str = Field(min_length=1)
    nama: str = Field(min_length=1)
    sks: int = Field(ge=1, le=6)

@app.post("/matkul", status_code=201)
def tambah_matkul(data: MatkulIn):
    for m in DATA:
        if m["kode"] == data.kode:
            raise HTTPException(status_code=409, detail="Kode sudah ada")
    baru = data.model_dump()
    DATA.append(baru)
    return baru

# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
@app.put("/matkul/{kode}")
def ubah_matkul(kode: str, data: MatkulIn):
    for m in DATA:
        if m["kode"] == kode:
            m["nama"] = data.nama
            m["sks"] = data.sks
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    for i, m in enumerate(DATA):
        if m["kode"] == kode:
            DATA.pop(i)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)