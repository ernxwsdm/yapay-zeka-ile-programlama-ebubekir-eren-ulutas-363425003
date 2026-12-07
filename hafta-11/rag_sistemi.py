import os
import re
import string
import time
from datetime import datetime
from google import genai
from google.genai import types

MODEL_ADI = "gemini-3.5-flash"
BELGE_DOSYASI = "kurum_belgesi.txt"
LOG_DOSYASI = "rag_log.txt"


def _env_dosyasini_yukle(env_yolu: str = ".env") -> None:
    """
    Proje dizinindeki .env dosyasını okur ve tanımlı anahtarları
    ortam değişkenlerine (os.environ) aktarır.
    """
    if not os.path.exists(env_yolu):
        return

    try:
        with open(env_yolu, "r", encoding="utf-8") as dosya:
            for satir in dosya:
                satir = satir.strip()
                if not satir or satir.startswith("#") or "=" not in satir:
                    continue
                anahtar, deger = satir.split("=", 1)
                anahtar = anahtar.strip()
                deger = deger.strip().strip('"').strip("'")
                if anahtar and anahtar not in os.environ:
                    os.environ[anahtar] = deger
    except Exception as e:
        print(f"[UYARI] .env dosyası okunurken hata oluştu: {e}")


def belgeyi_parcala(dosya_yolu: str = BELGE_DOSYASI) -> list[str]:
    """
    Kurum belgesini okur ve anlamlı küçük parçalara (satır/madde bazlı chunk) ayırır.
    """
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            icerik = dosya.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"'{dosya_yolu}' dosyası bulunamadı.")
    except Exception as e:
        raise RuntimeError(f"Belge okunurken beklenmeyen bir hata oluştu: {e}")

    return [satir.strip() for satir in icerik.splitlines() if satir.strip()]


def kelimelere_ayir(metin: str) -> list[str]:
    """
    Metni Türkçe karakterlere uygun şekilde küçük harfe çevirir,
    noktalama işaretlerini temizler ve kelimelere böler.
    """
    metin = metin.replace("İ", "i").replace("I", "ı").lower()
    temiz_metin = re.sub(rf"[{re.escape(string.punctuation)}]", " ", metin)
    etkisiz_kelimeler = {
        "ve", "veya", "ile", "mi", "mı", "mu", "mü", "ne", "nedir",
        "hangi", "kaç", "kim", "kimden", "için", "göre", "kadar",
        "bir", "bu", "şu", "o", "da", "de", "en", "çok", "az"
    }
    return [
        kelime for kelime in temiz_metin.split()
        if len(kelime) > 1 and kelime not in etkisiz_kelimeler
    ]


def _turkce_kok_yaklasimi(kelime: str) -> str:
    """
    Türkçe sondan eklemeli kelimelerde gövde eşleşmesi için basit kısaltma uygular.
    """
    return kelime[:5] if len(kelime) >= 6 else kelime


def benzerlik_hesapla(soru: str, parca: str) -> float:
    """
    Soru ile bir belge parçası arasındaki ortak/ilgili kelimelere göre
    0 ile 1 arasında sayısal benzerlik puanı üretir.
    """
    soru_kelimeleri = kelimelere_ayir(soru)
    parca_kelimeleri = kelimelere_ayir(parca)

    if not soru_kelimeleri or not parca_kelimeleri:
        return 0.0

    soru_kume = set(soru_kelimeleri)
    parca_kume = set(parca_kelimeleri)

    tam_eslesme = soru_kume.intersection(parca_kume)
    soru_kokler = {_turkce_kok_yaklasimi(k) for k in soru_kume}
    parca_kokler = {_turkce_kok_yaklasimi(k) for k in parca_kume}
    kok_eslesme = soru_kokler.intersection(parca_kokler)

    eslesme_puani = (len(tam_eslesme) * 1.0 + len(kok_eslesme) * 0.5) / (len(soru_kume) * 1.5)
    return round(min(eslesme_puani, 1.0), 4)


