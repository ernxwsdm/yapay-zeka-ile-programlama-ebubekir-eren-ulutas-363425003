from abc import ABC, abstractmethod
import math

from models.urun import Urun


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


class KritikStokOnerisi(SiparisOnerisi):
    """Kritik eşik altındaki ürünler için standart dengeleme siparişi önerir."""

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
        miktar = self.siparis_miktari_hesapla()
        tahmini_tutar = miktar * self.urun.birim_fiyat
        return (
            f"[KRİTİK STOK] {self.urun.ad} | Önerilen: {miktar} adet "
            f"| Tahmini Tutar: {tahmini_tutar:,.2f} TL | Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


class MevsimselTalepOnerisi(SiparisOnerisi):
    """Mevsimsel talep artışına göre ekstra tamponlu sipariş önerir."""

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
        miktar = self.siparis_miktari_hesapla()
        tahmini_tutar = miktar * self.urun.birim_fiyat
        return (
            f"[MEVSİMSEL TALEP] {self.urun.ad} (Çarpan: {self.talep_carpani}x) | "
            f"Önerilen: {miktar} adet | Tahmini Tutar: {tahmini_tutar:,.2f} TL | "
            f"Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


class AcilTedarikOnerisi(SiparisOnerisi):
    """Stok tükenmek üzereyken veya sıfırlandığında hızlı/yüksek öncelikli sipariş önerir."""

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
        miktar = self.siparis_miktari_hesapla()
        tahmini_tutar = miktar * self.urun.birim_fiyat
        return (
            f"[ACİL TEDARİK!] {self.urun.ad} | Önerilen: {miktar} adet "
            f"| Tahmini Tutar: {tahmini_tutar:,.2f} TL | Tedarikçi: {self.tedarikci_adi}\n"
            f"  Gerekçe: {self.gerekce}"
        )


def oneri_nesnesi_olustur(
    strateji: str, urun: Urun, tedarikci_adi: str, gerekce: str
) -> SiparisOnerisi:
    """Gemini API'den dönen strateji adına göre uygun alt sınıf nesnesini döndürür."""
    harita: dict[str, type[SiparisOnerisi]] = {
        "KritikStokOnerisi": KritikStokOnerisi,
        "MevsimselTalepOnerisi": MevsimselTalepOnerisi,
        "AcilTedarikOnerisi": AcilTedarikOnerisi,
    }
    sinif = harita.get(strateji, KritikStokOnerisi)
    return sinif(urun=urun, tedarikci_adi=tedarikci_adi, gerekce=gerekce)
