from pathlib import Path
import sqlite3
from typing import Any

from models.tedarikci import Tedarikci
from models.urun import Urun

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "database" / "envanter.db"


class VeriTabani:
    """SQLite bağlantısını ve parametreli veritabanı işlemlerini yönetir."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.conn: sqlite3.Connection | None = None

    def __enter__(self) -> "VeriTabani":
        self.baglan()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.conn is not None:
            if exc_type is not None:
                self.conn.rollback()
            else:
                self.conn.commit()
        self.kapat()

    def baglan(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        return self.conn

    def kapat(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def sorgu_calistir(
        self, sql: str, params: tuple[Any, ...] = (), commit: bool = False
    ) -> list[sqlite3.Row]:
        if self.conn is None:
            self.baglan()
        assert self.conn is not None
        cursor = self.conn.execute(sql, params)
        rows = cursor.fetchall()
        if commit:
            self.conn.commit()
        return rows

    def tedarikcileri_getir(self) -> list[Tedarikci]:
        rows = self.sorgu_calistir(
            "SELECT id, ad, iletisim, teslim_suresi_gun, guvenilirlik_puani FROM Tedarikciler ORDER BY ad"
        )
        return [
            Tedarikci(
                id=row["id"],
                ad=row["ad"],
                iletisim=row["iletisim"] or "",
                teslim_suresi_gun=row["teslim_suresi_gun"],
                guvenilirlik_puani=row["guvenilirlik_puani"],
            )
            for row in rows
        ]

    def urunleri_getir(self) -> list[Urun]:
        rows = self.sorgu_calistir(
            """
            SELECT id, ad, kategori, birim_fiyat, mevcut_stok, kritik_esik, tedarikci_id
            FROM Urunler
            ORDER BY id
            """
        )
        return [
            Urun.stoklu_urun(
                id=row["id"],
                ad=row["ad"],
                kategori=row["kategori"],
                birim_fiyat=row["birim_fiyat"],
                mevcut_stok=row["mevcut_stok"],
                kritik_esik=row["kritik_esik"],
                tedarikci_id=row["tedarikci_id"],
            )
            for row in rows
        ]

    def urun_ekle(self, urun: Urun) -> int:
        if self.conn is None:
            self.baglan()
        assert self.conn is not None
        cursor = self.conn.execute(
            """
            INSERT INTO Urunler (ad, kategori, birim_fiyat, mevcut_stok, kritik_esik, tedarikci_id)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                urun.ad,
                urun.kategori,
                urun.birim_fiyat,
                urun.mevcut_stok,
                urun.kritik_esik,
                urun.tedarikci_id,
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def stok_guncelle(self, urun_id: int, yeni_stok: int) -> None:
        self.sorgu_calistir(
            "UPDATE Urunler SET mevcut_stok = ? WHERE id = ?",
            (yeni_stok, urun_id),
            commit=True,
        )

    def tedarikci_ekle(self, tedarikci: Tedarikci) -> int:
        if self.conn is None:
            self.baglan()
        assert self.conn is not None
        cursor = self.conn.execute(
            """
            INSERT INTO Tedarikciler (ad, iletisim, teslim_suresi_gun, guvenilirlik_puani)
            VALUES (?, ?, ?, ?)
            """,
            (
                tedarikci.ad,
                tedarikci.iletisim,
                tedarikci.teslim_suresi_gun,
                tedarikci.guvenilirlik_puani,
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def urun_sil(self, urun_id: int) -> None:
        self.sorgu_calistir("DELETE FROM Urunler WHERE id = ?", (urun_id,), commit=True)

    def tedarikci_sil(self, tedarikci_id: int) -> None:
        self.sorgu_calistir("DELETE FROM Tedarikciler WHERE id = ?", (tedarikci_id,), commit=True)

    def ai_oneri_kaydet(
        self,
        urun_id: int,
        onerilen_miktar: int,
        strateji: str,
        oncelik: str,
        gerekce: str,
        durum: str = "BEKLEMEDE",
    ) -> int:
        """Üretilen AI önerisini AiOnerileri tablosuna kaydeder."""
        if self.conn is None:
            self.baglan()
        assert self.conn is not None
        cursor = self.conn.execute(
            """
            INSERT INTO AiOnerileri (urun_id, onerilen_miktar, strateji, oncelik, gerekce, durum)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (urun_id, onerilen_miktar, strateji, oncelik, gerekce, durum),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def bekleyen_ai_onerilerini_getir(self) -> list[sqlite3.Row]:
        return self.sorgu_calistir(
            """
            SELECT a.id, a.urun_id, u.ad AS urun_adi, u.birim_fiyat,
                   t.id AS tedarikci_id, t.ad AS tedarikci_adi,
                   a.onerilen_miktar, a.strateji, a.oncelik, a.gerekce, a.durum
            FROM AiOnerileri a
            JOIN Urunler u ON u.id = a.urun_id
            JOIN Tedarikciler t ON t.id = u.tedarikci_id
            WHERE a.durum = 'BEKLEMEDE'
            ORDER BY a.id DESC
            """
        )

    def siparis_onayla_atomik(self, oneri_id: int) -> None:
        """AI önerisini onaylar, TedarikSiparisleri ekler, stoku ve hareketi atomik günceller."""
        if self.conn is None:
            self.baglan()
        assert self.conn is not None

        with self.conn:  # Hata olursa otomatik rollback, başarıda otomatik commit
            row = self.conn.execute(
                """
                SELECT a.id, a.urun_id, a.onerilen_miktar, a.durum,
                       u.tedarikci_id, u.mevcut_stok, u.birim_fiyat
                FROM AiOnerileri a
                JOIN Urunler u ON u.id = a.urun_id
                WHERE a.id = ?
                """,
                (oneri_id,),
            ).fetchone()

            if not row:
                raise ValueError(f"AI önerisi bulunamadı (ID: {oneri_id}).")
            if row["durum"] != "BEKLEMEDE":
                raise ValueError(f"Bu öneri zaten '{row['durum']}' durumunda.")

            miktar = int(row["onerilen_miktar"])
            yeni_stok = int(row["mevcut_stok"]) + miktar
            toplam_tutar = round(miktar * float(row["birim_fiyat"]), 2)

            self.conn.execute(
                "UPDATE AiOnerileri SET durum = 'ONAYLANDI' WHERE id = ?",
                (oneri_id,),
            )
            self.conn.execute(
                """
                INSERT INTO TedarikSiparisleri (urun_id, tedarikci_id, miktar, toplam_tutar, durum)
                VALUES (?, ?, ?, ?, 'ONAYLANDI')
                """,
                (row["urun_id"], row["tedarikci_id"], miktar, toplam_tutar),
            )
            self.conn.execute(
                "UPDATE Urunler SET mevcut_stok = ? WHERE id = ?",
                (yeni_stok, row["urun_id"]),
            )
            self.conn.execute(
                """
                INSERT INTO StokHareketleri (urun_id, hareket_tipi, miktar, tarih, aciklama)
                VALUES (?, 'GIRIS', ?, datetime('now', 'localtime'), ?)
                """,
                (row["urun_id"], miktar, f"AI Öneri #{oneri_id} onaylandı"),
            )

    def siparis_iptal_et(self, oneri_id: int) -> None:
        """Bekleyen AI önerisini iptal eder."""
        if self.conn is None:
            self.baglan()
        assert self.conn is not None
        with self.conn:
            cursor = self.conn.execute(
                "UPDATE AiOnerileri SET durum = 'IPTAL' WHERE id = ? AND durum = 'BEKLEMEDE'",
                (oneri_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError(f"Bekleyen AI önerisi bulunamadı (ID: {oneri_id}).")

    def urun_ara_filtrele(
        self,
        ad: str = "",
        kategori: str = "",
        tedarikci_id: int | None = None,
        sadece_kritik: bool = False,
    ) -> list[sqlite3.Row]:
        """Ürün adı, kategori, tedarikçi ve kritik stok durumuna göre dinamik filtreleme yapar."""
        sorgu = """
            SELECT u.id, u.ad, u.kategori, u.birim_fiyat, u.mevcut_stok,
                   u.kritik_esik, t.ad AS tedarikci_adi
            FROM Urunler u
            JOIN Tedarikciler t ON t.id = u.tedarikci_id
            WHERE 1 = 1
        """
        params: list[Any] = []

        if ad.strip():
            sorgu += " AND u.ad LIKE ?"
            params.append(f"%{ad.strip()}%")
        if kategori.strip():
            sorgu += " AND u.kategori LIKE ?"
            params.append(f"%{kategori.strip()}%")
        if tedarikci_id is not None:
            sorgu += " AND u.tedarikci_id = ?"
            params.append(tedarikci_id)
        if sadece_kritik:
            sorgu += " AND u.mevcut_stok <= u.kritik_esik"

        sorgu += " ORDER BY u.id"
        return self.sorgu_calistir(sorgu, tuple(params))

    def tedarik_siparisi_sil(self, siparis_id: int) -> None:
        """Onaylanmış tedarik siparişlerinin doğrudan silinmesini engeller."""
        rows = self.sorgu_calistir(
            "SELECT durum FROM TedarikSiparisleri WHERE id = ?", (siparis_id,)
        )
        if not rows:
            raise ValueError(f"Tedarik siparişi bulunamadı (ID: {siparis_id}).")
        if rows[0]["durum"] == "ONAYLANDI":
            raise PermissionError(
                "Onaylanmış bir tedarik siparişi doğrudan silinemez! "
                "Lütfen stok düzeltme hareketi veya iptal süreci kullanın."
            )
        self.sorgu_calistir(
            "DELETE FROM TedarikSiparisleri WHERE id = ?", (siparis_id,), commit=True
        )
