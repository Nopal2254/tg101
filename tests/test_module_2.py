import os
import sys
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app", "modules", "module_2"))

import pytest
from base import OrderItem, OrderBase, OrderError, InvalidStatusError
from implementations import StandardOrder, ExpressOrder, CorporateOrder
from repository import OrderRepository, DuplicateOrderError, OrderNotFoundError
from service import OrderService, InsufficientStockError, UnknownOrderTypeError, EmptyOrderError

@pytest.fixture
def tek_kalem():
    return OrderItem("SKU-TEST", 2, 100.0)

@pytest.fixture
def dolu_repo():
    repo = OrderRepository()
    repo.add(StandardOrder(101, "Ali Veli", [OrderItem("SKU-A", 1, 50.0)]))
    repo.add(StandardOrder(102, "Ayse Demir", [OrderItem("SKU-B", 3, 30.0)]))
    return repo

def kalem_yap(sku, adet, fiyat):
    return OrderItem(sku, adet, fiyat)

# ---------- 1. SIPARIS OLUSTURMA TESTLERI ----------

def test_standart_siparis_olusturma(tek_kalem):
    siparis = StandardOrder(1, "Ali", [tek_kalem])
    assert siparis.order_id == 1
    assert siparis.customer_name == "Ali"
    assert siparis.status == "created"
    assert len(siparis.items) == 1

def test_bos_musteri_adi_reddedilir():
    with pytest.raises(ValueError):
        StandardOrder(2, "   ", [])

def test_negatif_order_id_reddedilir():
    with pytest.raises(ValueError):
        StandardOrder(-5, "Ali", [])

def test_hizmet_ile_tur_secerek_olusturma():
    svc = OrderService()
    siparis = svc.create_order("express", 10, "Merve", [kalem_yap("SKU-1", 1, 200.0)])
    assert isinstance(siparis, ExpressOrder)
    assert siparis in svc.repository.all_orders()

def test_gecersiz_tur_reddedilir():
    svc = OrderService()
    with pytest.raises(UnknownOrderTypeError):
        svc.create_order("drone", 11, "Ali", [kalem_yap("SKU-1", 1, 10.0)])

def test_bos_kalemler_reddedilir():
    svc = OrderService()
    with pytest.raises(EmptyOrderError):
        svc.create_order("standard", 12, "Ali", [])

# ---------- 2. DURUM GECISI TESTLERI ----------

