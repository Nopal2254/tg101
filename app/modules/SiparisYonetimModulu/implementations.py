from datetime import timedelta
from .base import OrderBase, OrderItem, OrderError


class InvalidOrderTypeError(OrderError):
    pass


class StandardOrder(OrderBase):

    def __init__(self, order_id, customer_name, items=None, delivery_days=3):
        self.delivery_days = delivery_days
        super().__init__(order_id, customer_name, items)

    @property
    def delivery_days(self):
        return self._delivery_days

    @delivery_days.setter
    def delivery_days(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or not (1 <= value <= 30):
            raise InvalidOrderTypeError("Teslimat suresi 1-30 arasi tam sayi olmalidir.")
        self._delivery_days = value

    def expected_delivery_date(self):
        return self.order_date + timedelta(days=self._delivery_days)

    def calculate_total(self):
        return self.subtotal()

    def get_order_summary(self):
        return {
            "order_id": self.order_id,
            "type": "standard",
            "customer": self.customer_name,
            "item_count": len(self.items),
            "total_amount": self.total_amount,
            "status": self.status,
            "delivery_days": self._delivery_days,
            "expected_delivery": str(self.expected_delivery_date().date()),
        }


class ExpressOrder(OrderBase):

    EXPRESS_FEE_LIMIT = 500.0

    def __init__(self, order_id, customer_name, items=None, express_fee=49.90):
        self.express_fee = express_fee
        super().__init__(order_id, customer_name, items)

    @property
    def express_fee(self):
        return self._express_fee

    @express_fee.setter
    def express_fee(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not (0 <= value <= self.EXPRESS_FEE_LIMIT):
            raise InvalidOrderTypeError("Ekspres ucret 0-500 arasi bir deger olmalidir.")
        self._express_fee = round(float(value), 2)

    @staticmethod
    def is_big_order(order):
        return isinstance(order, OrderBase) and len(order.items) >= 10

    def calculate_total(self):
        return round(self.subtotal() + self._express_fee, 2)

    def get_order_summary(self):
        return {
            "order_id": self.order_id,
            "type": "express",
            "customer": self.customer_name,
            "item_count": len(self.items),
            "total_amount": self.total_amount,
            "status": self.status,
            "express_fee": self._express_fee,
        }


class CorporateOrder(OrderBase):

    INVOICE_PREFIX = "CORP"

    def __init__(self, order_id, customer_name, items=None, discount_rate=0.10):
        self.discount_rate = discount_rate
        super().__init__(order_id, customer_name, items)
        self.invoice_no = self.generate_invoice_no(order_id)

    @property
    def discount_rate(self):
        return self._discount_rate

    @discount_rate.setter
    def discount_rate(self, value):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not (0 <= value <= 0.50):
            raise InvalidOrderTypeError("Indirim orani 0-0.50 arasi olmalidir.")
        self._discount_rate = float(value)

    @property
    def invoice_no(self):
        return self._invoice_no

    @invoice_no.setter
    def invoice_no(self, value):
        if not isinstance(value, str) or not value.startswith(self.INVOICE_PREFIX):
            raise InvalidOrderTypeError("Fatura numarasi 'CORP' ile baslamalidir.")
        self._invoice_no = value

    @classmethod
    def generate_invoice_no(cls, order_id=None):
        number_part = order_id if isinstance(order_id, int) and not isinstance(order_id, bool) else 0
        return f"{cls.INVOICE_PREFIX}-{number_part:06d}"

    def calculate_total(self):
        discounted = self.subtotal() * (1 - self._discount_rate)
        return round(discounted, 2)

    def get_order_summary(self):
        return {
            "order_id": self.order_id,
            "type": "corporate",
            "customer": self.customer_name,
            "item_count": len(self.items),
            "total_amount": self.total_amount,
            "status": self.status,
            "discount_rate": self._discount_rate,
            "invoice_no": self._invoice_no,
        }