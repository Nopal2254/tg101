# app/modules/module_1/base.py
from abc import ABC, abstractmethod
from enum import Enum

class itemStatus(Enum):
    AVAILABLE = "available"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"


class StockItemBase(ABC):
    def __init__(self, item_id: int, sku: str,name:str,quantity:int,location:str):
        self.__item_id = item_id 
        self.__sku = sku
        self.__name = name
        self.__quantity = quantity
        self.__location = location
        self.__status = itemStatus.AVAILABLE

    #WIP Item id could be randomly generated or assigned based on some logic, but for now, it's passed in the constructor.
    #item_id
    @property
    def item_id(self):
        return self.__item_id

    #SKU-stock keepin unit typeshi
    @property
    def sku(self):
        return self.__sku

    #Name
    @property
    def name(self):
        return self.__name

    #Location
    @property
    def location(self):
        return self.__location

    #Quantity
    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Quantity must be a non-negative integer.")
        if value == 0:
            self.__status = itemStatus.OUT_OF_STOCK
        
        self.__quantity = value
    
    #Status
    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, value):
        if not isinstance(value, itemStatus):
            raise ValueError("Status must be an instance of itemStatus Enum.")
        self.__status = value

    
    @abstractmethod
    def method1(self) -> None:
        # metot tanimi 2344445
        pass