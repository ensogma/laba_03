from .exceptions import DublicateIDError, ItemNotFoundError


class ClassroomCatalog:
    def __init__(self):
        self._items = {}
        self._category_index = {}

    def add(self, classroom) -> None:
        if classroom.id in self._items:
            raise DublicateIDError(f"ID already exists {classroom.id}")
        self._items[classroom.id] = classroom
        category_key = classroom.category.casefold()
        self._category_index.setdefault(category_key, {})[classroom.id] = classroom

    def get(self, item_id):
        try:
            return self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"classroom with id {item_id} not found") from None

    def remove(self, item_id) -> None:
        if item_id not in self._items:
            raise ItemNotFoundError (f"classroom with id {item_id} not found")
        classroom = self._items.pop(item_id)
        category_key = classroom.category.casefold()
        category_items = self._category_index[category_key]
        del category_items[item_id]
        if not category_items:
            del self._category_index[category_key]

    def find_by_category(self, category: str):
        category_items = self._category_index.get(category.casefold(), {})
        return list(category_items.values())

    def find_by_name(self, query: str):
        query = query.casefold()
        return [
            room for room in self._items.values()
            if query in room.name.casefold()
        ]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items.values())

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items
        

class ReadOnlyClassroomCatalog:
    def __init__(self, catalog: ClassroomCatalog):
        self._catalog = catalog

    def get(self, item_id: str):
        return self._catalog.get(item_id)

    def find_by_category(self, category: str):
        return tuple(self._catalog.find_by_category(category))

    def find_by_name(self, query: str):
        return tuple(self._catalog.find_by_name(query))

    def __len__(self) -> int:
        return len(self._catalog)

    def __iter__(self):
        return iter(self._catalog)
