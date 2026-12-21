from datetime import datetime
from models.tedarikci import Tedarikci
from models.urun import Urun
from services.gemini_asistan import GeminiAsistan
from services.veri_tabani import VeriTabani
from models.siparis_onerisi import oneri_nesnesi_olustur
from utils.exceptions import GecersizMiktarHatasi, YetersizStokHatasi
from utils.logger import IslemLogger




def stok_listesi_goster(db: VeriTabani) -> None:
    urunler = db.urunleri_getir()
    tedarikciler = {t.id: t for t in db.tedarikcileri_getir() if t.id is not None}

    print("\n--- STOK VE TEDARİK LİSTESİ ---")
    print(f"{'ID':<4} {'Ürün Adı':<30} {'Kategori':<14} {'Stok':<6} {'Eşik':<6} {'Tedarikçi':<28} {'Durum'}")
    print("-" * 105)

    for u in urunler:
        t_ad = tedarikciler[u.tedarikci_id].ad if u.tedarikci_id in tedarikciler else "Bilinmiyor"
        durum = "KRİTİK" if u.kritik_mi() else "Normal"
        print(
            f"{str(u.id):<4} {u.ad[:29]:<30} {u.kategori[:13]:<14} "
            f"{u.mevcut_stok:<6} {u.kritik_esik:<6} {t_ad[:27]:<28} {durum}"
        )


def tedarikci_listesi_goster(db: VeriTabani) -> None:
    tedarikciler = db.tedarikcileri_getir()
    print("\n--- TEDARİKÇİ LİSTESİ ---")
    print(f"{'ID':<4} {'Tedarikçi Adı':<30} {'Teslim (Gün)':<14} {'Puan':<6} {'İletişim'}")
    print("-" * 85)
    for t in tedarikciler:
        print(
            f"{str(t.id):<4} {t.ad[:29]:<30} {t.teslim_suresi_gun:<14} "
            f"{t.guvenilirlik_puani:<6.1f} {t.iletisim}"
        )


def yeni_urun_ekle(db: VeriTabani) -> None:
    print("\n--- YENİ ÜRÜN EKLE ---")
    ad = input("Ürün adı: ").strip()
    kategori = input("Kategori: ").strip()
    birim_fiyat = float(input("Birim fiyat (TL): ").strip())
    mevcut_stok = int(input("Mevcut stok: ").strip())
    kritik_esik = int(input("Kritik eşik: ").strip())

    tedarikci_listesi_goster(db)
    tedarikci_id = int(input("Tedarikçi ID: ").strip())

    urun = Urun.stoklu_urun(
        ad=ad,
        kategori=kategori,
        birim_fiyat=birim_fiyat,
        mevcut_stok=mevcut_stok,
        kritik_esik=kritik_esik,
        tedarikci_id=tedarikci_id,
    )
    yeni_id = db.urun_ekle(urun)
    print(f"Ürün eklendi (ID: {yeni_id}).")


def yeni_tedarikci_ekle(db: VeriTabani) -> None:
    print("\n--- YENİ TEDARİKÇİ EKLE ---")
    ad = input("Tedarikçi adı: ").strip()
    iletisim = input("İletişim (e-posta/tel): ").strip()
    teslim_suresi = int(input("Teslim süresi (gün): ").strip() or "3")
    puan = float(input("Güvenilirlik puanı (0-5): ").strip() or "4.5")

    tedarikci = Tedarikci(
        ad=ad,
        iletisim=iletisim,
        teslim_suresi_gun=teslim_suresi,
        guvenilirlik_puani=puan,
    )
    yeni_id = db.tedarikci_ekle(tedarikci)
    print(f"Tedarikçi eklendi (ID: {yeni_id}).")


