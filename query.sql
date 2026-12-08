-- 1. Pembuatan database (dijalankan di pgAdmin/psql)
-- CREATE DATABASE krs_124140039;

-- 2. Tambahkan data diri mahasiswa (NIM 124140039) & ambil 3 mata kuliah di semester 3
INSERT INTO mahasiswa (nim, nama, prodi, angkatan)
VALUES ('124140039', 'Tarisa', 'Teknik Informatika', 2024);

INSERT INTO krs (nim, kode_matkul, semester)
VALUES 
    ('124140039', 'IF25-22014', 3),
    ('124140039', 'IF25-21001', 3),
    ('124140039', 'IF25-21002', 3);

-- 3. Query KRS lengkap semester 3 dengan JOIN tiga tabel (krs, mahasiswa, matkul)
SELECT 
    m.nim,
    m.nama AS nama_mahasiswa,
    mk.kode AS kode_matkul,
    mk.nama AS nama_matkul,
    mk.sks,
    k.semester
FROM krs k
JOIN mahasiswa m ON k.nim = m.nim
JOIN matkul mk ON k.kode_matkul = mk.kode
WHERE k.semester = 3;

-- 4. Query total SKS per mahasiswa yang di atas 6 (GROUP BY dan HAVING)
SELECT 
    m.nim,
    m.nama AS nama_mahasiswa,
    SUM(mk.sks) AS total_sks
FROM krs k
JOIN mahasiswa m ON k.nim = m.nim
JOIN matkul mk ON k.kode_matkul = mk.kode
GROUP BY m.nim, m.nama
HAVING SUM(mk.sks) > 6;