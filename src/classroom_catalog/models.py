from dataclasses import dataclass,field
import uuid
from .exceptions import EntityError

@dataclass(frozen=True)
class Classroom:
    name: str
    category: str
    year: int
    capacity: int
    floor: int
    id: str = field(default_factory=lambda:str(uuid.uuid4()))


    def __post_init__(self) -> None:
        if not isinstance(self.id,str) or not self.id.strip():
            raise EntityError("id is not empty string")

        if not isinstance(self.name, str) or not self.name.strip():
            raise EntityError("name is not empty string")

        if not isinstance(self.category, str) or not  self.category.strip():
            raise EntityError("category is not empty string")
        
        if not isinstance(self.year, int) or isinstance(self.year,bool):
            raise EntityError("year is integer number")

        if not isinstance(self.capacity, int ) or isinstance(self.capacity,bool):
            raise EntityError("capacity is integer number")
        if self.capacity <= 0:
            raise EntityError("capacity must be > 0")

        if not isinstance(self.floor, int ) or isinstance(self.floor,bool):
            raise EntityError("floor is integer number")
        if self.floor <= 0:
            raise EntityError("floor must be > 0")
        