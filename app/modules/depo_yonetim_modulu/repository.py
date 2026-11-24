from app.modules.depo_yonetim_modulu.base import StockItemBase, itemStatus

class WarehouseRepository:
    def __init__(self):
        pass

    def add(self,item):
        pass

    def remove(self,item):
        pass

    def find_by_id(self,item_id):
        pass

    def filter_by_status(self, status:itemStatus):
        pass

    def filter_by_location(self,location):
        pass

    def get_all(self):
        pass



class WarehouseServive:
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
    