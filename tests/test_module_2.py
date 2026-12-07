# Siparis Yonetim Modulu'nun birim testleri (olusturma, gecis, tutar, repo, servis).
from datetime import date

import pytest

from app.modules.module_2.base import (
    OrderItem, OrderBase, OrderError, InvalidStatusError
)
from app.modules.module_2.implementations import (
    StandardOrder, ExpressOrder, CorporateOrder
)
from app.modules.module_2.repository import (
    OrderRepository, DuplicateOrderError, OrderNotFoundError
)
from app.modules.module_2.service import (
    OrderService, InsufficientStockError, UnknownOrderTypeError, EmptyOrderError
)


@pytest.fixture
def tek_kalem():
    # Testlerde tekrar tekrar kullanilan ornek siparis kalemi uretir.
    return OrderItem("SKU-TEST", 2, 100.0)


@pytest.fixture
def dolu_repo():
    # Iki kayitli siparise sahip hazir repository ornegini dondurur.
    repo = OrderRepository()
    repo.add(StandardOrder(101, "Ali Veli", [OrderItem("SKU-A", 1, 50.0)]))
    repo.add(StandardOrder(102, "Ayse Demir", [OrderItem("SKU-B", 3, 30.0)]))
    return repo


def kalem_yap(sku, adet, fiyat):
    # Testleri kisaltmak icin tek satirda kalem uretir.
    return OrderItem(sku, adet, fiyat)


# ---------- 1. SIPARIS OLUSTURMA TESTLERI ----------

def test_standart_siparis_olusturma(tek_kalem):
    # Standart siparis dogru kimlik, musteri, durum ve kalem sayisiyla kurulur.
    siparis = StandardOrder(1, "Ali", [tek_kalem])
    assert siparis.order_id == 1
    assert siparis.customer_name == "Ali"
    assert siparis.status == "created"
    assert len(siparis.items) == 1

def test_bos_musteri_adi_reddedilir():
    # Bos musteri adiyla siparis olusturulamaz.
    with pytest.raises(ValueError):
        StandardOrder(2, "   ", [])

def test_negatif_order_id_reddedilir():
    # Negatif kimlik numarasiyla siparis olusturulamaz.
    with pytest.raises(ValueError):
        StandardOrder(-5, "Ali", [])

def test_hizmet_ile_tur_secerek_olusturma():
    # Servis, tur adina gore dogru alt sinif ornegi uretir ve repoya kaydeder.
    svc = OrderService()
    siparis = svc.create_order("express", 10, "Merve", [kalem_yap("SKU-1", 1, 200.0)])
    assert isinstance(siparis, ExpressOrder)
    assert siparis in svc.repository.all_orders()

def test_gecersiz_tur_reddedilir():
    # Desteklenmeyen siparis turu UnknownOrderTypeError firlatir.
    svc = OrderService()
    with pytest.raises(UnknownOrderTypeError):
        svc.create_order("drone", 11, "Ali", [kalem_yap("SKU-1", 1, 10.0)])

def test_bos_kalemler_reddedilir():
    # Kalemsiz siparis olusturma istegi EmptyOrderError firlatir.
    svc = OrderService()
    with pytest.raises(EmptyOrderError):
        svc.create_order("standard", 12, "Ali", [])

# ---------- 2. DURUM GECISI TESTLERI ----------

