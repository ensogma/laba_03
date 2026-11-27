class CatalogError(Exception):
    """Base exception error"""
class EntityError(CatalogError):
    """Incorrect entity entered"""
class DublicateIDError(CatalogError):
    """ID dublicated"""
class ItemNotFoundError(CatalogError):
    """Object with such id not found"""
class UnsupportedFormatVersionError(CatalogError):
    """Unsupported JSON format version"""
class CorruptedFileError(CatalogError):
    """Invalid or damaged catalog file"""

class UndoHistoryEmptyError(CatalogError):
    """There is no catalog operation to undo."""
