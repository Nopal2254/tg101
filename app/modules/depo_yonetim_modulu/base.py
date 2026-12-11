from abc import ABC, abstractmethod
from enum import Enum
import random
import math

class ItemStatus(Enum):
    IN_STOCK = "in stock"
    LOW_STOCK = "low stock"
    OUT_OF_STOCK = "out of stock"

class StockItemBase(ABC):
    def __init__(self,
                 sku: str,
                 name:str,
                 quantity:int,
                 location:str,
                 low_stock_threshold:int | None = None
        ):

        if not isinstance(name,str) or not name.strip():
            raise ValueError("Name must be non-empty string")

        # not a big deal now, but if the number of item goes up, the percentage up to
        self.__item_id = random.randint(100000,999999)
        self.__sku = ""
        self.__name = name

        self.__quantity = 0
        self.__location = ""

        if low_stock_threshold == None:
            low_stock_threshold = math.ceil(quantity * 0.2)

        self.sku = sku
        
        self.low_stock_threshold = low_stock_threshold        
        
        self.quantity = quantity
        self.location = location

        self.update_status()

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
        if not self.validate_sku(value):
            raise ValueError("SKU must be a non-empty string.")
        
        self.__sku = self.normalize_sku(value)

    #Name
    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self,value):
        if not isinstance(value,str):
            raise TypeError("Name must be a string")

        self.__name = value

    #Location
    @property
    def location(self):
        return self.__location

    @location.setter
    def location(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Invalid location")

        self.__location = value.strip().upper()
        
    #Quantity
    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        if type(value) is not int or value < 0:
            raise ValueError("Quantity must be a non-negative integer.")
        self.__quantity = value
        self.update_status()
    
    #Status
    @property
    def status(self):
        return self.__status

    def update_status(self):
        if self.__quantity == 0:
            self.__status = ItemStatus.OUT_OF_STOCK

        elif self.quantity <= self.low_stock_threshold:
            self.__status = ItemStatus.LOW_STOCK
        else:
            self.__status = ItemStatus.IN_STOCK

    @property
    def low_stock_threshold(self) -> int:
        return self.__low_stock_threshold

    @low_stock_threshold.setter
    def low_stock_threshold(self,value:int):
        if type(value) is not int:
            raise TypeError("Threshold must be integer")
        if value < 0:
            raise ValueError("Number must be positive")
        self.__low_stock_threshold = value
        self.update_status()

    @abstractmethod
    def calculate_storage_requirements(self) -> float:
        pass

    @abstractmethod
    def get_handling_instructions(self) -> str:
        pass

    def increase_quantity(self, amount:int):
        if type(amount) is not int:
            raise TypeError("Amount must be integer")
        
        if amount < 0:
            raise ValueError("Amount must be positive")
        
        self.quantity += amount
        self.update_status()

    def decrease_quantity(self, amount:int):
        if type(amount) is not int:
            raise TypeError("Amount must be integer")
        
        if amount < 0:
            raise ValueError("Amount must be positive")

        if not self.can_fulfill(amount):
            raise ValueError("Insufficient stock to fulfill the request.")
        
        self.quantity -= amount
        self.update_status()

    def can_fulfill(self,amount:int):
        if type(amount) is not int:
            raise TypeError("Amount must be integer")
        
        if amount < 0:
            raise ValueError("Amount must be positive")
        
        return self.quantity >= amount

    def item_description(self):
        return f"{self.__sku} ({self.item_id}) {self.name} : Quantity {self.quantity} | Status {self.__status.value} at {self.__location}"

    def to_dict(self):
        return {
            "item_id": self.item_id,
            "sku": self.sku,
            "name": self.name,
            "quantity": self.quantity,
            "location": self.location,
            "status": self.status.value,
            "low_stock_threshold": self.low_stock_threshold
        }
    
    # SKU validation and normalization methods
    @staticmethod
    def validate_sku(value):
        if isinstance(value, str) and value.strip():
            return True
        return False

    @abstractmethod
    def calculate_storage_for_quantity(self, quantity:int)-> float:
        pass

    @staticmethod
    def normalize_sku(value):
        return value.upper().strip()

    # debugin
    def __repr__(self):
        return f"StockItemBase(sku={self.__sku}, name={self.__name}, quantity={self.__quantity}, location={self.__location}, status={self.__status.value}))"

    def __str__(self):
        return f"{self.__sku} ({self.item_id}) {self.name} : Quantity {self.quantity} | Status {self.__status.value} at {self.__location}"