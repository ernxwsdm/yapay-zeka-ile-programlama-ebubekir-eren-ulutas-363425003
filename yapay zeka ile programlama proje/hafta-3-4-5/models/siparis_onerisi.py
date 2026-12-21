from abc import ABC, abstractmethod
import math

from models.urun import Urun


class Tutar:
    """Stok ve sipariş tutarları için operatör destekli değer nesnesi."""

    def __init__(self, miktar: int, birim_fiyat: float) -> None:
        self.miktar = int(miktar)
        self.birim_fiyat = float(birim_fiyat)

    @property
    def toplam(self) -> float:
        return round(self.miktar * self.birim_fiyat, 2)

    def __add__(self, other: "Tutar") -> "Tutar":
        if not isinstance(other, Tutar):
            return NotImplemented
        yeni_miktar = self.miktar + other.miktar
        yeni_toplam = self.toplam + other.toplam
        ort_fiyat = yeni_toplam / yeni_miktar if yeni_miktar > 0 else 0.0
        return Tutar(miktar=yeni_miktar, birim_fiyat=ort_fiyat)

    def __sub__(self, other: "Tutar") -> "Tutar":
        if not isinstance(other, Tutar):
            return NotImplemented
        yeni_miktar = max(0, self.miktar - other.miktar)
        yeni_toplam = max(0.0, self.toplam - other.toplam)
        ort_fiyat = yeni_toplam / yeni_miktar if yeni_miktar > 0 else 0.0
        return Tutar(miktar=yeni_miktar, birim_fiyat=ort_fiyat)

    def __lt__(self, other: "Tutar") -> bool:
        return self.toplam < other.toplam if isinstance(other, Tutar) else NotImplemented

    def __gt__(self, other: "Tutar") -> bool:
        return self.toplam > other.toplam if isinstance(other, Tutar) else NotImplemented

    def __eq__(self, other: object) -> bool:
        return self.toplam == other.toplam if isinstance(other, Tutar) else NotImplemented

    def __repr__(self) -> str:
        return f"{self.miktar} adet | {self.toplam:,.2f} TL"


class SiparisOnerisi(ABC):
    """Tüm tedarik siparişi öneri stratejileri için soyut taban sınıf."""

    def __init__(self, urun: Urun, tedarikci_adi: str, gerekce: str = "") -> None:
        self.urun = urun
        self.tedarikci_adi = tedarikci_adi
        self.gerekce = gerekce

    @abstractmethod
    def siparis_miktari_hesapla(self) -> int:
        """Stratejiye göre önerilen sipariş miktarını hesaplar."""

    @abstractmethod
    def oneri_ozeti_yaz(self) -> str:
        """Önerinin konsolda gösterilecek özet metnini üretir."""

    def tutar_nesnesi(self) -> Tutar:
        return Tutar(self.siparis_miktari_hesapla(), self.urun.birim_fiyat)

    def __add__(self, other: "SiparisOnerisi") -> "BirlesikSiparisOnerisi":
        """Aynı tedarikçiye ait iki sipariş önerisini (+) operatörüyle birleştirir."""
        if not isinstance(other, SiparisOnerisi):
            return NotImplemented
        if self.tedarikci_adi != other.tedarikci_adi:
            raise ValueError(
                f"Farklı tedarikçilere ait öneriler birleştirilemez: "
                f"'{self.tedarikci_adi}' != '{other.tedarikci_adi}'"
            )
        kalemler: list[SiparisOnerisi] = []
        kalemler.extend(self.kalemler if isinstance(self, BirlesikSiparisOnerisi) else [self])
        kalemler.extend(other.kalemler if isinstance(other, BirlesikSiparisOnerisi) else [other])
        return BirlesikSiparisOnerisi(tedarikci_adi=self.tedarikci_adi, kalemler=kalemler)

    def __sub__(self, other: "SiparisOnerisi") -> float:
        return self.tutar_nesnesi().toplam - other.tutar_nesnesi().toplam

    def __lt__(self, other: "SiparisOnerisi") -> bool:
        return self.tutar_nesnesi() < other.tutar_nesnesi()

    def __gt__(self, other: "SiparisOnerisi") -> bool:
        return self.tutar_nesnesi() > other.tutar_nesnesi()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SiparisOnerisi):
            return NotImplemented
        return self.tutar_nesnesi() == other.tutar_nesnesi()


