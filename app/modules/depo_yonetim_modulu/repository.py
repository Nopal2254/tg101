from .base import StockItemBase, ItemStatus
from .implementations import StorageLocation,StorageType,ColdChainItem,StandardItem,FragileItem
from graphviz import Digraph
import math

class WarehouseRepository:
    def __init__(self):
        self.__items:dict[int, StockItemBase] = {}
        self.__locations: dict[str, StorageLocation] = {}

    def add_item(self,item: StockItemBase):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item must be StockItemBase")
        
        if item.item_id in self.__items:
            raise ValueError("Item ID already exist")
        
        self.__items[item.item_id] = item
        
    def remove_item(self,item):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item must be StockItemBase")
        
        if item.item_id not in self.__items:
            raise ValueError("Item ID doesnt exist")
        
        self.__items.pop(item.item_id)

    def find_by_id(self,item_id):
        item = self.__items.get(item_id)
        return item

    def find_by_sku(self, sku):
        sku = StockItemBase.normalize_sku(sku)

        for item in self.__items.values():
            if item.sku == sku:
                return item

        return None

    def filter_by_status(self, status:ItemStatus):
        filtered = []
        for i in self.__items.values():
            if i.status == status:
                filtered.append(i)

        return filtered

    def filter_by_location(self,location) -> StockItemBase:
        filtered = []
        for i in self.__items.values():
            if i.location == location:
                filtered.append(i)
        return filtered

    def get_all_item(self):
        return self.__items.values()

    def add_location(self,location:StorageLocation):
        if not isinstance(location,StorageLocation):
            raise TypeError("Location must be StorageLocation")

        if location.location_id in self.__locations:
            raise ValueError("Location already exist")

        self.__locations[location.location_id] = location

    def remove_location(self,location_id:str):
        location_id = location_id.strip().upper()

        if location_id not in self.__locations:
            raise ValueError("Location not found")

        return self.__locations.pop(location_id)

    def find_location(self,location_id:str):
        return self.__locations.get(location_id.strip().upper())

    def get_all_locations(self):
        return list(self.__locations.values())

