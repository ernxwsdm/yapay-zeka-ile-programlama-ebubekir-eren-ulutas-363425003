from dataclasses import dataclass


@dataclass
class Urun:
    """Envanterdeki bir ürünü ve stok eşik bilgilerini temsil eder."""

    ad: str
    kategori: str
    birim_fiyat: float
    mevcut_stok: int = 0
    kritik_esik: int = 10
    tedarikci_id: int = 1
    id: int | None = None

    @classmethod
    def temel_urun(cls, ad: str, kategori: str, birim_fiyat: float) -> "Urun":
        """Minimum bilgilerle (varsayılan stok ve kritik eşikle) ürün üretir."""
        return cls(
            ad=ad,
            kategori=kategori,
            birim_fiyat=birim_fiyat,
            mevcut_stok=0,
            kritik_esik=10,
            tedarikci_id=1,
        )

    @classmethod
    def stoklu_urun(
        cls,
        ad: str,
        kategori: str,
        birim_fiyat: float,
        mevcut_stok: int,
        kritik_esik: int,
        tedarikci_id: int,
        id: int | None = None,
    ) -> "Urun":
        """Tüm stok ve tedarikçi detaylarıyla ürün üretir."""
        return cls(
            id=id,
            ad=ad,
            kategori=kategori,
            birim_fiyat=birim_fiyat,
            mevcut_stok=mevcut_stok,
            kritik_esik=kritik_esik,
            tedarikci_id=tedarikci_id,
        )

    def kritik_mi(self) -> bool:
        """Mevcut stok kritik eşiğe eşit veya altındaysa True döner."""
        return self.mevcut_stok <= self.kritik_esik