def ilgili_parcalari_getir(soru: str, parcalar: list[str], en_fazla: int = 3, esik_deger: float = 0.15) -> list[dict]:
    """
    Tüm parçaları puanlar, büyükten küçüğe sıralar ve eşik değerin üzerindeki
    en ilgili en fazla 3 parçayı döndürür.
    """
    puanli_parcalar = []
    for indeks, parca in enumerate(parcalar, start=1):
        puan = benzerlik_hesapla(soru, parca)
        if puan >= esik_deger:
            puanli_parcalar.append({
                "parca_no": indeks,
                "metin": parca,
                "puan": puan
            })

    puanli_parcalar.sort(key=lambda x: x["puan"], reverse=True)
    return puanli_parcalar[:en_fazla]


def geminiye_sor(soru: str, ilgili_parcalar: list[dict], client: genai.Client) -> str:
    """
    Seçilen bağlamı ve kullanıcı sorusunu sistem kurallarıyla birlikte Gemini API'ye gönderir.
    Geçici 503/429 hatalarında kısa bekleme ile tekrar dener.
    """
    if not ilgili_parcalar:
        return "Bu bilgi kurum belgesinde bulunmamaktadır."

    baglam_satirlari = [
        f"[Kaynak #{p['parca_no']}]: {p['metin']}" for p in ilgili_parcalar
    ]
    baglam_metni = "\n".join(baglam_satirlari)

    sistem_talimati = (
        "Sen bir kurumsal bilgi asistanısın. Görevin YALNIZCA sana verilen 'KURUM BELGESİ BAĞLAMI' "
        "içindeki bilgilere dayanarak kullanıcının sorusunu kısa, net ve doğru bir şekilde yanıtlamaktır.\n"
        "KESİN KURALLAR:\n"
        "1. Bağlamda yer almayan hiçbir bilgiyi kendi genel kültüründen veya tahminlerinden tamamlama.\n"
        "2. Eğer sorunun cevabı verilen bağlamda açıkça bulunmuyorsa, başka hiçbir açıklama yapmadan "
        "tam olarak şu cümleyi yaz: 'Bu bilgi kurum belgesinde bulunmamaktadır.'\n"
        "3. Cevabını üretirken kullandığın bilginin sonunda parantez içinde kaynak numarasını belirt (örnek: [Kaynak #4])."
    )

    kullanici_mesaji = (
        f"KURUM BELGESİ BAĞLAMI:\n{baglam_metni}\n\n"
        f"KULLANICI SORUSU:\n{soru}"
    )

    maks_deneme = 3
    for deneme in range(1, maks_deneme + 1):
        try:
            yanit = client.models.generate_content(
                model=MODEL_ADI,
                contents=kullanici_mesaji,
                config=types.GenerateContentConfig(
                    system_instruction=sistem_talimati,
                    temperature=0.0,
                ),
            )
            if not yanit.text:
                raise RuntimeError("Modelden boş yanıt döndü.")
            return yanit.text.strip()
        except Exception as e:
            hata_metni = str(e)
            gecici_hata = "503" in hata_metni or "UNAVAILABLE" in hata_metni or "429" in hata_metni
            if gecici_hata and deneme < maks_deneme:
                bekleme_suresi = deneme * 2
                print(f"[BİLGİ] API geçici olarak yoğun ({deneme}/{maks_deneme}). {bekleme_suresi} sn sonra tekrar deneniyor...")
                time.sleep(bekleme_suresi)
                continue
            raise RuntimeError(f"Gemini API iletişim hatası: {e}")


