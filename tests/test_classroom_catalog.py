import json

import pytest

from classroom_catalog.catalog import ClassroomCatalog
from classroom_catalog.exceptions import (
    CorruptedFileError,
    DublicateIDError,
    EntityError,
    ItemNotFoundError,
    UndoHistoryEmptyError,
    UnsupportedFormatVersionError,
)
from classroom_catalog.models import Classroom
from classroom_catalog.storage import load_catalog, save_catalog


def make_room(
    room_id="A-101",
    name="Лекционная аудитория 101",
    category="лекционная",
    year=2018,
    capacity=60,
    floor=1,
):
    return Classroom(room_id, name, category, year, capacity, floor)


def test_create_valid_classroom():
    room = make_room()
    assert room.id == "A-101"
    assert room.capacity == 60


@pytest.mark.parametrize(
    "changes",
    [
        {"room_id": ""},
        {"name": "   "},
        {"category": ""},
        {"year": True},
        {"capacity": 0},
        {"floor": 0},
    ],
)
def test_reject_invalid_classroom(changes):
    values = {
        "room_id": "A-101",
        "name": "Лекционная аудитория 101",
        "category": "лекционная",
        "year": 2018,
        "capacity": 60,
        "floor": 1,
    }
    values.update(changes)
    with pytest.raises(EntityError):
        make_room(**values)


def test_add_get_remove_classroom():
    catalog = ClassroomCatalog()
    room = make_room()
    catalog.add(room)

    assert catalog.get(room.id) == room
    catalog.remove(room.id)
    assert len(catalog) == 0
    with pytest.raises(ItemNotFoundError):
        catalog.get(room.id)


def test_remove_missing_id_raises_item_not_found():
    catalog = ClassroomCatalog()

    with pytest.raises(ItemNotFoundError):
        catalog.remove("missing-id")


def test_undo_add_removes_last_added_classroom_and_updates_index():
    catalog = ClassroomCatalog()
    room = make_room()
    catalog.add(room)

    catalog.undo()

    assert len(catalog) == 0
    assert room.id not in catalog
    assert catalog.find_by_category(room.category) == []


def test_undo_remove_restores_classroom_and_updates_index():
    catalog = ClassroomCatalog()
    room = make_room()
    catalog.add(room)
    catalog.remove(room.id)

    catalog.undo()

    assert catalog.get(room.id) == room
    assert catalog.find_by_category(room.category) == [room]


def test_undo_without_operations_raises_error():
    with pytest.raises(UndoHistoryEmptyError):
        ClassroomCatalog().undo()


def test_duplicate_id_is_rejected():
    catalog = ClassroomCatalog()
    catalog.add(make_room())

    with pytest.raises(DublicateIDError):
        catalog.add(make_room(name="Другая аудитория"))


def test_search_by_category_and_name_is_case_insensitive():
    catalog = ClassroomCatalog()
    first = make_room()
    second = make_room(
        room_id="B-202",
        name="Компьютерная лаборатория",
        category="лаборатория",
        floor=2,
    )
    catalog.add(first)
    catalog.add(second)

    assert catalog.find_by_category("ЛЕКЦИОННАЯ") == [first]
    assert catalog.find_by_name("КОМПЬЮТЕР") == [second]


def test_category_index_stays_consistent_after_add_and_remove():
    catalog = ClassroomCatalog()
    first = make_room(room_id="A-101", category="Лекционная")
    second = make_room(room_id="A-102", category="лекционная", floor=2)
    other = make_room(room_id="B-201", category="лаборатория", floor=3)

    catalog.add(first)
    catalog.add(second)
    catalog.add(other)
    assert catalog.find_by_category("ЛЕКЦИОННАЯ") == [first, second]

    catalog.remove(first.id)
    assert catalog.find_by_category("лекционная") == [second]

    catalog.remove(second.id)
    assert catalog.find_by_category("лекционная") == []
    assert catalog.find_by_category("лаборатория") == [other]


def test_iteration_follows_insertion_order():
    catalog = ClassroomCatalog()
    rooms = [
        make_room(room_id="A-101"),
        make_room(room_id="B-202", floor=2),
        make_room(room_id="C-303", floor=3),
    ]
    for room in rooms:
        catalog.add(room)

    assert list(catalog) == rooms


def test_json_round_trip(tmp_path):
    catalog = ClassroomCatalog()
    rooms = [make_room(), make_room(room_id="B-202", floor=2)]
    for room in rooms:
        catalog.add(room)
    path = tmp_path / "classrooms.json"

    save_catalog(catalog, path)
    loaded = load_catalog(path)

    assert list(loaded) == rooms
    saved_data = json.loads(path.read_text(encoding="utf-8"))
    assert saved_data["format_version"] == 2
    assert "classrooms" in saved_data


def test_load_migrates_version_1_json(tmp_path):
    room = make_room()
    path = tmp_path / "version_1.json"
    path.write_text(
        json.dumps(
            {
                "format_version": 1,
                "items": [
                    {
                        "id": room.id,
                        "name": room.name,
                        "category": room.category,
                        "year": room.year,
                        "capacity": room.capacity,
                        "floor": room.floor,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    migrated = load_catalog(path)

    assert list(migrated) == [room]
    # Saving the migrated catalog writes the current v2 format.
    save_catalog(migrated, path)
    saved_data = json.loads(path.read_text(encoding="utf-8"))
    assert saved_data["format_version"] == 2
    assert saved_data["classrooms"][0]["id"] == room.id


def test_corrupted_json_is_rejected(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('{ "format_version": ', encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(path)


def test_unknown_format_version_is_rejected(tmp_path):
    path = tmp_path / "future.json"
    path.write_text(
        json.dumps({"format_version": 99, "classrooms": []}), encoding="utf-8"
    )

    with pytest.raises(UnsupportedFormatVersionError):
        load_catalog(path)


def test_failed_load_does_not_change_existing_catalog(tmp_path):
    existing_catalog = ClassroomCatalog()
    original_room = make_room()
    existing_catalog.add(original_room)

    path = tmp_path / "invalid_item.json"
    path.write_text(
        json.dumps(
            {
                "format_version": 2,
                "classrooms": [
                    {
                        "id": "B-202",
                        "name": "Новая аудитория",
                        "category": "лекционная",
                        "year": 2020,
                        # capacity is intentionally missing
                        "floor": 2,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(CorruptedFileError):
        load_catalog(path)

    assert list(existing_catalog) == [original_room]
    assert len(existing_catalog) == 1
