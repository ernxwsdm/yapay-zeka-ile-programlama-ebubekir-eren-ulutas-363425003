import csv
from datetime import datetime
from pathlib import Path

from services.veri_tabani import VeriTabani

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"


class RaporServisi:
    """Envanter, tedarikçi ve stok hareket raporlarını üretir ve dışa aktarır."""

    def __init__(self, db: VeriTabani, rapor_klasoru: Path = REPORTS_DIR) -> None:
        self.db = db
        self.rapor_klasoru = Path(rapor_klasoru)

    def _dosya_yolu(self, on_ek: str, uzanti: str) -> Path:
        self.rapor_klasoru.mkdir(parents=True, exist_ok=True)
        zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
        return self.rapor_klasoru / f"{on_ek}_{zaman}.{uzanti}"

    def tedarikci_maliyet_raporu(self) -> list[dict]:
        rows = self.db.sorgu_calistir(
            """
            SELECT t.ad AS tedarikci_adi,
                   COUNT(s.id) AS siparis_sayisi,
                   COALESCE(SUM(s.miktar), 0) AS toplam_miktar,
                   COALESCE(SUM(s.toplam_tutar), 0) AS toplam_maliyet
            FROM Tedarikciler t
            LEFT JOIN TedarikSiparisleri s ON s.tedarikci_id = t.id AND s.durum = 'ONAYLANDI'
            GROUP BY t.id, t.ad
            ORDER BY toplam_maliyet DESC
            """
        )
        return [dict(r) for r in rows]

    def kritik_stok_raporu(self) -> list[dict]:
        rows = self.db.sorgu_calistir(
            """
            SELECT u.id, u.ad, u.kategori, u.mevcut_stok, u.kritik_esik,
                   (u.kritik_esik - u.mevcut_stok) AS eksik_miktar,
                   t.ad AS tedarikci_adi, t.teslim_suresi_gun
            FROM Urunler u
            JOIN Tedarikciler t ON t.id = u.tedarikci_id
            WHERE u.mevcut_stok <= u.kritik_esik
            ORDER BY eksik_miktar DESC, u.mevcut_stok ASC
            """
        )
        return [dict(r) for r in rows]

    def gunluk_hareket_raporu(self, tarih_prefix: str | None = None) -> list[dict]:
        hedef_tarih = tarih_prefix or datetime.now().strftime("%Y-%m-%d")
        rows = self.db.sorgu_calistir(
            """
            SELECT h.id, u.ad AS urun_adi, h.hareket_tipi, h.miktar, h.tarih,
                   COALESCE(h.aciklama, '-') AS aciklama
            FROM StokHareketleri h
            JOIN Urunler u ON u.id = h.urun_id
            WHERE h.tarih LIKE ?
            ORDER BY h.id DESC
            """,
            (f"{hedef_tarih}%",),
        )
        return [dict(r) for r in rows]

    def csv_disa_aktar(self, baslik: str, veriler: list[dict]) -> Path:
        if not veriler:
            raise ValueError("Dışa aktarılacak kayıt bulunamadı.")
        dosya = self._dosya_yolu(baslik, "csv")
        alanlar = list(veriler[0].keys())
        with dosya.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=alanlar)
            writer.writeheader()
            writer.writerows(veriler)
        return dosya

    def txt_disa_aktar(self, baslik: str, rapor_adi: str, veriler: list[dict]) -> Path:
        if not veriler:
            raise ValueError("Dışa aktarılacak kayıt bulunamadı.")
        dosya = self._dosya_yolu(baslik, "txt")
        satirlar = [
            f"=== {rapor_adi.upper()} ===",
            f"Oluşturulma Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "-" * 70,
        ]
        for idx, kayit in enumerate(veriler, start=1):
            ozet = " | ".join(f"{k}: {v}" for k, v in kayit.items())
            satirlar.append(f"{idx}. {ozet}")
        dosya.write_text("\n".join(satirlar), encoding="utf-8")
        return dosya
