from .base import StockItemBase
from enum import Enum
import math

class PackagingType(Enum):
    CARDBOARD = "cardboard"
    WOODEN = "wooden"
    PLASTIC = "plastic"

class StandardItem(StockItemBase):
    def __init__(self
                 ,sku: str,
                 name:str, quantity:int, location:str,
                 low_stock_threshold = None,
                 packaging_type:PackagingType = PackagingType.CARDBOARD,
                 unit_volume:float = 1.0
        ):
        super().__init__(
            sku,name,quantity,location,low_stock_threshold
        )

        self.packaging_type = packaging_type
        self.unit_volume = unit_volume

    @property
    def packaging_type(self):
        return self.__packaging_type

    @packaging_type.setter
    def packaging_type(self,value):
        if not isinstance(value,PackagingType):
            raise TypeError("Value must be Packaging Type")

        self.__packaging_type = value

    @property
    def unit_volume(self):        
        return self.__unit_volume

    @unit_volume.setter
    def unit_volume(self,value):
        if type(value) not in (int,float):
            raise TypeError("Volume must be numeric")

        if not math.isfinite(value):
            raise ValueError("Value must be finite")

        if value <= 0:
            raise ValueError("Volume must be positive")

        self.__unit_volume = float(value)

    def calculate_storage_for_quantity(self, quantity: int) -> float:
        return quantity * self.unit_volume

    def calculate_storage_requirements(self):
        return self.calculate_storage_for_quantity(self.quantity)

    def get_handling_instructions(self):
        return "Handle with care. Store in a dry and clean environment."

    def get_packaging_info(self):
        return self.packaging_type

    @classmethod
    def from_dict(cls,data:dict):
        return cls(
            sku=data["sku"],
            name=data["name"],
            quantity=data["quantity"],
            location=data["location"],
            packaging_type=PackagingType(data["packaging_type"]),
            unit_volume=data["unit_volume"]
        )

    def to_dict(self):
        data = super().to_dict()

        data.update({
            "packaging_type": self.packaging_type.value,
            "unit_volume": self.unit_volume
        })

        return data

