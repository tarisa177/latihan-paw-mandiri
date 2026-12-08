from fastapi import FastAPI, HTTPException, Response, status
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

# Ganti angka 5 di bawah dengan digit terakhir NIM kamu (jika 0, tetap 5)
A = 5

# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Bagian 3 No. 1: Model Request dan Response
class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=3, max_length=20, examples=["IF25-22025"])
    nama: str = Field(..., min_length=3, max_length=100, examples=["Kecerdasan Buatan"])
    sks: int = Field(..., ge=1, le=6, examples=[3])

class MatkulOut(BaseModel):
    kode: str
    nama: str
    sks: int

# Bagian 2 No. 4: Endpoint sapaan
@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}! Selamat datang di API KRS."}

# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(sks: int | None = None, batas: int = 5 + A):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]

# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(payload: MatkulIn):
    for m in DATA:
        if m["kode"] == payload.kode:
            raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    matkul_baru = payload.model_dump()
    DATA.append(matkul_baru)
    return matkul_baru

# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, payload: MatkulIn):
    for index, m in enumerate(DATA):
        if m["kode"] == kode:
            matkul_baru = payload.model_dump()
            DATA[index] = matkul_baru
            return matkul_baru
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str):
    for index, m in enumerate(DATA):
        if m["kode"] == kode:
            DATA.pop(index)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")