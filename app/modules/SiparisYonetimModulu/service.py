from datetime import date

from .base import OrderItem, OrderError, InvalidStatusError
from .implementations import StandardOrder, ExpressOrder, CorporateOrder
from .repository import OrderRepository, OrderNotFoundError


class InsufficientStockError(OrderError):
    pass


class EmptyOrderError(OrderError):
    pass


class UnknownOrderTypeError(OrderError):
    pass


class OrderService:

    ORDER_TYPES = {
        "standard": StandardOrder,
        "express": ExpressOrder,
        "corporate": CorporateOrder,
    }

    def __init__(self, repository=None, stock_checker=None):
        self.repository = repository if repository is not None else OrderRepository()
        self.stock_checker = stock_checker

    @property
    def repository(self):
        return self._repository

    @repository.setter
    def repository(self, value):
        if not isinstance(value, OrderRepository):
            raise OrderError("repository bir OrderRepository ornegi olmalidir.")
        self._repository = value

    @property
    def stock_checker(self):
        return self._stock_checker

    @stock_checker.setter
    def stock_checker(self, value):
        if value is not None and not callable(value):
            raise OrderError("stock_checker cagirilabilir bir fonksiyon/nesne olmalidir.")
        self._stock_checker = value

    def create_order(self, order_type, order_id, customer_name, items=None, **extra):
        if items is not None and len(items) == 0:
            raise EmptyOrderError("Siparis en az bir kalem icermelidir.")
        anahtar = str(order_type).strip().lower()
        if anahtar not in self.ORDER_TYPES:
            raise UnknownOrderTypeError(f"Desteklenmeyen siparis turu: {order_type}")
        try:
            order = self.ORDER_TYPES[anahtar](order_id, customer_name, items, **extra)
        except TypeError as hata:
            raise UnknownOrderTypeError(
                f"Siparis turune uygun olmayan parametre: {hata}"
            ) from hata
        self._repository.add(order)
        return order

    def approve_order(self, order_id, approver_name=None):
        order = self._repository.find_by_id(order_id)
        if len(order.items) == 0:
            raise EmptyOrderError("Kalemsiz siparis onaylanamaz.")
        if self._stock_checker is not None:
            eksikler = []
            for kalem in order.items:
                try:
                    yeterli = self._stock_checker(kalem.product_sku, kalem.quantity)
                except Exception as hata:
                    raise InsufficientStockError(
                        f"Stok kontrolu basarisiz: {hata}"
                    ) from hata
                if not yeterli:
                    eksikler.append((kalem.product_sku, kalem.quantity))
            if eksikler:
                detay = ", ".join(f"{sku} x {qty}" for sku, qty in eksikler)
                raise InsufficientStockError(f"Stok yetersiz: {detay}")
        order.status = "approved"
        return order

    def pack_order(self, order_id):
        order = self._repository.find_by_id(order_id)
        if order.status != "approved":
            raise InvalidStatusError(
                f"Paketleme yalnizca 'approved' durumunda yapilir, mevcut: '{order.status}'"
            )
        order.status = "packed"
        return order

    def cancel_order(self, order_id, reason=None):
        order = self._repository.find_by_id(order_id)
        if order.status == "packed":
            raise InvalidStatusError("Paketlenmis siparis iptal edilemez.")
        order.cancellation_reason = reason
        order.status = "cancelled"
        return order

    def add_item_to_order(self, order_id, product_sku, quantity, unit_price):
        order = self._repository.find_by_id(order_id)
        kalem = OrderItem(product_sku, quantity, unit_price)
        order.add_item(kalem)
        return order

    def get_packed_orders(self):
        return self._repository.find_by_status("packed")

    def list_orders_by_customer(self, customer_name):
        sonuclar = self._repository.find_by_customer(customer_name)
        if not sonuclar:
            raise OrderNotFoundError(f"'{customer_name}' adina siparis bulunamadi.")
        return sonuclar

    def customer_total_spending(self, customer_name):
        siparisler = self._repository.find_by_customer(customer_name)
        harcanan = sum(o.total_amount for o in siparisler if o.status != "cancelled")
        return {
            "customer": customer_name,
            "order_count": len(siparisler),
            "total_spending": round(harcanan, 2),
        }

    def daily_report(self, report_date=None):
        if report_date is None:
            report_date = date.today()
        gunluk = [
            o for o in self._repository.all_orders()
            if o.order_date.date() == report_date
        ]
        rapor = {
            "date": str(report_date),
            "total_orders": len(gunluk),
            "by_status": {},
            "total_revenue": 0.0,
        }
        for order in gunluk:
            rapor["by_status"][order.status] = rapor["by_status"].get(order.status, 0) + 1
            if order.status != "cancelled":
                rapor["total_revenue"] = round(rapor["total_revenue"] + order.total_amount, 2)
        return rapor

    def status_report(self):
        rapor = {}
        for order in self._repository.all_orders():
            if order.status not in rapor:
                rapor[order.status] = {"count": 0, "amount": 0.0}
            rapor[order.status]["count"] += 1
            if order.status != "cancelled":
                rapor[order.status]["amount"] = round(
                    rapor[order.status]["amount"] + order.total_amount, 2
                )
        return rapor

    def type_revenue_report(self):
        rapor = {}
        for order in self._repository.all_orders():
            tur = type(order).__name__
            if tur not in rapor:
                rapor[tur] = {"count": 0, "revenue": 0.0}
            rapor[tur]["count"] += 1
            if order.status != "cancelled":
                rapor[tur]["revenue"] = round(
                    rapor[tur]["revenue"] + order.total_amount, 2
                )
        return rapor

    def orders_in_date_range(self, start_date, end_date):
        for deger, ad in ((start_date, "baslangic"), (end_date, "bitis")):
            if not hasattr(deger, "year"):
                raise OrderError(f"{ad} tarihi bir date/datetime olmalidir.")
        if start_date > end_date:
            raise OrderError("Baslangic tarihi bitis tarihinden sonra olamaz.")
        return [
            o for o in self._repository.all_orders()
            if start_date <= o.order_date.date() <= end_date
        ]

    def average_order_value(self):
        gecerli = [
            o.total_amount for o in self._repository.all_orders()
            if o.status != "cancelled"
        ]
        if not gecerli:
            return 0.0
        return round(sum(gecerli) / len(gecerli), 2)

    def top_customers(self, limit=3):
        harcamalar = {}
        for order in self._repository.all_orders():
            if order.status == "cancelled":
                continue
            harcamalar[order.customer_name] = round(
                harcamalar.get(order.customer_name, 0.0) + order.total_amount, 2
            )
        sirali = sorted(harcamalar.items(), key=lambda ikili: ikili[1], reverse=True)
        return [
            {"customer": ad, "total_spending": tutar}
            for ad, tutar in sirali[:limit]
        ]

    def cancelled_customers(self):
        musteri_set = {
            o.customer_name for o in self._repository.all_orders()
            if o.status == "cancelled"
        }
        return sorted(musteri_set)

    def largest_active_order(self):
        aktif = [
            o for o in self._repository.all_orders()
            if o.status != "cancelled"
        ]
        if not aktif:
            return None
        return max(aktif, key=lambda o: o.total_amount)

    @staticmethod
    def summarize_all(orders):
        return [o.get_order_summary() for o in orders]

    @classmethod
    def with_default_repo(cls):
        return cls(repository=OrderRepository())
