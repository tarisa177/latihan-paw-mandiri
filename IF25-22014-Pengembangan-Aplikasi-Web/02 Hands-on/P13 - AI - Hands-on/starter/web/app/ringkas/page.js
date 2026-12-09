"use client";

import { useRef, useState } from "react";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [galat, setGalat] = useState("");
  const [hasil, setHasil] = useState(null);
  const abortRef = useRef(null);

  async function handleRingkas(e) {
    e.preventDefault();
    setGalat("");

    const controller = new AbortController();
    abortRef.current = controller;
    setMemuat(true);

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
      const res = await fetch(`${apiUrl}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });

      const data = await res.json().catch(() => ({}));

      if (res.status === 502) {
        throw new Error(
          data.detail || "Galat 502: Layanan AI gagal merespons atau format keluaran tidak valid."
        );
      }
      if (!res.ok) {
        const pesanDetail = Array.isArray(data.detail)
          ? data.detail.map((d) => d.msg).join(", ")
          : data.detail;
        throw new Error(pesanDetail || `Permintaan gagal dengan kode ${res.status}.`);
      }

      setHasil(data);
    } catch (err) {
      if (err.name === "AbortError") {
        setGalat("Proses peringkasan dibatalkan oleh pengguna.");
      } else {
        setGalat(
          err.message || "Gagal terhubung ke server FastAPI. Pastikan server backend masih aktif."
        );
      }
    } finally {
      setMemuat(false);
      abortRef.current = null;
    }
  }

  function handleBatalkan() {
    if (abortRef.current) {
      abortRef.current.abort();
    }
  }

  function ubahPoin(index, nilaiBaru) {
    setHasil((prev) => {
      const poinBaru = [...prev.poin];
      poinBaru[index] = nilaiBaru;
      return { ...prev, poin: poinBaru };
    });
  }

  return (
    <main style={{ maxWidth: "680px", margin: "2rem auto", padding: "0 1rem", fontFamily: "sans-serif" }}>
      <h1>Ringkas pengumuman</h1>

      <form onSubmit={handleRingkas} style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
        <label htmlFor="teks-pengumuman">
          Teks Pengumuman ({teks.length} / 4900 karakter, minimal 50):
        </label>
        <textarea
          id="teks-pengumuman"
          rows={6}
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          placeholder="Tempel teks pengumuman minimal 50 karakter di sini..."
          style={{ padding: "0.75rem", fontSize: "1rem" }}
        />

        <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
          <button type="submit" disabled={memuat} style={{ padding: "0.5rem 1rem" }}>
            {memuat ? "Sedang meringkas..." : "Ringkas"}
          </button>

          {memuat && (
            <button type="button" onClick={handleBatalkan} style={{ padding: "0.5rem 1rem" }}>
              Batalkan
            </button>
          )}
        </div>
      </form>

      {memuat && (
        <p style={{ marginTop: "1rem", color: "#1d4ed8" }}>
          Memuat ringkasan... Perkiraan waktu: sekitar 2–5 detik.
        </p>
      )}

      {galat && (
        <div
          role="alert"
          style={{
            marginTop: "1rem",
            padding: "0.75rem",
            backgroundColor: "#fee2e2",
            color: "#991b1b",
            borderRadius: "6px",
          }}
        >
          {galat}
        </div>
      )}

      {hasil && (
        <section
          style={{
            marginTop: "1.5rem",
            padding: "1rem",
            border: "1px solid #d1d5db",
            borderRadius: "8px",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
            <strong>Hasil Ringkasan (Dapat Diedit)</strong>
            <span
              style={{
                backgroundColor: "#e0e7ff",
                color: "#1e40af",
                padding: "0.2rem 0.6rem",
                borderRadius: "999px",
                fontSize: "0.85rem",
                fontWeight: "bold",
              }}
            >
              Dibuat AI
            </span>
          </div>

          <div style={{ marginBottom: "0.75rem" }}>
            <label htmlFor="kategori-ai" style={{ display: "block", marginBottom: "0.25rem" }}>
              Kategori:
            </label>
            <select
              id="kategori-ai"
              value={hasil.kategori}
              onChange={(e) => setHasil({ ...hasil, kategori: e.target.value })}
              style={{ padding: "0.4rem" }}
            >
              <option value="Akademik">Akademik</option>
              <option value="Kemahasiswaan">Kemahasiswaan</option>
              <option value="Umum">Umum</option>
            </select>
          </div>

          <div>
            <p style={{ marginBottom: "0.5rem" }}>Poin Ringkasan:</p>
            {hasil.poin.map((item, idx) => (
              <input
                key={idx}
                type="text"
                value={item}
                onChange={(e) => ubahPoin(idx, e.target.value)}
                style={{
                  display: "block",
                  width: "100%",
                  padding: "0.5rem",
                  marginBottom: "0.5rem",
                }}
              />
            ))}
          </div>
        </section>
      )}
    </main>
  );
}