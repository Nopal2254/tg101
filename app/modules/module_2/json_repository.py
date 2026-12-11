# Siparis verilerini JSON dosyasinda kalici olarak saklayan repository.
import json
import os
from datetime import datetime

from .base import OrderItem, OrderError
from .implementations import StandardOrder, ExpressOrder, CorporateOrder
from .repository import OrderRepository


class SerializationError(OrderError):
    # Siparis verisi JSON'a cevrilemediginde veya okunamadiginda firlatilan hata.
    pass


class JsonOrderRepository(OrderRepository):
    # Siparisleri bellekte tutan ve JSON dosyasina yazip okuyan repository.

    TYPE_MAP = {
        "standard": StandardOrder,
        "express": ExpressOrder,
        "corporate": CorporateOrder,
    }
    EXTRA_FIELD_MAP = {
        "standard": "delivery_days",
        "express": "express_fee",
        "corporate": "discount_rate",
    }

    def __init__(self, storage=None, file_path="orders.json"):
        # Ust sinif kurulumuna ek olarak hedef JSON dosya yolunu belirler.
        self.file_path = file_path
        super().__init__(storage)

    @property
    def file_path(self):
        # Kalici kaydin yazilacagi JSON dosya yolunu dondurur.
        return self._file_path

    @file_path.setter
    def file_path(self, value):
        # Dosya yolu bos olmayan bir metin olmalidir.
        if not isinstance(value, str) or not value.strip():
            raise OrderError("Dosya yolu bos olamaz.")
        self._file_path = value.strip()

    def order_to_dict(self, order):
        # Bir siparis nesnesini JSON'a yazilabilir sozluge cevirir.
        ozet = order.get_order_summary()
        tur = ozet.get("type")
        extra_alan = self.EXTRA_FIELD_MAP.get(tur)
        return {
            "order_id": order.order_id,
            "type": tur,
            "customer_name": order.customer_name,
            "status": order.status,
            "order_date": order.order_date.isoformat(),
            "cancellation_reason": order.cancellation_reason,
            "extra": {extra_alan: ozet.get(extra_alan)} if extra_alan else {},
            "items": [
                {
                    "sku": kalem.product_sku,
                    "quantity": kalem.quantity,
                    "unit_price": kalem.unit_price,
                }
                for kalem in order.items
            ],
        }

    def dict_to_order(self, data):
        # Sozluk bicimindeki kayittan gecerli durum gecisleriyle siparis kurar.
        if not isinstance(data, dict):
            raise SerializationError("Kayit bir sozluk olmalidir.")
        tur = str(data.get("type", "")).strip().lower()
        if tur not in self.TYPE_MAP:
            raise SerializationError(f"Bilinmeyen siparis turu: {data.get('type')}")
        try:
            kalemler = [
                OrderItem(k["sku"], k["quantity"], k["unit_price"])
                for k in data.get("items", [])
            ]
            sinif = self.TYPE_MAP[tur]
            extra_alan = self.EXTRA_FIELD_MAP[tur]
            extra_deger = data.get("extra", {}).get(extra_alan)
            if extra_deger is None:
                siparis = sinif(data["order_id"], data["customer_name"], kalemler)
            else:
                siparis = sinif(
                    data["order_id"], data["customer_name"], kalemler,
                    **{extra_alan: extra_deger}
                )
        except KeyError as hata:
            raise SerializationError(f"Kayitta eksik alan: {hata}") from hata
        except OrderError as hata:
            raise SerializationError(f"Kayit gecersiz deger iceriyor: {hata}") from hata
        hedef_durum = data.get("status", "created")
        if hedef_durum in ("approved", "packed"):
            siparis.status = "approved"
        if hedef_durum == "packed":
            siparis.status = "packed"
        if hedef_durum == "cancelled":
            siparis.cancellation_reason = data.get("cancellation_reason")
            siparis.status = "cancelled"
        return siparis

    def save_to_file(self):
        # Tum siparisleri JSON dosyasina yazarak kalici hale getirir.
        veri = [self.order_to_dict(o) for o in self.all_orders()]
        try:
            with open(self._file_path, "w", encoding="utf-8") as dosya:
                json.dump(veri, dosya, ensure_ascii=False, indent=2)
        except OSError as hata:
            raise SerializationError(f"Dosyaya yazilamadi: {hata}") from hata
        return len(veri)

    def load_from_file(self):
        # JSON dosyasindaki kayitlari okuyup repositora yukler.
        if not os.path.exists(self._file_path):
            raise SerializationError(f"Dosya bulunamadi: {self._file_path}")
        try:
            with open(self._file_path, "r", encoding="utf-8") as dosya:
                veri = json.load(dosya)
        except OSError as hata:
            raise SerializationError(f"Dosya okunamadi: {hata}") from hata
        except json.JSONDecodeError as hata:
            raise SerializationError(f"Dosya gecerli JSON degil: {hata}") from hata
        if not isinstance(veri, list):
            raise SerializationError("Dosya icerigi bir liste olmalidir.")
        for kayit in veri:
            self.add(self.dict_to_order(kayit))
        return len(veri)

    @staticmethod
    def parse_date(iso_metin):
        # 'YYYY-AA-GG saat:dakika' bicimindeki metni datetime'a cevirir.
        try:
            return datetime.fromisoformat(str(iso_metin))
        except ValueError as hata:
            raise SerializationError(f"Gecersiz tarih bicimi: {iso_metin}") from hata

    @classmethod
    def from_file(cls, file_path):
        # Verilen dosyadan doldurulmus yeni repository ornegini uretir.
        repo = cls(file_path=file_path)
        repo.load_from_file()
        return repo
