# app/modules/module_1/implementations.py
from app.modules.depo_yonetim_modulu.base import StockItemBase

class StandardItem(StockItemBase):
    def __init__(self, item_id: int, sku: str,name:str,quantity:int,location:str):
        super().__init__(item_id, sku,name,quantity,location)

    def method1(self):
        print(f"Sinif Attribute: {self.base1Attribute}")

class FragileItem(StockItemBase):
    def __init__(self, item_id: int, sku: str,name:str,quantity:int,location:str):
        super().__init__(item_id, sku,name,quantity,location)

    def method1(self):
        print(f"Sinif Attribute: {self.base1Attribute}")

class ColdChainItem(StockItemBase):
    def __init__(self, item_id: int, sku: str,name:str,quantity:int,location:str):
        super().__init__(item_id, sku,name,quantity,location)

    def method1(self):
        print(f"Sinif Attribute: {self.base1Attribute}")