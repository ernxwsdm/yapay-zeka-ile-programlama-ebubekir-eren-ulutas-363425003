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