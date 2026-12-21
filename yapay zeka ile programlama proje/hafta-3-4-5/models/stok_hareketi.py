from dataclasses import dataclass
from datetime import datetime


@dataclass
class StokHareketi:
    """Bir ürüne ait stok giriş veya çıkış hareketini temsil eder."""

    urun_id: int
    hareket_tipi: str
    miktar: int
    tarih: str = ""
    aciklama: str = ""
    id: int | None = None

    def __post_init__(self) -> None:
        self.hareket_tipi = self.hareket_tipi.upper().strip()
        if not self.tarih:
            self.tarih = datetime.now().strftime("%Y-%m-%d %H:%M")

    @classmethod
    def giris(cls, urun_id: int, miktar: int, aciklama: str = "Stok girişi") -> "StokHareketi":
        return cls(urun_id=urun_id, hareket_tipi="GIRIS", miktar=miktar, aciklama=aciklama)

    @classmethod
    def cikis(cls, urun_id: int, miktar: int, aciklama: str = "Stok çıkışı") -> "StokHareketi":
        return cls(urun_id=urun_id, hareket_tipi="CIKIS", miktar=miktar, aciklama=aciklama)