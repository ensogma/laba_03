# Classroom Catalog

Учебный проект на Python для хранения и поиска аудиторий. Каталог поддерживает добавление и удаление объектов, поиск по названию и категории, а также загрузку и сохранение данных в JSON.

## Возможности

- Проверка данных аудитории при создании.
- Генерация идентификатора через `uuid` при отсутствии явного `id`.
- Добавление, получение и удаление аудиторий.
- Поиск по подстроке в названии без учета регистра.
- Поиск по категории с индексом категорий и без учета регистра.
- Сериализация и десериализация каталога в JSON.
- Чтение формата JSON версии 1 с последующей миграцией при сохранении.
- Обработка некорректных данных и ошибок формата файла через собственные исключения.

## Требования

- Python 3.10 или новее.
- Для тестов: `pytest>=8`.

## Установка

Из корня проекта:

```bash
python -m pip install -e .
```

Для установки вместе с тестовыми зависимостями:

```bash
python -m pip install -e ".[test]"
```

## Быстрый старт

```python
from classroom_catalog.catalog import ClassroomCatalog
from classroom_catalog.models import Classroom
from classroom_catalog.storage import load_catalog, save_catalog

catalog = ClassroomCatalog()

room = Classroom(
    name="Лекционная аудитория 101",
    category="лекционная",
    year=2018,
    capacity=60,
    floor=1,
)

catalog.add(room)

print(catalog.get(room.id))
print(catalog.find_by_category("ЛЕКЦИОННАЯ"))
print(catalog.find_by_name("аудитория"))

save_catalog(catalog, "catalog.json")
loaded = load_catalog("catalog.json")

print(list(loaded))
```

Публичный пример запуска также находится в [`src/try_catalog.py`](src/try_catalog.py).

## Модель `Classroom`

```python
Classroom(
    name: str,
    category: str,
    year: int,
    capacity: int,
    floor: int,
    id: str = <UUID>,
)
```

Поля должны удовлетворять следующим условиям:

- `id` — непустая строка;
- `name` — непустая строка;
- `category` — непустая строка;
- `year` — целое число, но не `bool`;
- `capacity` — целое положительное число;
- `floor` — целое положительное число.

При передаче некорректных значений создается исключение `EntityError`.

## API каталога

`ClassroomCatalog` предоставляет методы:

- `add(classroom)` — добавить аудиторию;
- `get(item_id)` — получить аудиторию по идентификатору;
- `remove(item_id)` — удалить аудиторию;
- `find_by_category(category)` — найти аудитории в категории;
- `find_by_name(query)` — найти аудитории по подстроке названия;
- `len(catalog)` — получить количество аудиторий;
- `iter(catalog)` — перебрать аудитории в порядке добавления;
- `item_id in catalog` — проверить наличие идентификатора.

Для чтения также доступен `ReadOnlyClassroomCatalog`, который не предоставляет методов изменения каталога:

```python
from classroom_catalog.catalog import ReadOnlyClassroomCatalog

readonly_catalog = ReadOnlyClassroomCatalog(catalog)
rooms = readonly_catalog.find_by_category("лекционная")
```

## Хранение в JSON

Функции сохранения и загрузки находятся в `classroom_catalog.storage`:

```python
save_catalog(catalog, "catalog.json")
catalog = load_catalog("catalog.json")
```

Текущий формат файла имеет версию `2`:

```json
{
  "format_version": 2,
  "classrooms": [
    {
      "id": "A-101",
      "name": "Лекционная аудитория 101",
      "category": "лекционная",
      "year": 2018,
      "capacity": 60,
      "floor": 1
    }
  ]
}
```

При загрузке поддерживается устаревшая версия `1`, в которой записи находятся в поле `items`. Для записи на диск всегда используется формат версии `2`.

## Исключения

Модуль `classroom_catalog.exceptions` содержит общие и специализированные ошибки:

- `CatalogError` — базовое исключение;
- `EntityError` — некорректные данные аудитории;
- `DublicateIDError` — аудитория с таким `id` уже существует;
- `ItemNotFoundError` — аудитория не найдена;
- `UnsupportedFormatVersionError` — неподдерживаемая версия файла;
- `CorruptedFileError` — файл отсутствует, поврежден или содержит некорректные данные.

Пример обработки ошибки:

```python
from classroom_catalog.exceptions import ItemNotFoundError

try:
    room = catalog.get("missing-id")
except ItemNotFoundError as error:
    print(error)
```

## Запуск примера

Из корня проекта:

```bash
PYTHONPATH=src python src/try_catalog.py
```

Если пакет установлен в виртуальное окружение, пример можно запустить и так:

```bash
python src/try_catalog.py
```

Пример использует файл [`catalog.json`](catalog.json).

## Тестирование

Установите тестовые зависимости и запустите pytest:

```bash
python -m pip install -e ".[test]"
pytest
```

Тесты находятся в [`tests/test_classroom_catalog.py`](tests/test_classroom_catalog.py).
