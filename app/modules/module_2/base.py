# OrderBase soyut sinifi, siparis kalemi (OrderItem) ve hata tiplerinin tanimlari.
from abc import ABC, abstractmethod
from datetime import datetime


class OrderError(Exception):
    # Bu moduldeki tum hatalarin ortak taban sinifi (servis katmani bunu yakalar).
    pass


class InvalidStatusError(OrderError):
    # Gecersiz siparis durumu veya gecersiz durum gecisi icin hata.
    pass


class InvalidItemError(OrderError):
    # Siparise eklenemeyecek gecersiz kalem icin hata.
    pass


class OrderItem:
    # Siparisteki tek bir urunu (sku, adet, birim fiyat) temsil eder.

    def __init__(self, product_sku, quantity, unit_price):
        # Kalem ozelliklerini dogrulayarak ic alanlara atar.
        self.product_sku = product_sku
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def product_sku(self):
        # Urunun depodaki stok kodunu (SKU) dondurur.
        return self._product_sku

    @product_sku.setter
    def product_sku(self, value):
        # SKU bos bir metin olamaz; degilse InvalidItemError firlatir.
        if not isinstance(value, str) or not value.strip():
            raise InvalidItemError("SKU bos bir metin olamaz.")
        self._product_sku = value.strip()

    @property
    def quantity(self):
        # Siparis kalemindeki urun adedini dondurur.
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        # Adet en az 1 ve tam sayi olmalidir; degilse InvalidItemError firlatir.
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise InvalidItemError("Urun adedi 1 veya daha buyuk tam sayi olmalidir.")
        self._quantity = value

    @property
    def unit_price(self):
        # Urunun birim fiyatini dondurur.
        return self._unit_price

    @unit_price.setter
    def unit_price(self, value):
        # Birim fiyat 0'dan buyuk olmalidir; degilse InvalidItemError firlatir.
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise InvalidItemError("Birim fiyat 0'dan buyuk olmalidir.")
        self._unit_price = float(value)

    @property
    def line_total(self):
        # Kalem tutarini (adet x birim fiyat) hesaplayip dondurur.
        return round(self._quantity * self._unit_price, 2)


class OrderBase(ABC):
    # Tum siparis turlerinin ortak ozelliklerini tanimlayan soyut temel sinif.

    ALLOWED_TRANSITIONS = {
        "created": {"approved", "cancelled"},
        "approved": {"packed", "cancelled"},
        "packed": set(),
        "cancelled": set(),
    }
    VALID_STATUSES = frozenset(ALLOWED_TRANSITIONS.keys())

    def __init__(self, order_id, customer_name, items=None):
        # Kimlik, musteri ve kalemleri dogrular; toplami alt sinifa hesaplatir.
        self.order_id = order_id
        self.customer_name = customer_name
        self.items = items
        self._total_amount = 0.0
        self._order_date = datetime.now()
        self._status = "created"
        self._cancellation_reason = None
        self.total_amount = self.calculate_total()

    @property
    def order_id(self):
        # Siparisin benzersiz kimligini dondurur.
        return self._order_id

    @order_id.setter
    def order_id(self, value):
        # Siparis kimligi pozitif tam sayi olmalidir; degilse ValueError firlatir.
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError("order_id pozitif bir tam sayi olmalidir.")
        self._order_id = value

    @property
    def customer_name(self):
        # Siparisi veren musterinin adini dondurur.
        return self._customer_name

    @customer_name.setter
    def customer_name(self, value):
        # Musteri adi bos olamaz; bos gelirse ValueError firlatir.
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Musteri adi bos olamaz.")
        self._customer_name = value.strip()

    @property
    def items(self):
        # Siparis kalemlerinin listesini dondurur.
        return self._items

    @items.setter
    def items(self, value):
        # Kalemler None veya OrderItem listesi olmalidir; degilse InvalidItemError firlatir.
        if value is None:
            self._items = []
        elif isinstance(value, list) and all(isinstance(i, OrderItem) for i in value):
            self._items = list(value)
        else:
            raise InvalidItemError("items None veya OrderItem listesi olmalidir.")

    @property
    def total_amount(self):
        # Siparisin toplam tutarini dondurur.
        return self._total_amount

    @total_amount.setter
    def total_amount(self, value):
        # Toplam tutar negatif olamaz; negatifse ValueError firlatir.
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
            raise ValueError("Toplam tutar negatif olamaz.")
        self._total_amount = round(float(value), 2)

    @property
    def order_date(self):
        # Siparisin olusturuldugu tarih ve saati dondurur.
        return self._order_date

    @property
    def status(self):
        # Siparisin guncel durumunu dondurur.
        return self._status

    @status.setter
    def status(self, new_status):
        # Durum gecisini haritaya gore dogrular; kural disiysa InvalidStatusError firlatir.
        if new_status not in self.VALID_STATUSES:
            raise InvalidStatusError(f"Gecersiz durum: {new_status}")
        if new_status not in self.ALLOWED_TRANSITIONS[self._status]:
            raise InvalidStatusError(
                f"'{self._status}' durumundan '{new_status}' durumuna gecis yapilamaz."
            )
        self._status = new_status

    @property
    def cancellation_reason(self):
        # Iptal edilen siparisin iptal nedenini dondurur (yoksa None).
        return self._cancellation_reason

    @cancellation_reason.setter
    def cancellation_reason(self, value):
        # Iptal nedeni None veya bos olmayan metin olmalidir.
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError("Iptal nedeni bos bir metin olamaz.")
            value = value.strip()
        self._cancellation_reason = value

    @staticmethod
    def validate_transition(current_status, new_status):
        # Iki durum arasindaki gecisin izinli olup olmadigini guvenlice dondurur.
        return new_status in OrderBase.ALLOWED_TRANSITIONS.get(current_status, set())

    @classmethod
    def allowed_statuses(cls):
        # Gecerli siparis durumlarinin tam listesini dondurur.
        return sorted(cls.VALID_STATUSES)

    def add_item(self, item):
        # Siparise yeni kalem ekler ve toplam tutari yeniden hesaplar.
        if not isinstance(item, OrderItem):
            raise InvalidItemError("Eklenen kalem OrderItem olmalidir.")
        if self._status != "created":
            raise InvalidStatusError("Yeni kalem yalnizca 'created' durumunda eklenebilir.")
        self._items.append(item)
        self.total_amount = self.calculate_total()

    def subtotal(self):
        # Kalemlerin ham toplamini (indirim/ek ucret olmadan) hesaplar.
        return round(sum(item.line_total for item in self._items), 2)

    @abstractmethod
    def calculate_total(self):
        # Siparis turune gore toplam tutari hesaplar (alt siniflar override eder).
        pass

    @abstractmethod
    def get_order_summary(self):
        # Siparisle ilgili ozet bilgiler sozlugu dondurur (alt siniflar override eder).
        pass