def test_onay_ve_paketleme_gecisi():
    # Siparis sirasiyla onaylanir ve paketlenir.
    svc = OrderService()
    svc.create_order("standard", 20, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.approve_order(20)
    assert svc.repository.find_by_id(20).status == "approved"
    svc.pack_order(20)
    assert svc.repository.find_by_id(20).status == "packed"

def test_onaysiz_paketleme_reddedilir():
    # Onaylanmamis siparisi paketleme denemesi InvalidStatusError firlatir.
    svc = OrderService()
    svc.create_order("standard", 21, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    with pytest.raises(InvalidStatusError):
        svc.pack_order(21)

def test_paketlenmis_iptal_edilemez():
    # Paketlenmis siparisi iptal denemesi hata verir ve durum degismez.
    svc = OrderService()
    svc.create_order("standard", 22, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.approve_order(22)
    svc.pack_order(22)
    with pytest.raises(InvalidStatusError):
        svc.cancel_order(22)
    assert svc.repository.find_by_id(22).status == "packed"

def test_gecersiz_durum_adi_reddedilir():
    # Harita disinda bir durum adi atanmak istendiginde hata firlatir.
    siparis = StandardOrder(23, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    with pytest.raises(InvalidStatusError):
        siparis.status = "gonderildi"

def test_statik_gecis_dogrulayici():
    # Statik dogrulayici izinli/bloklu gecisleri dogru raporlar.
    assert OrderBase.validate_transition("created", "approved") is True
    assert OrderBase.validate_transition("packed", "cancelled") is False

def test_iptal_nedeni_kaydedilir():
    # Iptal edilen sipariste iptal nedeni saklanir.
    svc = OrderService()
    svc.create_order("standard", 24, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    svc.cancel_order(24, reason="Mustteri vazgecti")
    assert svc.repository.find_by_id(24).status == "cancelled"
    assert svc.repository.find_by_id(24).cancellation_reason == "Mustteri vazgecti"

# ---------- 3. TUTAR HESAP TESTLERI ----------

def test_standart_tutar_alt_toplama_esit(tek_kalem):
    # Standart siparisin tutari kalemlerin ara toplamina esittir.
    siparis = StandardOrder(30, "Ali", [tek_kalem])
    assert siparis.calculate_total() == pytest.approx(200.0)

def test_ekspres_ek_ucret_eklenir(tek_kalem):
    # Ekspres sipariste ara toplama ek ucret eklenir.
    siparis = ExpressOrder(31, "Ali", [tek_kalem], express_fee=49.90)
    assert siparis.calculate_total() == pytest.approx(249.90)

def test_kurumsal_indirim_dusulur(tek_kalem):
    # Kurumsal sipariste ara toplamdan indirim orani kadar dusulur.
    siparis = CorporateOrder(32, "Ali", [tek_kalem], discount_rate=0.10)
    assert siparis.calculate_total() == pytest.approx(180.0)

def test_cok_bicimli_tutar_karsilastirmasi(tek_kalem):
    # Ayni kalemlerle uc tur ayni metotla farkli tutarlar uretir (cok bicimlilik).
    t1 = StandardOrder(33, "A", [tek_kalem]).total_amount
    t2 = ExpressOrder(34, "B", [tek_kalem], express_fee=20.0).total_amount
    t3 = CorporateOrder(35, "C", [tek_kalem], discount_rate=0.50).total_amount
    assert t1 == pytest.approx(200.0)
    assert t2 == pytest.approx(220.0)
    assert t3 == pytest.approx(100.0)

def test_kalem_ekleme_tutari_gunceller():
    # Yeni kalem eklendiginde toplam tutar otomatik yeniden hesaplanir.
    siparis = StandardOrder(36, "Ali", [kalem_yap("SKU-1", 1, 50.0)])
    siparis.add_item(kalem_yap("SKU-2", 2, 25.0))
    assert siparis.total_amount == pytest.approx(100.0)

def test_onayli_siparise_kalem_eklenemez():
    # Onaylanmis siparise yeni kalem eklenemez.
    siparis = StandardOrder(37, "Ali", [kalem_yap("SKU-1", 1, 10.0)])
    siparis.status = "approved"
    with pytest.raises(InvalidStatusError):
        siparis.add_item(kalem_yap("SKU-2", 1, 10.0))

# ---------- 4. KAPSULLEME (SETTER) TESTLERI ----------

def test_negatif_adet_reddedilir():
    # Negatif kalem adedi setter tarafindan reddedilir.
    with pytest.raises(OrderError):
        OrderItem("SKU-1", -3, 10.0)

def test_sifir_fiyat_reddedilir():
    # Sifir birim fiyati setter tarafindan reddedilir.
    with pytest.raises(OrderError):
        OrderItem("SKU-1", 1, 0)

def test_ondalikli_adet_reddedilir():
    # Ondalikli urun adedi kabul edilmez.
    with pytest.raises(OrderError):
        OrderItem("SKU-1", 1.5, 10.0)

def test_ekspres_ucret_siniri_reddedilir():
    # Ust siniri asan ekspres ucret reddedilir.
    with pytest.raises(OrderError):
        ExpressOrder(38, "Ali", [], express_fee=600.0)

def test_indirim_orani_siniri_reddedilir():
    # Ust siniri asan kurumsal indirim orani reddedilir.
    with pytest.raises(OrderError):
        CorporateOrder(39, "Ali", [], discount_rate=0.90)

# ---------- 5. REPOSITORY TESTLERI ----------

def test_repo_ekleme_ve_sayac(dolu_repo):
    # Ekleme sonrasi sayacli ozellik dogru degeri verir.
    assert dolu_repo.count == 2

def test_repo_id_ile_bulma(dolu_repo):
    # ID ile arama dogru siparisi dondurur.
    assert dolu_repo.find_by_id(101).customer_name == "Ali Veli"

def test_repo_olmayan_id_hatasi(dolu_repo):
    # Var olmayan ID aramasi OrderNotFoundError firlatir.
    with pytest.raises(OrderNotFoundError):
        dolu_repo.find_by_id(999)

def test_repo_mukerrer_id_hatasi(dolu_repo):
    # Ayni ID ile ikinci kayit DuplicateOrderError firlatir.
    with pytest.raises(DuplicateOrderError):
        dolu_repo.add(StandardOrder(101, "Baska", []))

def test_repo_silme(dolu_repo):
    # Silinen siparis bir daha bulunamaz.
    silinen = dolu_repo.delete(101)
    assert silinen.order_id == 101
    with pytest.raises(OrderNotFoundError):
        dolu_repo.find_by_id(101)

def test_repo_musteri_filtresi(dolu_repo):
    # Musteri filtresi buyuk/kucuk harf duyarsiz calisir.
    sonuc = dolu_repo.find_by_customer("ali")
    assert len(sonuc) == 1
    assert sonuc[0].order_id == 101

def test_repo_durum_filtresi(dolu_repo):
    # Durum filtresi yalnizca istenen durumda siparisleri dondurur.
    sonuc = dolu_repo.find_by_status("created")
    assert all(o.status == "created" for o in sonuc)
    assert len(sonuc) == 2

def test_repo_durum_filtresi_gecersiz_durum():
    # Gecersiz durum filtresi hata firlatir.
    with pytest.raises(OrderError):
        OrderRepository().find_by_status("ucusta")

# ---------- 6. SERVIS + STOK KOPRUSU TESTLERI ----------

def test_stok_yetersiz_onay_reddedilir():
    # Stok yetersizse onay reddedilir ve siparis 'created' durumunda kalir.
    svc = OrderService(stock_checker=lambda sku, qty: False)
    svc.create_order("standard", 40, "Ali", [kalem_yap("SKU-1", 5, 10.0)])
    with pytest.raises(InsufficientStockError):
        svc.approve_order(40)
    assert svc.repository.find_by_id(40).status == "created"

def test_stok_varsa_onay_gecer():
    # Stok yeterliyse onay sorunsuz gecer.
    svc = OrderService(stock_checker=lambda sku, qty: True)
    svc.create_order("standard", 41, "Ali", [kalem_yap("SKU-1", 5, 10.0)])
    svc.approve_order(41)
    assert svc.repository.find_by_id(41).status == "approved"

def test_musteri_toplam_harcamasi():
    # Musteri harcamasinda iptal edilen siparisler tutara dahil olmaz.
    svc = OrderService()
    svc.create_order("standard", 42, "Ali", [kalem_yap("SKU-1", 2, 100.0)])
    svc.create_order("standard", 43, "Ali", [kalem_yap("SKU-2", 1, 50.0)])
    svc.cancel_order(43)
    sonuc = svc.customer_total_spending("Ali")
    assert sonuc["total_spending"] == pytest.approx(200.0)
    assert sonuc["order_count"] == 2

def test_gunluk_rapor_dogrulugu():
    # Gunluk rapor sayi, durum dagilimi ve ciro degerlerini dogru verir.
    svc = OrderService()
    svc.create_order("standard", 44, "Ali", [kalem_yap("SKU-1", 1, 100.0)])
    rapor = svc.daily_report()
    assert rapor["total_orders"] == 1
    assert rapor["by_status"]["created"] == 1
    assert rapor["total_revenue"] == pytest.approx(100.0)
