from .implementations import (
    StandardItem,
    FragileItem,
    ColdChainItem,
    PackagingType,
    ProtectionLevel,
    StorageLocation,
    StorageType)

#run with python -m app.modules.depo_yonetim_modulu.demo
from .repository import WarehouseRepository,WarehouseService

def section(title):
    print(f"\n{'='*50}")
    print(title)
    print(f"\n{'='*50}")


def main():
    section("1. Warehouse initialization")

    repo = WarehouseRepository()
    service = WarehouseService(repo,capacity=350.0)

    location1 = StorageLocation("A-01", 100, StorageType.STANDARD) 
    repo.add_location(location1)

    location2 = StorageLocation("C-01",150,StorageType.COLD_CHAIN,-10)
    repo.add_location(location2)

    location3 = StorageLocation("B-01",100,StorageType.FRAGILE)
    repo.add_location(location3)

    print(f"Warehouse capacity {service.capacity}")

    section("2. Create product")

    keyboard = StandardItem(
        sku = "SKU-001",
        name = "Keyboard",
        quantity = 10,
        location = "A-01",
        low_stock_threshold = 5,
        packaging_type = PackagingType.CARDBOARD,
        unit_volume = 2.0)

    bottle = FragileItem(
        sku = "SKU-002",
        name = "Glass Bottle",
        quantity = 5,
        location = "B-01",
        low_stock_threshold = 10,
        protection_level = ProtectionLevel.HIGH,
        fragility_rating = 5)

    milk = ColdChainItem(
        sku = "SKU-003",
        name = "Milk",
        quantity = 10,
        location = "C-01",
        low_stock_threshold = 3,
        min_temperature= -10,
        max_temperature = 0
    )

    mouse = StandardItem(
        sku = "SKU-004",
        name = "Mouse",
        quantity = 0,
        location = "A-01",
        low_stock_threshold = 3,
        packaging_type = PackagingType.PLASTIC,
        unit_volume = 1.0
    )

    items = [keyboard,bottle,milk,mouse]

    print(f"Created :{[i for i in items]}")

    section("2.5 StorageLocation Testing")
    
    print(service.can_store_at_location(keyboard, "A-01"))

    section("3. Register Product")

    for i in items:
        if service.can_store(i):
            service.register_item(i)
            print(f"Registered: {i.name}")
        else:
            print(f"Insufficient capacity: {i.name}")

    section("4. Current inventory")

    for i in repo.get_all_item():
        print(i.item_description())

    section("5. Storage & Handling")

    for i in repo.get_all_item():
        print(f"\n Product: {i.name}")
        print("Storage required: ",i.calculate_storage_requirements())
        print("Handling: ",i.get_handling_instructions())

    section("6. Special Product Features")

    print("Keyboard packaging: ", keyboard.get_packaging_info())
    print("Bottle protection: ",bottle.require_extra_protection())
    print("Milk safe at -5°C", milk.is_temperature_safe(-5))
    print("Milk safe at 20°C", milk.is_temperature_safe(20))

    section("7. Stock Management")

    print("Keyboard before restock", keyboard.quantity)

    if service.can_add_stock(keyboard,5):
        service.add_stock(keyboard.item_id,5)
        print("Keyboard after restock",keyboard.quantity)

    print("Bottle before removal:",bottle.quantity)

    service.remove_stock(bottle.item_id,2)

    print("Bottle after removal",bottle.quantity)
    print("Bottle status",bottle.status.value)

    section("8. Product Transfer")

    print("Old location:", keyboard.location)
    service.move_item(keyboard.item_id, "A-01")
    print("New location:",keyboard.location)

    section("9. Search by SKU")

    result = service.search_by_sku("sku-002")
    if result is not None:
        print("Found:",result.item_description())

    section("10. Stock Alerts")

    print("Low stock products:")

    for i in service.get_low_stock():
        print(f"{i.name}: {i.quantity} units")

    print("Out of stock products:")

    for i in service.get_out_of_stock():
        print(f"{i.name}")

    print("11. Warehouse Capacity")

    print("Total capacity: ", service.capacity)
    print("Used capacity: ", service.get_used_capacity())
    print("Available capacity: ", service.get_available_capacity())
    print(f"Warehouse occupancy: {service.get_warehouse_occupancy():.2f}%")

    section("12. Inventory Report")

    for i in service.generate_report():
        print(i)

    section("13. Product Serialization")

    for i in items:
        print(i.to_dict())

    section("14. Error handling")

    try:
        service.remove_stock(keyboard.item_id,1000)
    except ValueError as error:
        print("Expected stock error:",error)

    try:
        keyboard.unit_volume -= 5
    except ValueError as error:
        print("Expected volume error:", error)

    try:
        bottle.fragility_rating = 10
    except ValueError as error:
        print("Expected rating error:", error)

    section("15. Capacity limit test")

    massive_item = StandardItem(
        sku = "SKU-999",
        name = "Massive Item",
        quantity = 1000,
        location = "lidl",
        unit_volume = 5.0
    )

    try:
        service.register_item(massive_item)
    except ValueError as error:
        print("Expected capacity error:",error)

    section("16. Warehouse Visualization")

    output_path = service.generate_inventory_graph()
    print(f"Graph saved to: {output_path}")

    section("DEMO FINISHED")

if __name__ == "__main__":
    main()