class WarehouseService:
    def __init__(self,repository: WarehouseRepository,capacity:float=1000.0):
        self.__repository = repository
        self.capacity = capacity

    @property
    def capacity(self):
        return self.__capacity

    @capacity.setter
    def capacity(self,value):
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError("Capacity must be a positive, finite number")

        self.__capacity = value 

    #region Item System
    def register_item(self,item:StockItemBase):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item must be a StockItemBase")
        if self.__repository.find_by_sku(item.sku) is not None:
            raise ValueError("SKU already exists")
        if not self.can_store(item):
            raise ValueError("Not enough warehouse capacity")
        if not self.can_store_at_location(item,item.location):
            raise ValueError("Invalid location or insufficient shelf capacity")
        
        self.__repository.add_item(item)

    def remove_item(self,item_id:int):
        item = self.__repository.find_by_id(item_id)
        if item is None:
            raise ValueError("Item not found")
        self.__repository.remove_item(item)
        return item

    def add_stock(self,item_id,amount):
        item = self.__repository.find_by_id(item_id)
        
        if item is None:
            raise ValueError(f"Item with {item_id} not found")
        
        if not self.can_add_stock(item,amount):
            raise ValueError("Not enough warehouse capacity")
        
        item.increase_quantity(amount)
        return item
        

    def remove_stock(self,item_id,amount):
        item = self.__repository.find_by_id(item_id)
        
        if item:
            item.decrease_quantity(amount)
            return item
        
        raise ValueError(f"Item with {item_id} not found")

    def can_add_stock(self, item: StockItemBase, amount: int):
        if not isinstance(item, StockItemBase):
            raise TypeError("Item must be a StockItemBase")

        if type(amount) is not int:
            raise TypeError("Amount must be an integer")

        if amount < 0:
            raise ValueError("Amount must be non-negative")

        extra_space = item.calculate_storage_for_quantity(amount)

        return (
            extra_space <= self.get_available_capacity()
            and extra_space <= self.get_location_available_capacity(
                item.location
            )
        )

    def move_item(self,item_id,new_location):
        new_location = new_location.strip().upper()

        item = self.__repository.find_by_id(item_id)

        if item is None:
            raise ValueError(f"Item with {item_id} not found")

        if item.location == new_location:
            return item

        if not self.can_store_at_location(item,new_location):
            raise ValueError(f"Cant move {item.name} to {new_location}:"
                             "insufficient capatity or incompatible location"
            )
        item.location = new_location
        return item
        
    def get_low_stock(self) -> list[StockItemBase]:
        return self.__repository.filter_by_status(ItemStatus.LOW_STOCK)

    def get_out_of_stock(self) -> list[StockItemBase]:
        return self.__repository.filter_by_status(ItemStatus.OUT_OF_STOCK)

    def search_by_sku(self,sku):
        search_sku = sku.upper()
        items = self.__repository.get_all_item()

        for item in items:
            if item.sku == search_sku:
                return item
        
        raise ValueError("SKU not found")
    def get_all_items(self):
        return list(self.__repository.get_all_item())
    #endregion

    #region Capacity
    def get_used_capacity(self):
        used = 0.0
        for i in self.__repository.get_all_item():
            used += i.calculate_storage_requirements()

        return used

    def get_available_capacity(self):
        used = self.get_used_capacity()
        return self.__capacity - used

    def get_warehouse_occupancy(self):
        used = self.get_used_capacity()
        return (used / self.__capacity) * 100

    def can_store(self,item:StockItemBase):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item should be a StockItemBase")

        required_space = item.calculate_storage_requirements()
        available_space = self.get_available_capacity()

        return available_space >= required_space

    #endregion

    #region Storage Location
    def add_storage_location(self,location:StorageLocation):
        self.__repository.add_location(location)

    def remove_storage_location(self,location_id:str):
        location_id = location_id.strip().upper()

        if self.__repository.filter_by_location(location_id):
            raise ValueError("Cannot remove location with items stored")
        
        if self.__repository.find_location(location_id) is None:
            raise ValueError("Location not found")
        
        return self.__repository.remove_location(location_id)
    def get_location_used_capacity(self,location_id:str)->float:
        used = 0.0

        for i in self.__repository.filter_by_location(location_id):
            used += i.calculate_storage_requirements()

        return used

    def get_location_available_capacity(self,location_id:str):
        location = self.__repository.find_location(location_id)

        if location == None:
            raise ValueError("Location not found")

        used = self.get_location_used_capacity(location.location_id)
        return location.capacity - used

    def can_store_at_location(
            self,
            item:StockItemBase,
            location_id:str
    )-> bool:
        location = self.__repository.find_location(location_id)

        if location is None:
            return False

        if isinstance(item, StandardItem):
            if location.storage_type != StorageType.STANDARD:
                return False

        elif isinstance(item, FragileItem):
            if location.storage_type != StorageType.FRAGILE:
                return False

        elif isinstance(item, ColdChainItem):
            if location.storage_type != StorageType.COLD_CHAIN:
                return False

            if location.temperature is None:
                return False

            if not item.is_temperature_safe(location.temperature):
                return False

        required = item.calculate_storage_requirements()
        available = self.get_location_available_capacity(location_id)

        return required <= available
    def get_all_storage_locations(self):
        return self.__repository.get_all_locations()
    #endregion

    #region Report & Visualization
    def generate_inventory_graph(self,filename="warehouse_graph"):
        dot = Digraph("Warehouse", format="png")

        dot.attr(rankdir="LR")
        dot.attr("node",shape="box",style="rounded,filled")

        dot.node(
            "warehouse",
            "Warehouse Inventory\n"
            f"Occupancy: {self.get_warehouse_occupancy():.1f}%\n"
            f"{self.get_used_capacity():.1f} / {self.capacity:.1f}",
            fillcolor="lightblue"
        )

        colors = { 
            ItemStatus.IN_STOCK: "lightgreen",
            ItemStatus.LOW_STOCK: "khaki",
            ItemStatus.OUT_OF_STOCK: "red" 
        }

        #storage nnode
        for loc in self.__repository.get_all_locations():
            loc_node = f"loc_{loc.location_id}"
            used = self.get_location_used_capacity(loc.location_id)

            dot.node(
                loc_node,
                f"{loc.location_id} ({loc.storage_type.value})\n"
                f"Capacity: {used:.1f}/ {loc.capacity:.1f}\n",
                fillcolor="lightgray"
            )

            dot.edge("warehouse",loc_node)

        #item node
        for item in self.__repository.get_all_item():
            loc_node = f"loc_{item.location}"
            item_node = f"item_{item.item_id}"
            volume_per_unit = item.calculate_storage_for_quantity(1)

            dot.node(
                item_node,
                f"{item.item_id}"
                f"{item.name}\n"
                f"SKU: {item.sku}\n"
                f"Quantity: {item.quantity}\n"
                f"{volume_per_unit:.2f} space/unit\n"
                f"Status: {item.status.value}",
                fillcolor=colors[item.status]
            )

            dot.edge(loc_node,item_node)
        return dot.render(filename=filename,cleanup=True)

    def generate_report(self):
        items = self.__repository.get_all_item()
        report = []

        for item in items:
            report.append({
                "item_id":item.item_id,
                "sku":item.sku,
                "name":item.name,
                "quantity":item.quantity,
                "location":item.location,
                "status":item.status,
                "low_stock_threshold":item.low_stock_threshold,
                "warehouse_occupancy":item.calculate_storage_requirements()
            })
        return report

    #endregion