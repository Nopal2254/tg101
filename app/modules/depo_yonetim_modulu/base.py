from abc import ABC, abstractmethod
from enum import Enum
import random

class itemStatus(Enum):
    IN_STOCK = "in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"

class StockItemBase(ABC):
    def __init__(self,
                 sku: str,
                 name:str,
                 quantity:int,
                 low_stock_threshold:int,
                 location:str
        ):

        if not isinstance(name,str) or not name.strip():
            raise ValueError("Name must be non-empty string")

        self.__item_id = random.randint(100000,999999)
        self.__sku = sku.upper()
        self.__name = name

        self.__quantity = 0
        self.__location = ""
        

        self.__status = itemStatus.IN_STOCK
        
        self.location = location
        self.quantity = quantity
        self.low_stock_threshold = quantity * 0.2

    #WIP Item id could be randomly generated or assigned based on some logic, but for now, it's passed in the constructor.
    #item_id
    @property
    def item_id(self):
        return self.__item_id

    #SKU-stock keepin unit typeshi
    @property
    def sku(self):
        return self.__sku

    @sku.setter
    def sku(self,value):
        if not isinstance(value,str):
            raise TypeError("SKU must be string")
        
        self.sku = value.upper()

    #Name
    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self,value):
        if not isinstance(value,str):
            raise TypeError("Name must be a string")

        self.name = value

    #Location
    @property
    def location(self):
        return self.__location

    @location.setter
    def location(self,value):
        if not isinstance(value,str):
            raise TypeError("Location must be string")

    #Quantity
    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        if type(value) is not int or value < 0:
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
    
    @property
    def low_stock_threshold(self):
        return self.low_stock_threshold

    @low_stock_threshold.setter
    def low_stock_threhold(self,value):
        if type(value) is not int:
            raise TypeError("Threshold must be integer")
        
        if value < 0:
            raise ValueError("Number must be positive")
        self.low_stock_threshold = value
    
    @abstractmethod
    def method1(self) -> None:
        # metot tanimi 2344445
        pass