from dataclasses import dataclass


@dataclass
class Tedarikci:
    """Ürün sağlayan tedarikçi bilgilerini temsil eder."""

    ad: str
    iletisim: str = ""
    teslim_suresi_gun: int = 3
    guvenilirlik_puani: float = 4.5
    id: int | None = None

    @classmethod
    def hizli_kayit(cls, ad: str, iletisim: str = "") -> "Tedarikci":
        """Ad ve iletişim bilgisiyle varsayılan puan/sürede tedarikçi oluşturur."""
        return cls(ad=ad, iletisim=iletisim)