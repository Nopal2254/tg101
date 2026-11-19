
from abc import ABC, abstractmethod
from datetime import datetime
class OrderError(Exception):

class InvalidStatusError(OrderError):

class InvalidItemError(OrderError):


class OrderBase(ABC):

    ALLOWED_TRANSITIONS = {
        "created": {"approved", "cancelled"},
        "approved": {"packed", "cancelled"},

        "packed": set(),
        "cancelled": set(),
    }

    VALID_STATUSES = frozenset(ALLOWED_TRANSITIONS.keys())

    def __init__(self, order_id, customer_name, items=None, order_date=None, status="created"):
        self._order_id = order_id
        self.customer_name = customer_name
        self._items = []
        self._status = None  # setter çalışsın diye önce None
        for item in (items or []):
            self.add_item(item)
        self.order_date = order_date if order_date is not None else datetime.now()
        self.status = status
        self._total_amount = 0.0



    @property
    def order_id(self):
        return self._order_id

    @property
    def customer_name(self):
        return self._customer_name

    @customer_name.setter
    def customer_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Müşteri adı boş olamaz.")
        self._customer_name = value.strip()

    @property
    def items(self):
        return list(self._items)

    @property
    def order_date(self):
        return self._order_date

    @order_date.setter
    def order_date(self, value):
        if not isinstance(value, datetime):
            raise TypeError("order_date bir datetime örneği olmalıdır.")
        self._order_date = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise InvalidStatusError(f"Bilinmeyen durum: {new_status!r}")
        if self._status is not None and new_status not in self.ALLOWED_TRANSITIONS[self._status]:
            raise InvalidStatusError(
                f"{self._status!r} durumundaki sipariş {new_status!r} durumuna geçemez."
            )
        self._status = new_status

    @property
    def total_amount(self):
        return round(self._total_amount, 2)

    @abstractmethod
    def calculate_total(self):

    @abstractmethod
    def describe(self):


    def add_item(self, item):
        self._validate_item(item)
        self._items.append(dict(item))

    def remove_item(self, sku):
        for index, item in enumerate(self._items):
            if item["sku"] == sku:
                del self._items[index]
                return
        raise InvalidItemError(f"Silinecek kalem bulunamadı: sku={sku}")

    def refresh_total(self):
        self._total_amount = float(self.calculate_total())
        return self.total_amount



    @classmethod
    def create_empty(cls, order_id, customer_name):
        return cls(order_id, customer_name)

    @classmethod
    def can_transition(cls, current, target):
        return target in cls.ALLOWED_TRANSITIONS.get(current, set())

    @staticmethod
    def _validate_item(item):
        if not isinstance(item, dict):
            raise InvalidItemError("Kalem bir sözlük olmalıdır.")
        for field in ("sku", "unit_price", "quantity"):
            if field not in item:
                raise InvalidItemError(f"Kalemde zorunlu alan eksik: {field}")
        if item["quantity"] <= 0:
            raise InvalidItemError("Kalem miktarı pozitif olmalıdır.")
        if item["unit_price"] < 0:
            raise InvalidItemError("Birim fiyat negatif olamaz.")

    @staticmethod
    def format_amount(amount):
        return f"{amount:,.2f} TL"

    def __str__(self):
        return (
            f"[{self._status.upper()}] {self._order_id} — {self._customer_name}: "
            f"{len(self._items)} kalem, {self.format_amount(self.total_amount)}"
        )
