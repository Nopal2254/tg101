from datetime import datetime, date

from app.modules.depo_yonetim_modulu.implementations import (
    StandardItem, FragileItem, ColdChainItem, PackagingType, ProtectionLevel,
    StorageType, StorageLocation
)
from app.modules.depo_yonetim_modulu.repository import (
    WarehouseRepository, WarehouseService
)

from app.modules.SiparisYonetimModulu.base import OrderItem, OrderError
from app.modules.SiparisYonetimModulu.service import (
    OrderService, InsufficientStockError, EmptyOrderError, UnknownOrderTypeError
)
from app.modules.SiparisYonetimModulu.repository import (
    OrderRepository, DuplicateOrderError, OrderNotFoundError
)
from app.modules.SiparisYonetimModulu.json_repository import (
    JsonOrderRepository, SerializationError
)


def initialize_system():
    # --- Depo modulu ---
    warehouse_repo = WarehouseRepository()
    warehouse_service = WarehouseService(warehouse_repo, capacity=1000)

    # initial storage locations
    warehouse_repo.add_location(StorageLocation("A-01", 500, StorageType.STANDARD))
    warehouse_repo.add_location(StorageLocation("B-01", 300, StorageType.FRAGILE))
    warehouse_repo.add_location(StorageLocation("C-01", 200, StorageType.COLD_CHAIN, temperature=-5))

    # initial items
    warehouse_service.register_item(
        StandardItem("SKU-A01", "Keyboard", 100, "A-01", low_stock_threshold=10,
                    packaging_type=PackagingType.CARDBOARD, unit_volume=0.5))
    warehouse_service.register_item(
        FragileItem("SKU-B01", "Glass Vase", 50, "B-01", low_stock_threshold=5,
                    protection_level=ProtectionLevel.MEDIUM, fragility_rating=3))
    warehouse_service.register_item(
        ColdChainItem("SKU-C01", "Milk", 30, "C-01", low_stock_threshold=5,
                      min_temperature=-10, max_temperature=5))

    # --- Siparis modulu (order -> warehouse stok koprusu) ---
    def stock_checker(sku, qty):
        try:
            item = warehouse_service.search_by_sku(str(sku).strip())
        except (ValueError, AttributeError):
            return False
        return getattr(item, "quantity", 0) >= qty

    order_service = OrderService(stock_checker=stock_checker)

    # ornek siparisler (gercek depo SKU'larini kullanir)
    order_service.create_order("standard", 1001, "Can",
                              [OrderItem("SKU-A01", 2, 50.0)])
    order_service.create_order("express", 1002, "Naofal",
                              [OrderItem("SKU-B01", 1, 200.0)], express_fee=49.90)
    order_service.create_order("corporate", 1003, "Farman",
                              [OrderItem("SKU-C01", 5, 30.0)], discount_rate=0.10)

    return warehouse_service, order_service


def display_welcome_menu():
    print("=" * 60)
    print("E-Ticaret Lojistik Yonetim Sistemi")
    print(f"Sistem Saati: {datetime.now():%d.%m.%Y %H:%M}")
    print("=" * 60)


def display_menu():
    print("\n--- ANA MENU---")
    print("1. Depo Yonetim Modulu")
    print("2. Siparis Yonetim Modulu")
    print("3. Kargo Yonetim Module")
    print("0. Cikis")
    return input("Secmenizi yapin: ").strip()

#region Warehouse
# ============================================================
# Module 1 - Warehouse
# ============================================================

def run_warehouse_module(warehouse_service: WarehouseService):
    while True:
        print("\n--- DEPO YONETIMI ---")
        print("1. Item and Stock Manager")
        print("2. Storage Location Manager")
        print("3. Depo Kapasitesi")
        print("4. Stok Arama")
        print("5. Stok Raporu")
        print("0. Ana Menu")

        choice = input("Secim: ").strip()

        if choice == "1":
            item_n_stock_manager(warehouse_service)
        elif choice == "2":
            storage_location_manager(warehouse_service)
        elif choice == "3":
            print(f"Doluluk: {warehouse_service.get_warehouse_occupancy():.2f}%")
        elif choice == "4":
            sku = input("SKU: ").strip()
            try:
                item = warehouse_service.search_by_sku(sku)
                print(item.item_description())
            except ValueError as error:
                print(f"Hata: {error}")
        elif choice == "5":
            warehouse_service.generate_inventory_graph()
            for item in warehouse_service.generate_report():
                print(item)
        elif choice == "0":
            return
        else:
            print("Gecersiz Secim")


def display_item_n_stock_manager():
    print("-- Item and Stock Manager -- ")
    print("1. Register Item")
    print("2. Add Stock")
    print("3. Remove Stock")
    print("4. Move Stock")
    print("5. Remove Item")
    print("6. List All Items")
    print("0. Back to Menu")
    return input("Secmenizi yapin: ").strip()