def test_onay_ve_paketleme_gecisi():
    svc = OrderService()
    svc.create_order("standard", 20, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.approve_order(20)
    assert svc.repository.find_by_id(20).status == "approved"
    svc.pack_order(20)
    assert svc.repository.find_by_id(20).status == "packed"

def test_onaysiz_paketleme_reddedilir():
    svc = OrderService()
    svc.create_order("standard", 21, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    with pytest.raises(InvalidStatusError):
        svc.pack_order(21)

def test_paketlenmis_iptal_edilemez():
    svc = OrderService()
    svc.create_order("standard", 22, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.approve_order(22)
    svc.pack_order(22)
    with pytest.raises(InvalidStatusError):
        svc.cancel_order(22)
    assert svc.repository.find_by_id(22).status == "packed"

def test_gecersiz_durum_adi_reddedilir():
    siparis = StandardOrder(23, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    with pytest.raises(InvalidStatusError):
        siparis.status = "gonderildi"

def test_statik_gecis_dogrulayici():
    assert OrderBase.validate_transition("created", "approved") is True
    assert OrderBase.validate_transition("packed", "cancelled") is False

def test_iptal_nedeni_kaydedilir():
    svc = OrderService()
    svc.create_order("standard", 24, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.cancel_order(24, reason="Mustteri vazgecti")
    assert svc.repository.find_by_id(24).status == "cancelled"
    assert svc.repository.find_by_id(24).cancellation_reason == "Mustteri vazgecti"

# ---------- 3. TUTAR HESAP TESTLERI ----------

def test_standart_tutar_alt_toplama_esit(tek_kalem):
    siparis = StandardOrder(30, "Ali", [tek_kalem])
    assert siparis.calculate_total() == pytest.approx(200.0)

def test_ekspres_ek_ucret_eklenir(tek_kalem):
    siparis = ExpressOrder(31, "Ali", [tek_kalem], express_fee=49.90)
    assert siparis.calculate_total() == pytest.approx(249.90)

def test_kurumsal_indirim_dusulur(tek_kalem):
    siparis = CorporateOrder(32, "Ali", [tek_kalem], discount_rate=0.10)
    assert siparis.calculate_total() == pytest.approx(180.0)

def test_cok_bicimli_tutar_karsilastirmasi(tek_kalem):
    t1 = StandardOrder(33, "A", [tek_kalem]).total_amount
    t2 = ExpressOrder(34, "B", [tek_kalem], express_fee=20.0).total_amount
    t3 = CorporateOrder(35, "C", [tek_kalem], discount_rate=0.50).total_amount
    assert t1 == pytest.approx(200.0)
    assert t2 == pytest.approx(220.0)
    assert t3 == pytest.approx(100.0)

def test_kalem_ekleme_tutari_gunceller():
    siparis = StandardOrder(36, "Ali", [kalem_yap("SKU-1", 1, 50.0)])
    siparis.add_item(kalem_yap("SKU-2", 2, 25.0))
    assert siparis.total_amount == pytest.approx(100.0)

def test_onayli_siparise_kalem_eklenemez():
    siparis = StandardOrder(37, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    siparis.status = "approved"
    with pytest.raises(InvalidStatusError):
        siparis.add_item(kalem_yap("SKU-2", 1, 10.0))

# ---------- 4. KAPSULLEME (SETTER) TESTLERI ----------

def test_negatif_adet_reddedilir():
    with pytest.raises(OrderError):
        OrderItem("SKU-1", -3, 10.0)

def test_sifir_fiyat_reddedilir():
    with pytest.raises(OrderError):
        OrderItem("SKU-1", 1, 0)

def test_ondalikli_adet_reddedilir():
    with pytest.raises(OrderError):
        OrderItem("SKU-1", 1.5, 10.0)

def test_ekspres_ucret_siniri_reddedilir():
    with pytest.raises(OrderError):
        ExpressOrder(38, "Ali", [], express_fee=600.0)

def test_indirim_orani_siniri_reddedilir():
    with pytest.raises(OrderError):
        CorporateOrder(39, "Ali", [], discount_rate=0.90)

# ---------- 5. REPOSITORY TESTLERI ----------

def test_repo_ekleme_ve_sayac(dolu_repo):
    assert dolu_repo.count == 2

def test_repo_id_ile_bulma(dolu_repo):
    assert dolu_repo.find_by_id(101).customer_name == "Ali Veli"

def test_repo_olmayan_id_hatasi(dolu_repo):
    with pytest.raises(OrderNotFoundError):
        dolu_repo.find_by_id(999)

def test_repo_mukerrer_id_hatasi(dolu_repo):
    with pytest.raises(DuplicateOrderError):
        dolu_repo.add(StandardOrder(101, "Baska", []))

def test_repo_silme(dolu_repo):
    silinen = dolu_repo.delete(101)
    assert silinen.order_id == 101
    with pytest.raises(OrderNotFoundError):
        dolu_repo.find_by_id(101)

def test_repo_musteri_filtresi(dolu_repo):
    sonuc = dolu_repo.find_by_customer("ali")
    assert len(sonuc) == 1
    assert sonuc[0].order_id == 101

def test_repo_durum_filtresi(dolu_repo):
    sonuc = dolu_repo.find_by_status("created")
    assert all(o.status == "created" for o in sonuc)
    assert len(sonuc) == 2

def test_repo_durum_filtresi_gecersiz_durum():
    with pytest.raises(OrderError):
        OrderRepository().find_by_status("ucusta")

# ---------- 6. SERVIS + STOK KOPRUSU TESTLERI ----------

def test_stok_yetersiz_onay_reddedilir():
    svc = OrderService(stock_checker=lambda sku, qty: False)
    svc.create_order("standard", 40, "Ali", [kalem_yap("SKU-1", 5, 10.0)])
    with pytest.raises(InsufficientStockError):
        svc.approve_order(40)
    assert svc.repository.find_by_id(40).status == "created"

def test_stok_varsa_onay_gecer():
    svc = OrderService(stock_checker=lambda sku, qty: True)
    svc.create_order("standard", 41, "Ali", [kalem_yap("SKU-1", 5, 10.0)])
    svc.approve_order(41)
    assert svc.repository.find_by_id(41).status == "approved"

def test_musteri_toplam_harcamasi():
    svc = OrderService()
    svc.create_order("standard", 42, "Ali", [kalem_yap("SKU-1", 2, 100.0)])
    svc.create_order("standard", 43, "Ali", [kalem_yap("SKU-2", 1, 50.0)])
    svc.cancel_order(43)
    sonuc = svc.customer_total_spending("Ali")
    assert sonuc["total_spending"] == pytest.approx(200.0)
    assert sonuc["order_count"] == 2

def test_gunluk_rapor_dogrulugu():
    svc = OrderService()
    svc.create_order("standard", 44, "Ali", [kalem_yap("SKU-1", 1, 100.0)])
    rapor = svc.daily_report()
    assert rapor["total_orders"] == 1
    assert rapor["by_status"]["created"] == 1
    assert rapor["total_revenue"] == pytest.approx(100.0)