def zorunlu_metin_al(etiket: str) -> str:
    while True:
        deger = input(etiket).strip()
        if deger:
            return deger
        print("Uyarı: Bu alan boş bırakılamaz. Lütfen tekrar deneyin.")


def pozitif_tam_sayi_al(etiket: str, sifir_olabilir: bool = False) -> int:
    while True:
        ham = input(etiket).strip()
        try:
            sayi = int(ham)
            if (sifir_olabilir and sayi >= 0) or (not sifir_olabilir and sayi > 0):
                return sayi
            alt_sinir = "0 veya daha büyük" if sifir_olabilir else "0'dan büyük"
            print(f"Uyarı: Lütfen {alt_sinir} bir tam sayı giriniz.")
        except ValueError:
            print("Uyarı: Geçersiz giriş! Lütfen yalnızca tam sayı giriniz.")


def pozitif_ondalik_al(etiket: str) -> float:
    while True:
        ham = input(etiket).strip().replace(",", ".")
        try:
            sayi = float(ham)
            if sayi > 0:
                return sayi
            print("Uyarı: Lütfen 0'dan büyük bir sayısal değer giriniz.")
        except ValueError:
            print("Uyarı: Geçersiz giriş! Örnek format: 125.50")