def item_n_stock_manager(warehouse_service: WarehouseService):
    while True:
        choice = display_item_n_stock_manager()
        try:
            if choice == "1":
                register_item(warehouse_service)
            elif choice == "2":
                item_id = int(input("Item ID: "))
                amount = int(input("Add quantity: "))
                item = warehouse_service.add_stock(item_id, amount)
                print(f"Updated: {item.item_description()}")
            elif choice == "3":
                item_id = int(input("Item ID: "))
                amount = int(input("Remove quantity: "))
                item = warehouse_service.remove_stock(item_id, amount)
                print(f"Updated: {item.item_description()}")
            elif choice == "4":
                item_id = int(input("Item ID: "))
                new_location = input("New location: ").strip()
                item = warehouse_service.move_item(item_id, new_location)
                print(f"Moved: {item.item_description()}")
            elif choice == "5":
                item_id = int(input("Item ID: "))
                item = warehouse_service.remove_item(item_id)
                print(f"Deleted: {item.item_description()}")
            elif choice == "6":
                for item in warehouse_service.get_all_items():
                    print(item.item_description())
            elif choice == "0":
                return
            else:
                print("Gecersiz Secim")
        except (ValueError, TypeError) as error:
            print(f"Hata: {error}")


def register_item(warehouse_service: WarehouseService):
    print("\n--- REGISTER ITEM ---")
    print("1. Standard Item")
    print("2. Fragile Item")
    print("3. Cold Chain Item")
    choice = input("Item type: ").strip()

    if choice not in ("1", "2", "3"):
        print("Invalid item type")
        return

    sku = input("SKU: ").strip()
    name = input("Item name: ").strip()
    quantity = int(input("Quantity: "))
    location = input("Location ID: ").strip().upper()

    threshold = input("Low stock threshold (Enter = auto): ").strip()
    low_stock_threshold = int(threshold) if threshold else None

    if choice == "1":
        print("\nPackaging: cardboard / wooden / plastic")
        packaging = PackagingType(input("Packaging type: ").strip().lower())
        unit_volume = float(input("Unit volume: "))
        item = StandardItem(
            sku=sku, name=name, quantity=quantity, location=location,
            low_stock_threshold=low_stock_threshold, packaging_type=packaging,
            unit_volume=unit_volume)
    elif choice == "2":
        print("\nProtection: low / medium / high")
        protection = ProtectionLevel(input("Protection Level: ").strip().lower())
        fragility = int(input("Fragility rating (1-5): "))
        item = FragileItem(
            sku=sku, name=name, quantity=quantity, location=location,
            low_stock_threshold=low_stock_threshold, protection_level=protection,
            fragility_rating=fragility)
    else:
        min_temp = float(input("Minimum temperature: "))
        max_temp = float(input("Maximum temperature: "))
        item = ColdChainItem(
            sku=sku, name=name, quantity=quantity, location=location,
            low_stock_threshold=low_stock_threshold, min_temperature=min_temp,
            max_temperature=max_temp)

    warehouse_service.register_item(item)
    print("\nItem registered successfully")
    print(item.item_description())


def storage_location_manager(warehouse_service: WarehouseService):
    while True:
        print("\n--- STORAGE LOCATION MANAGER ---")
        print("1. Add Storage Location")
        print("2. Remove Storage Location")
        print("3. List Storage Locations")
        print("0. Back to Menu")
        choice = input("Secim: ").strip()

        try:
            if choice == "1":
                location_id = input("Location ID: ").strip().upper()
                capacity = float(input("Capacity: "))
                print("1. Standard")
                print("2. Fragile")
                print("3. Cold Chain")
                type_choice = input("Storage type: ").strip()

                storage_types = {
                    "1": StorageType.STANDARD,
                    "2": StorageType.FRAGILE,
                    "3": StorageType.COLD_CHAIN,
                }
                if type_choice not in storage_types:
                    print("Invalid storage type")
                    continue

                storage_type = storage_types[type_choice]
                temperature = None
                if storage_type == StorageType.COLD_CHAIN:
                    temperature = float(input("Storage temperature (°C): "))

                location = StorageLocation(location_id, capacity, storage_type, temperature)
                warehouse_service.add_storage_location(location)
                print("Storage location added successfully!")

            elif choice == "2":
                location_id = input("Location ID to remove: ").strip().upper()
                warehouse_service.remove_storage_location(location_id)
                print(f"Storage location {location_id} removed successfully.")

            elif choice == "3":
                for location in warehouse_service.get_all_storage_locations():
                    used = warehouse_service.get_location_used_capacity(location.location_id)
                    print(f"{location.location_id} ({location.storage_type.value})"
                          f"Capacity:{used}/{location.capacity}")

            elif choice == "0":
                return
            else:
                print("Gecersiz Secim")
        except (ValueError, TypeError) as error:
            print(f"Hata: {error}")