class ProtectionLevel(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    def multiplier(self):
        if self == ProtectionLevel.HIGH:
            return 3
        elif self == ProtectionLevel.MEDIUM:
            return 2
        elif self == ProtectionLevel.LOW:
            return 1
        else:
            raise ValueError("Something wrong")

class FragileItem(StockItemBase):
    def __init__(self,
                 sku: str,
                 name:str,
                 quantity:int,
                 location:str,
                 low_stock_threshold = None,
                 protection_level:ProtectionLevel = ProtectionLevel.LOW,  
                 fragility_rating :int = 1
        ):
        super().__init__(
            sku,name,quantity,location,low_stock_threshold
        )
        self.protection_level = protection_level
        self.fragility_rating = fragility_rating # WIP : a function

    @property
    def protection_level(self):
        return self.__protection_level

    @protection_level.setter
    def protection_level(self,value):
        if not isinstance(value,ProtectionLevel):
            raise TypeError("Value must be protection level")
        
        self.__protection_level = value
    
    @property
    def fragility_rating(self):
        return self.__fragility_rating

    @fragility_rating.setter
    def fragility_rating(self,value):
        if type(value) is not int:
            raise TypeError("Value must be integer")
        if not 1 <= value <= 5:
            raise ValueError("Rating must be between 1 and 5 (5 = most fragile)")
        
        self.__fragility_rating = value

    def calculate_storage_for_quantity(self, quantity: int) -> float:
        return quantity * 1.5 * self.protection_level.multiplier()

    def calculate_storage_requirements(self):
        return self.calculate_storage_for_quantity(self.quantity)

    def get_handling_instructions(self):
        return "Handle with extreme care. Store in a secure and padded environment."

    def require_extra_protection(self):
        if self.fragility_rating > 3 or self.protection_level == ProtectionLevel.HIGH:
            return True
        return False 
    
    @classmethod
    def from_dict(cls,data:dict):
        return cls(
            sku=data["sku"],
            name=data["name"],
            quantity=data["quantity"],
            location=data["location"],
        )
    
    def to_dict(self):
        data = super().to_dict()

        data.update({
            "protection_level": self.protection_level.value,
            "fragility_rating": self.fragility_rating
        })

        return data

class ColdChainItem(StockItemBase):
    def __init__(
            self,
            sku: str,
            name:str,
            quantity:int,
            location:str,
            low_stock_threshold = None,
            min_temperature = -10,
            max_temperature = 0
        ):
        super().__init__(
            sku,name,quantity,location,low_stock_threshold
        )
        if type(min_temperature) not in (int, float):
            raise TypeError("Invalid minimum temperature")

        if type(max_temperature) not in (int, float):
            raise TypeError("Invalid maximum temperature")

        if not all(map(math.isfinite, (min_temperature, max_temperature))):
            raise ValueError("Temperatures must be finite")

        if min_temperature >= max_temperature:
            raise ValueError("Invalid temperature range")

        self.__min_temperature = 0
        self.__max_temperature = 0

        self.min_temperature = min_temperature
        self.max_temperature = max_temperature

    @property
    def min_temperature(self):
        return self.__min_temperature

    @min_temperature.setter
    def min_temperature(self,value):
        if not isinstance(value,(int,float)):
            raise TypeError("Value must be either int or float")
        if value >= self.max_temperature:
            raise ValueError("Value must be lower than max temperature")
        
        self.__min_temperature = value

    @property
    def max_temperature(self):
        return self.__max_temperature

    @max_temperature.setter
    def max_temperature(self,value):
        if not isinstance(value,(int,float)):
            raise TypeError("Value must be either int or float")

        if value <= self.min_temperature:
            raise ValueError("Value must be higher than min temperature")
        
        self.__max_temperature = value

    def calculate_storage_for_quantity(self, quantity: int) -> float:
        return quantity * 2.0

    def calculate_storage_requirements(self):
        return self.calculate_storage_for_quantity(self.quantity)  

    def get_handling_instructions(self):
        return "Store in a temperature-controlled environment. Follow cold chain protocols."

    def is_temperature_safe(self,temperature:float):
        return self.min_temperature <= temperature <= self.max_temperature
    
    @classmethod
    def from_dict(cls,data:dict):
        return cls(
            sku=data["sku"],
            name=data["name"],
            quantity=data["quantity"],
            location=data["location"],
        )
    
    def to_dict(self):
        data = super().to_dict()

        data.update({
            "min_temperature": self.min_temperature.value,
            "max_temperature": self.max_temperature
        })

        return data

class StorageType(Enum):
    STANDARD = "standard"
    FRAGILE = "fragile"
    COLD_CHAIN = "cold chain"

class StorageLocation:
    def __init__(
            self,
            location_id:str,
            capacity:float,
            storage_type:StorageType,
            temperature: float | None = None
            ):
        self.location_id = location_id
        self.capacity = capacity
        self.storage_type = storage_type
        self.temperature = temperature

    @property
    def location_id(self):
        return self.__location_id

    @location_id.setter
    def location_id(self,value):
        if not isinstance(value,str) or not value.strip():
            raise ValueError("Location ID must be non empty string")

        self.__location_id = value.strip().upper()

    @property
    def capacity(self):
        return self.__capacity

    @capacity.setter
    def capacity(self,value):
        if type(value) not in (int,float):
            raise TypeError("Cpacity must be either int or float")

        if not math.isfinite(value) or value <= 0:
            raise ValueError("Capacity must be positive and finite")

        self.__capacity = float(value)

    @property
    def storage_type(self):
        return self.__storage_type

    @storage_type.setter
    def storage_type(self,value):
        if not isinstance(value,StorageType):
            raise TypeError("Storage type must be StorageType")
        
        self.__storage_type =value
    
    @property
    def temperature(self):
        return self.__temperature

    @temperature.setter
    def temperature(self,value:float | None):
        if value is not None:
            if type(value) not in (float,int):
                raise TypeError("Temperature must be either float or int")
            
            if not math.isfinite(value):
                raise ValueError("Temperature must be finite")

        self.__temperature = value