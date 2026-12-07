from app.modules.depo_yonetim_modulu.base import StockItemBase,ItemStatus
from app.modules.depo_yonetim_modulu.repository import WarehouseService,WarehouseRepository,StorageLocation
from app.modules.depo_yonetim_modulu.implementations import StandardItem,StorageType


# test with python -m pytest tests/test_module_1.py -v
import pytest

def test_create_item():
    item = StandardItem("SKU-001","Keyboard",10,"A-01")

    assert item.sku == "SKU-001"
    assert item.name == "Keyboard"
    assert item.quantity == 10
    assert item.location == "A-01"
    assert item.status == ItemStatus.IN_STOCK

def test_negative_quantity():
    with pytest.raises(ValueError):
        StandardItem("SKU-002","Mouse",-5,"A-01")

def test_status_change():
    item = StandardItem("SKU-003","Monitor",20,"B-01",low_stock_threshold=5)

    assert item.status == ItemStatus.IN_STOCK

    item.decrease_quantity(16)
    assert item.status == ItemStatus.LOW_STOCK

    item.decrease_quantity(4)
    assert item.status == ItemStatus.OUT_OF_STOCK

    item.increase_quantity(10)
    assert item.status == ItemStatus.IN_STOCK

def test_repository_add_find():
    repo = WarehouseRepository()
    item = StandardItem("SKU-004","Laptop",5,"A-01")

    repo.add_item(item)

    assert repo.find_by_id(item.item_id) is item

def test_repository_remove():
    repo = WarehouseRepository()
    item = StandardItem("SKU-005","Phone",8,"A-01")

    repo.add_item(item)
    repo.remove_item(item)

    assert repo.find_by_id(item.item_id) is None

def test_repository_filter():
    repo = WarehouseRepository()

    item1 = StandardItem("SKU-006","Book",10,"A-01")

    item2 = StandardItem("SKU-007","Pen",2,"B-01",low_stock_threshold=5)

    repo.add_item(item1)
    repo.add_item(item2)

    assert item1 in repo.filter_by_location("A-01")
    assert item2 in repo.filter_by_status(ItemStatus.LOW_STOCK)

def test_add_location():
    repo = WarehouseRepository()
    loc = StorageLocation("C-01",1000,StorageType.STANDARD)

    repo.add_location(loc)

    assert loc in repo.get_all_locations()