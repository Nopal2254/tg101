from implementations import StandardOrder, ExpressOrder, CorporateOrder
from service import OrderService
from repository import OrderRepository
from base import OrderItem

def kalem(sku, adet, fiyat):
    return OrderItem(sku, adet, fiyat)

def run_demo():
    svc = OrderService()

    print("=== 1. Siparis Olusturma ===")
    s1 = svc.create_order("standard", 1, "Ali", [kalem("STD-1", 2, 50.0)])
    s2 = svc.create_order("express", 2, "Ayse", [kalem("EXP-1", 1, 200.0)], express_fee=49.90)
    s3 = svc.create_order("corporate", 3, "ACME Ltd", [kalem("C-1", 10, 30.0)], discount_rate=0.15)
    for s in (s1, s2, s3):
        print(s.get_order_summary())

    print("=== 2. Onay, Paketleme, Iptal ===")
    svc.approve_order(1)
    svc.pack_order(1)
    svc.cancel_order(2, reason="Musteri vazgecti")

    try:
        svc.cancel_order(1)  # packed -> hata vermeli
    except Exception as h:
        print("Beklenen hata:", h)

    print("=== 3. Gecersiz girisler ===")
    try:
        svc.create_order("drone", 4, "Ali", [kalem("X", 1, 5)])
    except Exception as h:
        print("Beklenen hata:", h)

    print("=== 4. Raporlar ===")
    print(svc.customer_total_spending("Ali"))
    print(svc.daily_report())

if __name__ == "__main__":
    run_demo()