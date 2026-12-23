from typing import List

def ortalama_hesapla(sayilar: List[float]) -> float:
    """Verilen sayı listesinin aritmetik ortalamasını döndürür."""
    if not sayilar:
        raise ValueError("Liste boş olamaz.")
    return sum(sayilar) / len(sayilar)

def faktoriyel(n: int) -> int:
    """Negatif olmayan bir tam sayının faktöriyelini hesaplar."""
    if n < 0:
        raise ValueError("Negatif sayıların faktöriyeli tanımsızdır.")
    sonuc = 1
    for i in range(2, n + 1):
        sonuc *= i
    return sonuc
