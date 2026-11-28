from implementations import StandardItem,FragileItem,ColdChainItem,ProtectionLevel
from repository import WarehouseRepository,WarehouseService

repo = WarehouseRepository()
service = WarehouseService(repo)

item1 = StandardItem("SKU-001","Item 1",50,"7-Eleven",low_stack_threshold=10)
item2 = FragileItem("SKU-002","Item 2",5,"Lawson",10,ProtectionLevel.HIGH,4)
item3 = ColdChainItem("SKU-003","Item 3",0,"lidl",20,-10,0)

items = [item1,item2,item3]

for i in items:
    service.register_item(i)

"""
    Test
"""

print("--- Report ---")
report = service.generate_report()
for r in report:
    print(r)


print("\n-- Low Stock Items ---")
low_items = service.get_low_stock()
for i in low_items:
    print(f"{i.name} ({i.status.value})")

print("\n--- Add Stock to Item 1 ---")
service.add_stock(item1.item_id, 20)
print(f"New Quantity: {item1.quantity}, Status: {item1.status.value}")

print("\n--- Remove Stock from Item 1 ---")
service.remove_stock(item1.item_id, 15)
print(f"New Quantity: {item1.quantity}, Status: {item1.status.value}")

print("\n--- Move Item 2 ---")
service.move_item(item2.item_id, "BIM")
print(f"Item 2 New Location: {item2.location}")

print("\n--- Search by SKU ---")
results = service.search_by_sku("sku-002")
print(f"Result : {results}")