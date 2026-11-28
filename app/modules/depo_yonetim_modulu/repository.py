from base import StockItemBase, ItemStatus

class WarehouseRepository:
    def __init__(self):
        self.__items:dict[int, StockItemBase] = {}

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

    def find_by_sku(self,sku):
        item = self.__items.get(sku)
        return item

    def filter_by_status(self, status:ItemStatus):
        filtered = []
        for i in self.__items.values():
            if i.status == status:
                filtered.append(i)

        return filtered

    def filter_by_location(self,location):
        filtered = []
        for i in self.__items.values():
            if i.location == location:
                filtered.append(i)
        return filtered

    def get_all_item(self):
        return self.__items.values()

class WarehouseService:
    def __init__(self,repository: WarehouseRepository):
        self.__repository = repository

    def register_item(self,item):
        self.__repository.add_item(item)

    def add_stock(self,item_id,amount):
        item = self.__repository.find_by_id(item_id)
        if item:
            item.increase_quantity(amount)
            return item
        raise ValueError(f"Item with {item_id} not found")

    def remove_stock(self,item_id,amount):
        item = self.__repository.find_by_id(item_id)
        if item:
            item.decrease_quantity(amount)
            return item
        raise ValueError(f"Item with {item_id} not found")

    def move_item(self,item_id,new_location):
        item = self.__repository.find_by_id(item_id)
        if item:
            item.location = new_location
            item.update_status()
            return item
        raise ValueError(f"Item with {item_id} not found")

    def get_low_stock(self):
        return self.__repository.filter_by_status(ItemStatus.LOW_STOCK)

    def get_out_of_stock(self):
        return self.__repository.filter_by_status(ItemStatus.OUT_OF_STOCK)

    def search_by_sku(self,sku):
        search_sku = sku.upper()
        items = self.__repository.get_all_item()

        for item in items:
            if item.sku == search_sku:
                return item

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
