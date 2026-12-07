# Sadece Siparis Yonetim Modulu'nun servislerini kullanilan calisir senaryo demo'su.
from .base import OrderItem
from .implementations import StandardOrder, ExpressOrder, CorporateOrder
from .repository import OrderRepository
from .service import OrderService


def kalem(sku, adet, fiyat):
    # Demo icinde hizli siparis kalemi ureten yardimci fonksiyon.
    return OrderItem(sku, adet, fiyat)


def hata_denemesi(baslik, fonksiyon):
    # Calistirilan islemin beklenen hatasini yakalayip mesajini yazdirir.
    try:
        fonksiyon()
        print(f"{baslik}: hata bekleniyordu ama olusmadi!")
    except Exception as h:
        print(f"{baslik} -> {type(h).__name__}: {h}")


def run_demo():
    # Modulun tum servislerini adim adim sergileyen ana senaryo.
    svc = OrderService()

    print("=== 1. Siparis Olusturma (3 tur - cok bicimlilik) ===")
    s1 = svc.create_order("standard", 1, "Ali", [kalem("STD-1", 2, 50.0)])
    s2 = svc.create_order("express", 2, "Ayse", [kalem("EXP-1", 1, 200.0)], express_fee=49.90)
    s3 = svc.create_order("corporate", 3, "ACME Ltd", [kalem("C-1", 10, 30.0)], discount_rate=0.15)
    for s in (s1, s2, s3):
        print(s.get_order_summary())

    print("=== 2. Kalemler ve hesap ===")
    print("ACME Ltd siparisine kalem eklemeden once:", s3.total_amount)
    svc.add_item_to_order(3, "C-2", 5, 20.0)
    print("Eklendikten sonra:", svc.repository.find_by_id(3).total_amount)

    print("=== 3. Onay, Paketleme, Iptal ===")
    svc.approve_order(1)
    svc.pack_order(1)
    print("1 numarali siparis durumu:", svc.repository.find_by_id(1).status)
    svc.cancel_order(2, reason="Musteri vazgecti")
    print("2 numarali siparis durumu:", svc.repository.find_by_id(2).status)

    # Paketlenmis siparisi iptal etme denemesi: kural disi, hata yakalanir.
    hata_denemesi("Paketlenmis iptal denemesi", lambda: svc.cancel_order(1))

    print("=== 4. Gecersiz girisler ===")
    hata_denemesi("Desteklenmeyen tur", lambda: svc.create_order("drone", 4, "Ali", [kalem("X", 1, 5)]))
    hata_denemesi("Negatif adet", lambda: kalem("X", -2, 5))
    hata_denemesi("Bos musteri", lambda: svc.create_order("standard", 5, "  ", [kalem("X", 1, 5)]))

    print("=== 5. Stok koprusu (order -> warehouse) ===")
    stoklu_svc = OrderService(stock_checker=lambda sku, qty: sku.endswith("-1"))
    stoklu_svc.create_order("standard", 60, "Veli", [kalem("STD-1", 1, 10.0)])
    stoklu_svc.create_order("standard", 61, "Veli", [kalem("STOK-YOK", 1, 10.0)])
    hata_denemesi("Stok yetersiz onay", lambda: stoklu_svc.approve_order(61))
    stoklu_svc.approve_order(60)
    print("60 numarali siparis stok kontrolunden gecti:",
          stoklu_svc.repository.find_by_id(60).status)

    print("=== 6. Listeleme ve raporlar ===")
    ali_siparisleri = svc.list_orders_by_customer("Ali")
    print("Ali'nin siparisleri:", [o.order_id for o in ali_siparisleri])
    print("Paketlenmis (kargoya hazır):",
          [o.order_id for o in svc.get_packed_orders()])
    print("Musteri harcamasi:", svc.customer_total_spending("Ali"))
    print("Gunluk rapor:", svc.daily_report())

    print("=== 7. Ozet uretme (statik metot) ===")
    for ozet in OrderService.summarize_all(svc.repository.all_orders()):
        print(ozet)


if __name__ == "__main__":
    run_demo()
