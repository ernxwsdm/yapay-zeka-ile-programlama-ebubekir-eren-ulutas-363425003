from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "envanter.log"


class IslemLogger:
    """İşlem ve AI çağrılarını .log dosyasına kaydeden Context Manager."""

    def __init__(self, islem_adi: str, log_path: Path = LOG_FILE) -> None:
        self.islem_adi = islem_adi
        self.log_path = Path(log_path)
        self.baslangic: datetime | None = None

    def _yaz(self, seviye: str, mesaj: str) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        zaman = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        satir = f"[{zaman}] [{seviye}] [{self.islem_adi}] {mesaj}\n"
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(satir)

    def bilgi(self, mesaj: str) -> None:
        self._yaz("INFO", mesaj)

    def hata(self, mesaj: str) -> None:
        self._yaz("ERROR", mesaj)

    def __enter__(self) -> "IslemLogger":
        self.baslangic = datetime.now()
        self._yaz("INFO", "İşlem başlatıldı.")
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        sure = (
            (datetime.now() - self.baslangic).total_seconds()
            if self.baslangic
            else 0.0
        )
        if exc_type is not None:
            self._yaz("ERROR", f"İşlem hata ile sonlandı: {exc_type.__name__}: {exc_val} ({sure:.2f} sn)")
        else:
            self._yaz("INFO", f"İşlem başarıyla tamamlandı. ({sure:.2f} sn)")
        # False döndürerek oluşan hatanın üst katmana iletilmesini sağlarız
        return False
