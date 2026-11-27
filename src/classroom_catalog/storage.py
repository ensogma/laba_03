import json
from pathlib import Path
from .catalog import ClassroomCatalog
from .exceptions import (
    CorruptedFileError,
    EntityError,
    DublicateIDError,
    UnsupportedFormatVersionError,
)
from .models import Classroom

def save_catalog(catalog: ClassroomCatalog, path: str | Path) -> None:
    data = {
        "format_version": 2,
        "classrooms": [
            {
                "id": room.id,
                "name": room.name,
                "category": room.category,
                "year": room.year,
                "capacity": room.capacity,
                "floor": room.floor,
            }
            for room in catalog

        ],

    }

    Path(path).write_text(
        json.dumps(data,ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_catalog(path: str | Path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CorruptedFileError(f"Cannot read catalog {error}") from error

    if not isinstance(data, dict):
        raise CorruptedFileError("JSON root must be an object")

    version = data.get("format_version")
    if version not in (1, 2):
        raise UnsupportedFormatVersionError(
            f"Unsupported format version: {version!r}"
        )

    # Version 1 stored entries under "items"; v2 uses "classrooms".
    items = data.get("items") if version == 1 else data.get("classrooms")
    if not isinstance(items,list):
        field_name = "items" if version == 1 else "classrooms"
        raise CorruptedFileError(f"'{field_name}' field must be list")

    catalog = ClassroomCatalog()

    try:
        for item in items:
            if not isinstance(item, dict):
                raise CorruptedFileError("every room must be JSON-object")

            room = Classroom(
                id=item["id"],
                name=item['name'],
                category=item['category'],
                year=item['year'],
                capacity=item['capacity'],
                floor=item['floor'],
            )
            catalog.add(room)

    except (KeyError, TypeError, EntityError, DublicateIDError) as error:
        raise CorruptedFileError(f"Incorectd catalog data: {error}") from error

    return catalog
