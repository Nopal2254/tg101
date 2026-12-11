from .base import OrderBase, OrderError


class DuplicateOrderError(OrderError):
    pass


class OrderNotFoundError(OrderError):
    pass


class OrderRepository:

    def __init__(self, storage=None):
        self._orders = {}
        if storage is not None:
            self.load_from_dict(storage)

    @property
    def orders(self):
        return dict(self._orders)

    @property
    def count(self):
        return len(self._orders)

    def add(self, order):
        if not isinstance(order, OrderBase):
            raise OrderError("Yalnizca OrderBase turevi bir nesne eklenebilir.")
        if order.order_id in self._orders:
            raise DuplicateOrderError(f"{order.order_id} numarali siparis zaten kayitli.")
        self._orders[order.order_id] = order
        return order

    def delete(self, order_id):
        order = self.find_by_id(order_id)
        del self._orders[order.order_id]
        return order

    def find_by_id(self, order_id):
        if order_id not in self._orders:
            raise OrderNotFoundError(f"{order_id} numarali siparis bulunamadi.")
        return self._orders[order_id]

    def find_by_customer(self, customer_name):
        arama = customer_name.strip().lower()
        return [o for o in self._orders.values() if arama in o.customer_name.lower()]

    def find_by_status(self, status):
        if not OrderBase.allowed_statuses().__contains__(status):
            raise OrderError(f"Gecersiz durum filtresi: {status}")
        return [o for o in self._orders.values() if o.status == status]

    def find_by_type(self, order_type):
        return [o for o in self._orders.values() if type(o).__name__.lower() == str(order_type).lower()]

    def all_orders(self):
        return [self._orders[key] for key in sorted(self._orders)]

    @staticmethod
    def is_empty(repository):
        return len(repository._orders) == 0

    @classmethod
    def from_orders(cls, order_list):
        repo = cls()
        for order in order_list:
            repo.add(order)
        return repo

    def load_from_dict(self, storage):
        if not isinstance(storage, dict):
            raise OrderError("storage bir sozluk olmalidir.")
        for order in storage.values():
            self.add(order)
        return len(self._orders)

    def snapshot(self):
        return {oid: {"customer": o.customer_name, "status": o.status} for oid, o in self._orders.items()}

    def find_above_amount(self, min_amount):
        if not isinstance(min_amount, (int, float)) or min_amount < 0:
            raise OrderError("Esik deger negatif olamaz.")
        return [o for o in self._orders.values() if o.total_amount >= min_amount]

    def find_active_orders(self):
        return [o for o in self._orders.values() if o.status != "cancelled"]