def sorguyu_kaydet(soru: str, cevap: str, kaynaklar: list[dict], dosya_yolu: str = LOG_DOSYASI) -> None:
    """
    Soruyu, üretilen cevabı, kullanılan kaynakları ve tarih/saat bilgisini rag_log.txt dosyasına kaydeder.
    """
    zaman_damgasi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    kaynak_ozeti = (
        ", ".join([f"Parça #{k['parca_no']} (Skor: {k['puan']})" for k in kaynaklar])
        if kaynaklar else "Eşleşen kaynak bulunamadı"
    )

    log_kaydi = (
        f"[{zaman_damgasi}]\n"
        f"SORU     : {soru}\n"
        f"KAYNAKLAR: {kaynak_ozeti}\n"
        f"CEVAP    : {cevap}\n"
        f"{'-' * 60}\n"
    )

    try:
        with open(dosya_yolu, "a", encoding="utf-8") as log_dosyasi:
            log_dosyasi.write(log_kaydi)
    except Exception as e:
        print(f"[UYARI] Log dosyasına yazılırken hata oluştu: {e}")


def _gemini_istemcisi_olustur() -> genai.Client:
    """
    API anahtarını önce .env dosyasından ve ortam değişkenlerinden (GEMINI_API_KEY) okur.
    İkisinde de yoksa çalışma anında kullanıcıdan ister.
    """
    _env_dosyasini_yukle(".env")
    api_anahtari = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_anahtari:
        print("Bilgi: '.env' veya 'GEMINI_API_KEY' ortam değişkeni bulunamadı.")
        api_anahtari = input("Lütfen Gemini API Anahtarınızı girin: ").strip()

    if not api_anahtari:
        raise ValueError("Geçerli bir Gemini API anahtarı girilmedi.")

    return genai.Client(api_key=api_anahtari)


def rag_sistemi_calistir() -> None:
    """
    Tüm RAG sürecini yönetir.
    """
    print("=" * 65)
    print("   YAPAY ZEKÂ DESTEKLİ KURUMSAL RAG BİLGİ SİSTEMİ")
    print("=" * 65)

    try:
        parcalar = belgeyi_parcala(BELGE_DOSYASI)
        print(f"Kurum belgesi başarıyla yüklendi. Toplam parça sayısı: {len(parcalar)}")
        client = _gemini_istemcisi_olustur()
        print(f"Gemini API bağlantısı hazır (Model: {MODEL_ADI}).")
        print("Çıkmak için 'q' yazıp Enter'a basın.\n")
    except Exception as e:
        print(f"\n[BAŞLATMA HATASI] {e}")
        return

    while True:
        try:
            soru = input("Sorunuzu girin (Çıkış için 'q'): ").strip()
            if soru.lower() == "q":
                print("\nSistemden çıkılıyor. İyi çalışmalar!")
                break
            if not soru:
                print("Lütfen boş bir soru girmeyin.\n")
                continue

            ilgili_parcalar = ilgili_parcalari_getir(soru, parcalar, en_fazla=3)
            cevap = geminiye_sor(soru, ilgili_parcalar, client)

            print("\n" + "-" * 65)
            print(f"KULLANICI SORUSU      : {soru}")
            print(f"TOPLAM BELGE PARÇASI  : {len(parcalar)}")
            print("BULUNAN İLGİLİ PARÇALAR:")
            if ilgili_parcalar:
                for p in ilgili_parcalar:
                    print(f"  - [Parça #{p['parca_no']}] (Benzerlik Puanı: {p['puan']}) -> {p['metin']}")
            else:
                print("  - Eşik değer üzerinde ilgili parça bulunamadı.")
            print(f"\nNİHAİ CEVAP           : {cevap}")
            print("-" * 65 + "\n")

            sorguyu_kaydet(soru, cevap, ilgili_parcalar, LOG_DOSYASI)

        except KeyboardInterrupt:
            print("\n\nKullanıcı tarafından sonlandırıldı.")
            break
        except Exception as e:
            print(f"\n[İŞLEM HATASI] Beklenmeyen bir durum oluştu: {e}\n")


if __name__ == "__main__":
    rag_sistemi_calistir()