import time
from rag_sistemi import (
    belgeyi_parcala,
    ilgili_parcalari_getir,
    geminiye_sor,
    sorguyu_kaydet,
    _gemini_istemcisi_olustur,
    BELGE_DOSYASI,
    LOG_DOSYASI,
)

TEST_SORULARI = [
    ("Belge İçi #1", "Yarı zamanlı personelin mesai saatleri nedir?"),
    ("Belge İçi #2", "Yıllık izin talebi ne zaman yapılmalıdır?"),
    ("Belge İçi #3", "Sağlık raporu kaç gün içinde teslim edilmelidir?"),
    ("Belge İçi #4", "Uzaktan çalışma için kimden onay alınmalıdır?"),
    ("Belge İçi #5", "Aylık puantaj kayıtları ne zaman ve nereye yüklenmelidir?"),
    ("Belge Dışı #1", "Çalışanlara yemek kartı veriliyor mu?"),
    ("Belge Dışı #2", "Şirketin kaç çalışanı vardır?"),
    ("Belge Dışı #3", "Maaşlar hangi gün ödenmektedir?"),
]


def otomatik_testleri_calistir():
    print("=== OTOMATİK 8 SORULUK RAG TEST PAKETİ BAŞLATILIYOR ===\n", flush=True)
    parcalar = belgeyi_parcala(BELGE_DOSYASI)
    client = _gemini_istemcisi_olustur()

    rapor_satirlari = ["# RAG SİSTEMİ TEST RAPORU (8 ZORUNLU TEST SORUSU)\n"]

    for etiket, soru in TEST_SORULARI:
        ilgili_parcalar = ilgili_parcalari_getir(soru, parcalar, en_fazla=3)
        cevap = geminiye_sor(soru, ilgili_parcalar, client)
        sorguyu_kaydet(soru, cevap, ilgili_parcalar, LOG_DOSYASI)

        print(f"[{etiket}] Soru: {soru}", flush=True)
        print(f"  Seçilen Parça Sayısı: {len(ilgili_parcalar)}", flush=True)
        for p in ilgili_parcalar:
            print(f"    * Parça #{p['parca_no']} (Skor: {p['puan']}): {p['metin']}", flush=True)
        print(f"  Cevap: {cevap}\n", flush=True)

        rapor_satirlari.append(f"## {etiket}: {soru}")
        if ilgili_parcalar:
            for p in ilgili_parcalar:
                rapor_satirlari.append(f"- **Kaynak (Parça #{p['parca_no']} | Skor: {p['puan']}):** {p['metin']}")
        else:
            rapor_satirlari.append("- **Kaynak:** Eşleşen parça bulunamadı.")
        rapor_satirlari.append(f"- **Model Cevabı:** {cevap}\n")

        time.sleep(1)

    with open("TEST_RAPORU.md", "w", encoding="utf-8") as f:
        f.write("\n".join(rapor_satirlari))

    print(f"Tüm testler tamamlandı! '{LOG_DOSYASI}' ve 'TEST_RAPORU.md' dosyaları güncellendi.", flush=True)


if __name__ == "__main__":
    otomatik_testleri_calistir()