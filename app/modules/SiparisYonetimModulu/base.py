from abc import ABC, abstractmethod
from datetime import datetime


class OrderError(Exception):
    pass


class InvalidStatusError(OrderError):
    pass


class InvalidItemError(OrderError):
    pass


class OrderItem:

    def __init__(self, product_sku, quantity, unit_price):
        self.product_sku = product_sku
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def product_sku(self):
        return self._product_sku

    @product_sku.setter
    def product_sku(self, value):
        if not isinstance(value, str) or not value.strip():
            raise InvalidItemError("SKU bos bir metin olamaz.")
        self._product_sku = value.strip()

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise InvalidItemError("Urun adedi 1 veya daha buyuk tam sayi olmalidir.")
        self._quantity = value

    @property
    def unit_price(self):
        return self._unit_price

    @unit_price.setter
    def unit_price(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            raise InvalidItemError("Birim fiyat 0'dan buyuk olmalidir.")
        self._unit_price = float(value)

    @property
    def line_total(self):
        return round(self._quantity * self._unit_price, 2)


class OrderBase(ABC):

    ALLOWED_TRANSITIONS = {
        "created": {"approved", "cancelled"},
        "approved": {"packed", "cancelled"},
        "packed": set(),
        "cancelled": set(),
    }
    VALID_STATUSES = frozenset(ALLOWED_TRANSITIONS.keys())

    def __init__(self, order_id, customer_name, items=None):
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
        return self._order_id

    @order_id.setter
    def order_id(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError("order_id pozitif bir tam sayi olmalidir.")
        self._order_id = value

    @property
    def customer_name(self):
        return self._customer_name

    @customer_name.setter
    def customer_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Musteri adi bos olamaz.")
        self._customer_name = value.strip()

    @property
    def items(self):
        return self._items

    @items.setter
    def items(self, value):
        if value is None:
            self._items = []
        elif isinstance(value, list) and all(isinstance(i, OrderItem) for i in value):
            self._items = list(value)
        else:
            raise InvalidItemError("items None veya OrderItem listesi olmalidir.")

    @property
    def total_amount(self):
        return self._total_amount

    @total_amount.setter
    def total_amount(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
            raise ValueError("Toplam tutar negatif olamaz.")
        self._total_amount = round(float(value), 2)

    @property
    def order_date(self):
        return self._order_date

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise InvalidStatusError(f"Gecersiz durum: {new_status}")
        if new_status not in self.ALLOWED_TRANSITIONS[self._status]:
            raise InvalidStatusError(
                f"'{self._status}' durumundan '{new_status}' durumuna gecis yapilamaz."
            )
        self._status = new_status

    @property
    def cancellation_reason(self):
        return self._cancellation_reason

    @cancellation_reason.setter
    def cancellation_reason(self, value):
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError("Iptal nedeni bos bir metin olamaz.")
            value = value.strip()
        self._cancellation_reason = value

    @staticmethod
    def validate_transition(current_status, new_status):
        return new_status in OrderBase.ALLOWED_TRANSITIONS.get(current_status, set())

    @classmethod
    def allowed_statuses(cls):
        return sorted(cls.VALID_STATUSES)

    def add_item(self, item):
        if not isinstance(item, OrderItem):
            raise InvalidItemError("Eklenen kalem OrderItem olmalidir.")
        if self._status != "created":
            raise InvalidStatusError("Yeni kalem yalnizca 'created' durumunda eklenebilir.")
        self._items.append(item)
        self.total_amount = self.calculate_total()

    def subtotal(self):
        return round(sum(item.line_total for item in self._items), 2)

    @abstractmethod
    def calculate_total(self):
        pass

    @abstractmethod
    def get_order_summary(self):
        pass