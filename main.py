from datetime import datetime
from app.modules.depo_yonetim_modulu.implementations import (
    StandardItem,FragileItem,ColdChainItem,PackagingType,ProtectionLevel,StorageType,StorageLocation
)
from app.modules.depo_yonetim_modulu.repository import WarehouseRepository,WarehouseService

from app.modules.module_2.implementations import (
    Base2SubClass1, Base2SubClass2
)

from app.modules.module_3.implementations import (
    Base3SubClass1, Base3SubClass2
)

def initialize_system():
    warehouse_repo = WarehouseRepository()
    warehouse_service = WarehouseService(warehouse_repo,capacity=1000)

    #initial storage locations
    warehouse_repo.add_location(StorageLocation("A-01",500,StorageType.STANDARD))
    warehouse_repo.add_location(StorageLocation("B-01",300,StorageType.FRAGILE))
    warehouse_repo.add_location(StorageLocation("C-01",200,StorageType.COLD_CHAIN,temperature=-5))

    #initial items
    warehouse_service.register_item(StandardItem("SKU-A01","Keyboard",100,"A-01",low_stock_threshold=10,packaging_type=PackagingType.CARDBOARD,unit_volume=0.5))
    warehouse_service.register_item(FragileItem("SKU-B01","Glass Vase",50,"B-01",low_stock_threshold=5,protection_level=ProtectionLevel.MEDIUM,fragility_rating=3))
    warehouse_service.register_item(ColdChainItem("SKU-C01","Milk",30,"C-01",low_stock_threshold=5,min_temperature=-10,max_temperature=5))

    return warehouse_service

def display_welcome_menu():
    print("="*60)
    print("E-Ticaret Lojistik Yonetim Sistemi")
    print(f"Sistem Saati: {datetime.now():%d.%m.%Y %H:%M}")
    print("="*60)

def display_menu():
    print("\n--- ANA MENU---")     
    print("1. Depo Yonetim Modulu")
    print("2. Siparis Yonetim Modulu")
    print("3. Kargo Yonetim Module")
    print("0. Cikis")

    return input("Secmenizi yapin: ").strip()

#region Module 1 - Warehousin
"""
Module 1 - Warehouse
"""

def run_warehouse_module(warehouse_service:WarehouseService):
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
            sku = input("SKU: ".strip())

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

def item_n_stock_manager(warehouse_service:WarehouseService):
    while True:
        choice = display_item_n_stock_manager()

        try:
            if choice == "1":
                register_item(warehouse_service)

            elif choice == "2":
                item_id = int(input("Item ID: "))
                amount = int(input("Add quantity: "))

                item = warehouse_service.add_stock(item_id,amount)
                print(f"Updated: {item.item_description()}")
            elif choice == "3":
                item_id = int(input("Item ID: "))
                amount = int(input("Remove quantity: "))

                item = warehouse_service.remove_stock(item_id,amount)
                print(f"Updated: {item.item_description()}")

            elif choice == "4":
                item_id = int(input("Item ID: "))
                new_location = input("New location: ").strip()

                item = warehouse_service.move_item(item_id,new_location)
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
            
            else :
                print("Gecersiz Secim")
        except (ValueError,TypeError) as error:
            print(f"Hata: {error}")

def register_item(warehouse_service:WarehouseService):
    print("\n--- REGISTER ITEM ---")
    print("1. Standard Item")
    print("2. Fragile Item")
    print("3. Cold Chain Item")

    choice = input("Item type:".strip())

    if choice not in ("1","2","3"):
        print("Invalid item type")
        return
    
    sku = input("SKU: ").strip()
    name = input("Item name: ").strip()
    quantity = int(input("Quantity: "))
    location = input("Location ID:").strip().upper()

    threshold = input("Low stock threshold (Enter = auto):").strip()
    low_stock_threshold = int(threshold) if threshold else None

    if choice == "1":
        print("\nPackaging: cardboard / wooden /plastic")

        packaging = PackagingType(input("Packaging type: ").strip().lower())
        unit_volume = float(input("Unit volume: "))

        item = StandardItem(
            sku=sku,
            name=name,
            quantity=quantity,
            location=location,
            low_stock_threshold=low_stock_threshold,
            packaging_type=packaging,
            unit_volume=unit_volume
        )
    elif choice == "2":
        print("\n Protection: low / medium/ high")

        protection = ProtectionLevel(input("Protection Level: ").strip().lower())

        fragility = int(input("Fragility rating (1-5): "))
        item = FragileItem(
            sku=sku,
            name=name,
            quantity=quantity,
            location=location,
            low_stock_threshold=low_stock_threshold,
            protection_level=protection,
            fragility_rating=fragility
        )
    else:
        min_temp = float(input("Minimum temperature: "))
        max_temp = float(input("Maximum temperature: "))

        item = ColdChainItem(
            sku=sku,
            name=name,
            quantity=quantity,
            location=location,
            low_stock_threshold=low_stock_threshold,
            min_temperature=min_temp,
            max_temperature=max_temp
        )
    warehouse_service.register_item(item)

    print("\n Item registered successfully")
    print(item.item_description())
def storage_location_manager(warehouse_service:WarehouseService):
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
                    temperature = float(
                        input("Storage temperature (°C): ")
                    )

                location = StorageLocation(
                    location_id,
                    capacity,
                    storage_type,
                    temperature
                )

                warehouse_service.add_storage_location(location)
                print("Storage location added successfully!")

            elif choice == "2":
                location_id = input("Location ID to remove: ").strip().upper()

                warehouse_service.remove_storage_location(location_id)
                print(f"Storage location {location_id} removed successfully.")

            elif choice == "3":
                for location in warehouse_service.get_all_storage_locations():
                    used = warehouse_service.get_location_used_capacity(location.location_id)

                    print(
                        f"{location.location_id} ({location.storage_type.value})"
                        f"Capacity:{used}/{location.capacity}")

            elif choice == "0":
                return

            else:
                print("Gecersiz Secim")

        except (ValueError, TypeError) as error:
            print(f"Hata: {error}")
#endregion

"""
Module 2 - Order
"""

"""
Module 3 - Shipment
"""

"""
Main App
"""
def main():
    display_welcome_menu()

    warehouse_service = initialize_system()

    while True:
        choice = display_menu()

        try:
            if choice == "1":
                run_warehouse_module(warehouse_service)
            elif choice == "2":
                pass # Module 2
            elif choice == "3":
                pass # Module 3
            elif choice == "0":
                print("Program kapatilliyor...")
                break
            else:
                print("Gecersiz secim !")
        except Exception as error:
            print(f"Islem sirasinda hata: {error}")


if __name__ == "__main__":
    try :
        main()
    except Exception as error:
            print(f"Error {error}")