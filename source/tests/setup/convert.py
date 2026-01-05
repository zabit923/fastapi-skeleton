from decimal import Decimal
from typing import Any


def convert_decimals(convert_obj: Any) -> str:
    """Функция для конвертации Decimal в строку"""
    if isinstance(convert_obj, Decimal):
        return str(convert_obj)
    return convert_obj
