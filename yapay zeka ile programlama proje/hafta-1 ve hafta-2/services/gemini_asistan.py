import json
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types

from models.urun import Urun

load_dotenv()


class GeminiAsistan:
    """Gemini API kullanarak envanter ve tedarik önerileri üretir."""

    def __init__(self, model: str = "gemini-2.5-flash") -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = model
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None

    def stok_analizi_yap(
        self, urun: Urun, tedarikci_adi: str, son_hareketler: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Ürün ve hareket geçmişine göre yapılandırılmış tedarik önerisi döndürür."""
        if not self.client:
            raise RuntimeError("GEMINI_API_KEY tanımlı değil.")

        prompt = f"""
Sen bir envanter ve tedarik zinciri asistanısın. Aşağıdaki ürün ve stok hareket verilerine göre
tedarik önerisi üret. Yanıtını yalnızca geçerli bir JSON nesnesi olarak ver.

Ürün Bilgileri:
- Ad: {urun.ad}
- Kategori: {urun.kategori}
- Birim Fiyat: {urun.birim_fiyat} TL
- Mevcut Stok: {urun.mevcut_stok}
- Kritik Eşik: {urun.kritik_esik}
- Tedarikçi: {tedarikci_adi}

Son Stok Hareketleri:
{json.dumps(son_hareketler, ensure_ascii=False, indent=2)}

JSON Şeması:
{{
  "onerilen_miktar": <pozitif tam sayı>,
  "oncelik": "DUSUK" | "ORTA" | "YUKSEK" | "KRITIK",
  "strateji": "KritikStokOnerisi" | "MevsimselTalepOnerisi" | "AcilTedarikOnerisi",
  "gerekce": "<kısa ve net Türkçe açıklama>"
}}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
            ),
        )

        ham_metin = (response.text or "").strip()
        veri = json.loads(ham_metin)

        miktar = max(1, int(veri.get("onerilen_miktar", max(urun.kritik_esik * 2 - urun.mevcut_stok, 10))))
        return {
            "onerilen_miktar": miktar,
            "oncelik": str(veri.get("oncelik", "YUKSEK")),
            "strateji": str(veri.get("strateji", "KritikStokOnerisi")),
            "gerekce": str(veri.get("gerekce", "Kritik stok seviyesi nedeniyle sipariş önerildi.")),
            "kaynak": "GEMINI_API",
        }