#endregion

#region Order
# ============================================================
# Module 2 - Order (Siparis Yonetim Modulu)
# ============================================================

def _print_orders(orders):
    if not orders:
        print("Siparis bulunamadi.")
        return
    for o in orders:
        print(o.get_order_summary())


def create_order_flow(order_service: OrderService):
    print("\n--- SIPARIS OLUSTUR ---")
    print("1. Standard  2. Express  3. Corporate")
    type_choice = input("Siparis turu: ").strip()
    type_map = {"1": "standard", "2": "express", "3": "corporate"}
    if type_choice not in type_map:
        print("Gecersiz siparis turu")
        return
    order_type = type_map[type_choice]

    try:
        order_id = int(input("Siparis ID: ").strip())
    except ValueError:
        print("Hata: Siparis ID tam sayi olmalidir.")
        return

    customer_name = input("Musteri adi: ").strip()

    items = []
    while True:
        sku = input("SKU (bos birak = bitir): ").strip()
        if not sku:
            break
        try:
            qty = int(input("Adet: ").strip())
            price = float(input("Birim fiyat: ").strip())
        except ValueError:
            print("Hata: adet/fiyat sayisal olmalidir.")
            continue
        try:
            items.append(OrderItem(sku, qty, price))
        except Exception as e:
            print(f"Hata: {e}")

    if not items:
        print("En az bir kalem gerekli.")
        return

    extra = {}
    try:
        if order_type == "standard":
            dd = input("Teslimat suresi gun (Enter=3): ").strip()
            if dd:
                extra["delivery_days"] = int(dd)
        elif order_type == "express":
            fee = input("Ekspres ucret (Enter=49.90): ").strip()
            if fee:
                extra["express_fee"] = float(fee)
        else:
            dr = input("Indirim orani 0-0.50 (Enter=0.10): ").strip()
            if dr:
                extra["discount_rate"] = float(dr)
    except ValueError as e:
        print(f"Hata: {e}")
        return

    try:
        order = order_service.create_order(order_type, order_id, customer_name, items, **extra)
        print("Siparis olusturuldu:")
        print(order.get_order_summary())
    except (OrderError, ValueError, TypeError) as e:
        print(f"Hata: {e}")


def add_item_flow(order_service: OrderService):
    try:
        order_id = int(input("Siparis ID: ").strip())
        sku = input("SKU: ").strip()
        qty = int(input("Adet: ").strip())
        price = float(input("Birim fiyat: ").strip())
        order = order_service.add_item_to_order(order_id, sku, qty, price)
        print("Kalem eklendi. Yeni toplam:", order.total_amount)
    except (OrderError, ValueError, TypeError) as e:
        print(f"Hata: {e}")


def approve_flow(order_service: OrderService):
    try:
        order_id = int(input("Siparis ID: ").strip())
        approver = input("Onaylayan (opsiyonel): ").strip() or None
        order = order_service.approve_order(order_id, approver)
        print(f"Onaylandi: {order.order_id} -> {order.status}")
    except (OrderError, ValueError, TypeError) as e:
        print(f"Hata: {e}")


def pack_flow(order_service: OrderService):
    try:
        order_id = int(input("Siparis ID: ").strip())
        order = order_service.pack_order(order_id)
        print(f"Paketlendi: {order.order_id} -> {order.status}")
    except (OrderError, ValueError, TypeError) as e:
        print(f"Hata: {e}")


def cancel_flow(order_service: OrderService):
    try:
        order_id = int(input("Siparis ID: ").strip())
        reason = input("Iptal nedeni: ").strip() or None
        order = order_service.cancel_order(order_id, reason)
        print(f"Iptal edildi: {order.order_id} -> {order.status}")
    except (OrderError, ValueError, TypeError) as e:
        print(f"Hata: {e}")


def list_orders_menu(order_service: OrderService):
    while True:
        print("\n--- SIPARIS LISTELEME ---")
        print("1. Tum siparisler")
        print("2. Musteriye gore")
        print("3. Duruma gore")
        print("4. Ture gore")
        print("5. Aktif siparisler")
        print("6. Esik tutar ustu")
        print("7. Paketlenmis (kargoya hazir)")
        print("0. Geri")
        choice = input("Secim: ").strip()
        repo = order_service.repository
        try:
            if choice == "1":
                _print_orders(repo.all_orders())
            elif choice == "2":
                name = input("Musteri adi: ").strip()
                _print_orders(repo.find_by_customer(name))
            elif choice == "3":
                st = input("Durum (created/approved/packed/cancelled): ").strip()
                _print_orders(repo.find_by_status(st))
            elif choice == "4":
                t = input("Tur (standard/express/corporate): ").strip()
                _print_orders(repo.find_by_type(t))
            elif choice == "5":
                _print_orders(repo.find_active_orders())
            elif choice == "6":
                mn = float(input("Minimum tutar: ").strip())
                _print_orders(repo.find_above_amount(mn))
            elif choice == "7":
                _print_orders(order_service.get_packed_orders())
            elif choice == "0":
                return
            else:
                print("Gecersiz Secim")
                continue
        except (OrderError, ValueError, TypeError) as e:
            print(f"Hata: {e}")


