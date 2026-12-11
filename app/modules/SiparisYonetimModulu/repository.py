# Siparis verilerini sozluk uzerinden yoneten repository katmani.
from .base import OrderBase, OrderError


class DuplicateOrderError(OrderError):
    # Ayni ID ile ikinci kez kayit eklenmek istendiginde firlatilan hata.
    pass


class OrderNotFoundError(OrderError):
    # Aranan siparis bulunamadiginda firlatilan hata.
    pass


class OrderRepository:
    # Siparis nesnelerini bellekte sozluk olarak saklayan ve sorgulayan sinif.

    def __init__(self, storage=None):
        # Ic sozlugu kurar; verildiyse hazir sozlukteki siparisleri yukler.
        self._orders = {}
        if storage is not None:
            self.load_from_dict(storage)

    @property
    def orders(self):
        # Repositordaki siparislerin yalnizca okunabilir kopyasini dondurur.
        return dict(self._orders)

    @property
    def count(self):
        # Repositordaki toplam siparis sayisini dondurur.
        return len(self._orders)

    def add(self, order):
        # Yeni siparis ekler; ayni ID varsa DuplicateOrderError firlatir.
        if not isinstance(order, OrderBase):
            raise OrderError("Yalnizca OrderBase turevi bir nesne eklenebilir.")
        if order.order_id in self._orders:
            raise DuplicateOrderError(f"{order.order_id} numarali siparis zaten kayitli.")
        self._orders[order.order_id] = order
        return order

    def delete(self, order_id):
        # Verilen ID'deki siparisi siler; bulunamazsa OrderNotFoundError firlatir.
        order = self.find_by_id(order_id)
        del self._orders[order.order_id]
        return order

    def find_by_id(self, order_id):
        # Verilen ID'deki siparisi dondurur; bulunamazsa OrderNotFoundError firlatir.
        if order_id not in self._orders:
            raise OrderNotFoundError(f"{order_id} numarali siparis bulunamadi.")
        return self._orders[order_id]

    def find_by_customer(self, customer_name):
        # Musteri adina gore siparisleri buyuk/kucuk harf duyarsiz listeler.
        arama = customer_name.strip().lower()
        return [o for o in self._orders.values() if arama in o.customer_name.lower()]

    def find_by_status(self, status):
        # Duruma gore siparisleri listeler; gecersiz durumda hata firlatir.
        if not OrderBase.allowed_statuses().__contains__(status):
            raise OrderError(f"Gecersiz durum filtresi: {status}")
        return [o for o in self._orders.values() if o.status == status]

    def find_by_type(self, order_type):
        # Siparis turune (standard, express, corporate) gore liste dondurur.
        return [o for o in self._orders.values() if type(o).__name__.lower() == str(order_type).lower()]

    def all_orders(self):
        # Repositordaki tum siparisleri ID sirasina gore listeler.
        return [self._orders[key] for key in sorted(self._orders)]

    @staticmethod
    def is_empty(repository):
        # Verilen repositoda kayit olup olmadigini dondurur.
        return len(repository._orders) == 0

    @classmethod
    def from_orders(cls, order_list):
        # Siparis listesinden doldurulmus yeni bir repo ornegi uretir.
        repo = cls()
        for order in order_list:
            repo.add(order)
        return repo

    def load_from_dict(self, storage):
        # Sozluk bicimindeki hazir veriyi repositora yukler ve sayiyi dondurur.
        if not isinstance(storage, dict):
            raise OrderError("storage bir sozluk olmalidir.")
        for order in storage.values():
            self.add(order)
        return len(self._orders)

    def snapshot(self):
        # Repositorun durumunu basit bir sozluk raporu olarak dondurur.
        return {oid: {"customer": o.customer_name, "status": o.status} for oid, o in self._orders.items()}

    def find_above_amount(self, min_amount):
        # Tutari verilen esik degerin uzerindeki siparisleri listeler.
        if not isinstance(min_amount, (int, float)) or min_amount < 0:
            raise OrderError("Esik deger negatif olamaz.")
        return [o for o in self._orders.values() if o.total_amount >= min_amount]

    def find_active_orders(self):
        # Iptal edilmemis (aktif) tum siparisleri listeler.
        return [o for o in self._orders.values() if o.status != "cancelled"]