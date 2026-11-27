from base import StockItemBase, ItemStatus


class WarehouseRepository:
    def __init__(self):
        self.__items:dict[int, StockItemBase]

    def add(self,item: StockItemBase):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item must be StockItemBase")
        if item.item_id in self.__items:
            raise ValueError("Item ID already exist")
        self.__items[item.item_id] = item
        
    def remove(self,item):
        if not isinstance(item,StockItemBase):
            raise TypeError("Item must be StockItemBase")
        if item.item_id not in self.__items:
            raise ValueError("Item ID doesnt exist")
        # WIP

    def find_by_id(self,item_id):
        pass

    def filter_by_status(self, status:ItemStatus):
        pass

    def filter_by_location(self,location):
        pass

    def get_all(self):
        pass



class WarehouseService:
    def __init__(self,repository):
        pass

    def register_item(self,item):
        pass

    def add_stock(self,item_id,amount):
        pass

    def remove_stock(self,item_id,amount):
        pass

    def move_item(self,item_id,location):
        pass

    def get_low_stock(self):
        pass

    def search_by_sku(self):
        pass

    def generate_report(self):
        pass