def reports_menu(order_service: OrderService):
    while True:
        print("\n--- RAPORLAR ---")
        print("1. Gunluk rapor")
        print("2. Durum raporu")
        print("3. Tur bazli ciro")
        print("4. Musteri harcamasi")
        print("5. En cok harcayan musteriler")
        print("6. Ortalama siparis tutari")
        print("7. En buyuk aktif siparis")
        print("8. Iptal eden musteriler")
        print("0. Geri")
        choice = input("Secim: ").strip()
        try:
            if choice == "1":
                d = input("Tarih YYYY-MM-DD (Enter=bugun): ").strip()
                if d:
                    rd = date.fromisoformat(d)
                    print(order_service.daily_report(rd))
                else:
                    print(order_service.daily_report())
            elif choice == "2":
                print(order_service.status_report())
            elif choice == "3":
                print(order_service.type_revenue_report())
            elif choice == "4":
                name = input("Musteri adi: ").strip()
                print(order_service.customer_total_spending(name))
            elif choice == "5":
                lim = input("Limit (Enter=3): ").strip()
                limit = int(lim) if lim else 3
                print(order_service.top_customers(limit))
            elif choice == "6":
                print("Ortalama siparis tutari:", order_service.average_order_value())
            elif choice == "7":
                o = order_service.largest_active_order()
                print(o.get_order_summary() if o else None)
            elif choice == "8":
                print(order_service.cancelled_customers())
            elif choice == "0":
                return
            else:
                print("Gecersiz Secim")
                continue
        except (OrderError, ValueError, TypeError) as e:
            print(f"Hata: {e}")


def persistence_menu(order_service: OrderService):
    while True:
        print("\n--- JSON KALICILIK ---")
        print("1. Siparisleri JSON'a kaydet")
        print("2. JSON'dan siparisleri yukle")
        print("0. Geri")
        choice = input("Secim: ").strip()
        try:
            if choice == "1":
                path = input("Dosya yolu (Enter=orders.json): ").strip() or "orders.json"
                json_repo = JsonOrderRepository(file_path=path)
                for o in order_service.repository.all_orders():
                    json_repo.add(o)
                n = json_repo.save_to_file()
                print(f"{n} siparis kaydedildi: {path}")
            elif choice == "2":
                path = input("Dosya yolu (Enter=orders.json): ").strip() or "orders.json"
                loaded = JsonOrderRepository.from_file(path)
                order_service.repository = loaded
                print(f"{loaded.count} siparis yuklendi: {path}")
            elif choice == "0":
                return
            else:
                print("Gecersiz Secim")
                continue
        except (OrderError, SerializationError, OSError, ValueError, TypeError) as e:
            print(f"Hata: {e}")


def run_order_module(order_service: OrderService):
    while True:
        print("\n--- SIPARIS YONETIMI ---")
        print("1. Siparis Olustur")
        print("2. Siparise Kalem Ekle")
        print("3. Siparis Onayla (stok kontrolu)")
        print("4. Siparis Paketle")
        print("5. Siparis Iptal Et")
        print("6. Siparis Listele")
        print("7. Raporlar")
        print("8. JSON Kalicilik")
        print("0. Ana Menu")
        choice = input("Secim: ").strip()

        if choice == "1":
            create_order_flow(order_service)
        elif choice == "2":
            add_item_flow(order_service)
        elif choice == "3":
            approve_flow(order_service)
        elif choice == "4":
            pack_flow(order_service)
        elif choice == "5":
            cancel_flow(order_service)
        elif choice == "6":
            list_orders_menu(order_service)
        elif choice == "7":
            reports_menu(order_service)
        elif choice == "8":
            persistence_menu(order_service)
        elif choice == "0":
            return
        else:
            print("Gecersiz Secim")

#endregion

#region main app
# ============================================================
# Main App
# ============================================================

def main():
    display_welcome_menu()
    warehouse_service, order_service = initialize_system()

    while True:
        choice = display_menu()
        try:
            if choice == "1":
                run_warehouse_module(warehouse_service)
            elif choice == "2":
                run_order_module(order_service)
            elif choice == "3":
                pass  # Kargo modulu
            elif choice == "0":
                print("Program kapatilliyor...")
                break
            else:
                print("Gecersiz secim !")
        except Exception as error:
            print(f"Islem sirasinda hata: {error}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Error {error}")
#endregion