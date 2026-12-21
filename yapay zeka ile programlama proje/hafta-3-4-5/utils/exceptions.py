class EnvanterHatasi(Exception):
    """Tüm envanter işlemleri için temel istisna sınıfı."""


class YetersizStokHatasi(EnvanterHatasi):
    """Çıkış yapılmak istenen miktar mevcut stoktan fazla olduğunda fırlatılır."""

    def __init__(self, urun_adi: str, mevcut: int, istenen: int) -> None:
        self.urun_adi = urun_adi
        self.mevcut = mevcut
        self.istenen = istenen
        super().__init__(
            f"Yetersiz stok! '{urun_adi}' için mevcut stok: {mevcut}, istenen çıkış: {istenen}."
        )


class GecersizMiktarHatasi(EnvanterHatasi):
    """Sıfır, negatif veya geçersiz bir miktar girildiğinde fırlatılır."""

    def __init__(self, miktar: int) -> None:
        self.miktar = miktar
        super().__init__(f"Geçersiz miktar: {miktar}. Miktar 0'dan büyük bir tam sayı olmalıdır.")