class BirlesikSiparisOnerisi(SiparisOnerisi):
    """Aynı tedarikçiye ait birden fazla önerinin birleştirilmiş halini temsil eder."""

    def __init__(self, tedarikci_adi: str, kalemler: list[SiparisOnerisi]) -> None:
        self.kalemler = kalemler
        super().__init__(
            urun=kalemler[0].urun,
            tedarikci_adi=tedarikci_adi,
            gerekce=f"{len(kalemler)} farklı ürün için birleştirilmiş tedarik siparişi.",
        )

    def toplam_tutar_nesnesi(self) -> Tutar:
        toplam = self.kalemler[0].tutar_nesnesi()
        for kalem in self.kalemler[1:]:
            toplam = toplam + kalem.tutar_nesnesi()
        return toplam

    def siparis_miktari_hesapla(self) -> int:
        return sum(k.siparis_miktari_hesapla() for k in self.kalemler)

    def oneri_ozeti_yaz(self) -> str:
        satirlar = [
            f"[BİRLEŞİK SİPARİŞ] Tedarikçi: {self.tedarikci_adi} | Kalem Sayısı: {len(self.kalemler)}"
        ]
        for idx, kalem in enumerate(self.kalemler, start=1):
            satirlar.append(
                f"  {idx}. {kalem.urun.ad} -> {kalem.siparis_miktari_hesapla()} adet "
                f"({kalem.tutar_nesnesi().toplam:,.2f} TL)"
            )
        toplam = self.toplam_tutar_nesnesi()
        satirlar.append(f"  TOPLAM: {toplam.miktar} adet | {toplam.toplam:,.2f} TL")
        return "\n".join(satirlar)


class KritikStokOnerisi(SiparisOnerisi):
    def __init__(
        self,
        urun: Urun,
        tedarikci_adi: str,
        gerekce: str = "Kritik stok seviyesi altına düşüldü.",
        guvenlik_katsayisi: float = 2.0,
    ) -> None:
        super().__init__(urun, tedarikci_adi, gerekce)
        self.guvenlik_katsayisi = guvenlik_katsayisi

    def siparis_miktari_hesapla(self) -> int:
        hedef_stok = math.ceil(self.urun.kritik_esik * self.guvenlik_katsayisi)
        return max(1, hedef_stok - self.urun.mevcut_stok)

    def oneri_ozeti_yaz(self) -> str:
        tutar = self.tutar_nesnesi()
        return (
            f"[KRİTİK STOK] {self.urun.ad} | Önerilen: {tutar.miktar} adet "
            f"| Tahmini Tutar: {tutar.toplam:,.2f} TL | Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


class MevsimselTalepOnerisi(SiparisOnerisi):
    def __init__(
        self,
        urun: Urun,
        tedarikci_adi: str,
        gerekce: str = "Mevsimsel talep artışı öngörüldü.",
        talep_carpani: float = 2.5,
    ) -> None:
        super().__init__(urun, tedarikci_adi, gerekce)
        self.talep_carpani = talep_carpani

    def siparis_miktari_hesapla(self) -> int:
        hedef_stok = math.ceil(self.urun.kritik_esik * self.talep_carpani)
        return max(5, hedef_stok - self.urun.mevcut_stok)

    def oneri_ozeti_yaz(self) -> str:
        tutar = self.tutar_nesnesi()
        return (
            f"[MEVSİMSEL TALEP] {self.urun.ad} (Çarpan: {self.talep_carpani}x) | "
            f"Önerilen: {tutar.miktar} adet | Tahmini Tutar: {tutar.toplam:,.2f} TL | "
            f"Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


class AcilTedarikOnerisi(SiparisOnerisi):
    def __init__(
        self,
        urun: Urun,
        tedarikci_adi: str,
        gerekce: str = "Stok tükenme riski! Acil tedarik gerekli.",
        acil_ek_pay: int = 10,
    ) -> None:
        super().__init__(urun, tedarikci_adi, gerekce)
        self.acil_ek_pay = acil_ek_pay

    def siparis_miktari_hesapla(self) -> int:
        eksik = max(0, self.urun.kritik_esik - self.urun.mevcut_stok)
        return max(10, eksik + self.urun.kritik_esik + self.acil_ek_pay)

    def oneri_ozeti_yaz(self) -> str:
        tutar = self.tutar_nesnesi()
        return (
            f"[ACİL TEDARİK!] {self.urun.ad} | Önerilen: {tutar.miktar} adet "
            f"| Tahmini Tutar: {tutar.toplam:,.2f} TL | Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


def oneri_nesnesi_olustur(
    strateji: str, urun: Urun, tedarikci_adi: str, gerekce: str
) -> SiparisOnerisi:
    harita: dict[str, type[SiparisOnerisi]] = {
        "KritikStokOnerisi": KritikStokOnerisi,
        "MevsimselTalepOnerisi": MevsimselTalepOnerisi,
        "AcilTedarikOnerisi": AcilTedarikOnerisi,
    }
    sinif = harita.get(strateji, KritikStokOnerisi)
    return sinif(urun=urun, tedarikci_adi=tedarikci_adi, gerekce=gerekce)