def stok_hareketi_isle(db: VeriTabani) -> None:
    stok_listesi_goster(db)
    try:
        urun_id = int(input("\nİşlem yapılacak Ürün ID: ").strip())
        tip = input("Hareket tipi (GIRIS / CIKIS): ").strip().upper()
        miktar = int(input("Miktar: ").strip())
        aciklama = input("Açıklama (opsiyonel): ").strip()

        if tip not in ("GIRIS", "CIKIS"):
            print("Hatalı hareket tipi! Sadece GIRIS veya CIKIS girilebilir.")
            return

        if miktar <= 0:
            raise GecersizMiktarHatasi(miktar)

        rows = db.sorgu_calistir(
            "SELECT ad, mevcut_stok FROM Urunler WHERE id = ?", (urun_id,)
        )
        if not rows:
            print("Ürün bulunamadı.")
            return

        urun_adi = str(rows[0]["ad"])
        mevcut = int(rows[0]["mevcut_stok"])

        if tip == "CIKIS" and miktar > mevcut:
            raise YetersizStokHatasi(urun_adi=urun_adi, mevcut=mevcut, istenen=miktar)

        yeni_stok = mevcut + miktar if tip == "GIRIS" else mevcut - miktar
        db.stok_guncelle(urun_id, yeni_stok)
        db.sorgu_calistir(
            """
            INSERT INTO StokHareketleri (urun_id, hareket_tipi, miktar, tarih, aciklama)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                urun_id,
                tip,
                miktar,
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                aciklama or None,
            ),
            commit=True,
        )
        print(f"Stok güncellendi. Yeni stok: {yeni_stok}")

    except ValueError:
        print("Hata: Lütfen geçerli bir sayı giriniz.")
    except (GecersizMiktarHatasi, YetersizStokHatasi) as hata:
        print(f"İşlem reddedildi: {hata}")



def gemini_oneri_al(db: VeriTabani, asistan: GeminiAsistan) -> None:
    stok_listesi_goster(db)
    urun_id = int(input("\nAnaliz edilecek Ürün ID: ").strip())
    urunler = {u.id: u for u in db.urunleri_getir() if u.id is not None}
    tedarikciler = {t.id: t for t in db.tedarikcileri_getir() if t.id is not None}

    urun = urunler.get(urun_id)
    if not urun:
        print("Ürün bulunamadı.")
        return

    t_ad = tedarikciler[urun.tedarikci_id].ad if urun.tedarikci_id in tedarikciler else "Bilinmiyor"
    hareket_rows = db.sorgu_calistir(
        "SELECT hareket_tipi, miktar, tarih, aciklama FROM StokHareketleri WHERE urun_id = ? ORDER BY id DESC LIMIT 10",
        (urun_id,),
    )
    hareketler = [dict(r) for r in hareket_rows]

    try:
        sonuc = asistan.stok_analizi_yap(urun, t_ad, hareketler)
        oneri = oneri_nesnesi_olustur(
            strateji=sonuc["strateji"],
            urun=urun,
            tedarikci_adi=t_ad,
            gerekce=sonuc["gerekce"],
        )

        print("\n--- GEMİNİ TEDARİK ÖNERİSİ ---")
        print(oneri.oneri_ozeti_yaz())
        print(f"Öncelik (AI)    : {sonuc['oncelik']}")
        print(f"AI Miktar Önerisi: {sonuc['onerilen_miktar']} | Sınıf Hesabı: {oneri.siparis_miktari_hesapla()}")
    except Exception as exc:
        print(f"Gemini API hatası: {exc}")



def menu() -> None:
    asistan = GeminiAsistan()
    with VeriTabani() as db:
        while True:
            print("\n=== ENVANTER VE TEDARİK ASİSTANI (HAFTA 1-2) ===")
            print("1 - Stok ve Tedarik Listesini Gör")
            print("2 - Tedarikçi Listesini Gör")
            print("3 - Yeni Ürün Ekle")
            print("4 - Yeni Tedarikçi Ekle")
            print("5 - Stok Giriş / Çıkış Yap")
            print("6 - Gemini API ile Tedarik Önerisi Al")
            print("0 - Çıkış")
            secim = input("Seçiminiz: ").strip()

            if secim == "1":
                stok_listesi_goster(db)
            elif secim == "2":
                tedarikci_listesi_goster(db)
            elif secim == "3":
                yeni_urun_ekle(db)
            elif secim == "4":
                yeni_tedarikci_ekle(db)
            elif secim == "5":
                stok_hareketi_isle(db)
            elif secim == "6":
                gemini_oneri_al(db, asistan)
            elif secim == "0":
                print("Çıkış yapılıyor...")
                break
            else:
                print("Geçersiz seçim.")

def bekleyen_onerileri_yonet(db: VeriTabani) -> None:
    oneriler = db.bekleyen_ai_onerilerini_getir()
    if not oneriler:
        print("\nBekleyen AI önerisi bulunmuyor.")
        return

    print("\n--- BEKLEYEN AI TEDARİK ÖNERİLERİ ---")
    for o in oneriler:
        tutar = o["onerilen_miktar"] * o["birim_fiyat"]
        print(
            f"ID: {o['id']} | Ürün: {o['urun_adi']} | Tedarikçi: {o['tedarikci_adi']} | "
            f"Miktar: {o['onerilen_miktar']} | Tutar: {tutar:,.2f} TL | "
            f"Öncelik: {o['oncelik']} | Strateji: {o['strateji']}"
        )

    try:
        oneri_id = int(input("\nİşlem yapılacak Öneri ID (Çıkış için 0): ").strip())
        if oneri_id == 0:
            return
        islem = input("İşlem seçin (ONAYLA / IPTAL): ").strip().upper()

        with IslemLogger(f"SIPARIS_{islem}_{oneri_id}") as log:
            if islem == "ONAYLA":
                db.siparis_onayla_atomik(oneri_id)
                log.bilgi(f"Öneri #{oneri_id} onaylandı; stok ve sipariş atomik güncellendi.")
                print("Sipariş onaylandı, stok ve tedarik kayıtları atomik olarak güncellendi.")
            elif islem == "IPTAL":
                db.siparis_iptal_et(oneri_id)
                log.bilgi(f"Öneri #{oneri_id} iptal edildi.")
                print("Sipariş önerisi iptal edildi.")
            else:
                print("Geçersiz işlem.")
    except (ValueError, Exception) as exc:
        print(f"Hata: {exc}")



if __name__ == "__main__":
    menu()