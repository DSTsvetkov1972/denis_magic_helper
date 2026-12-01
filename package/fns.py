import re
#import pyperclip
from datetime import datetime

# Единицы измерения (можно дополнять)
UNITS = [
    "кг", "г", "гр", "мг", "л", "мл",
    "шт", "уп", "пач", "пачка", "пучок", "пуч",
    "качан", "качана", "качанов", "кочан", "кочана",
]

# Регулярка: число (целое или с запятой/точкой) + опциональная единица
UNIT_RE = "|".join(sorted(UNITS, key=len, reverse=True))
PATTERN_SPLIT = re.compile(
    rf'(\d+(?:[.,]\d+)?)\s*({UNIT_RE})?(?=\s|$)',
    re.IGNORECASE,
)

PATTERN_ADD = re.compile(
    rf'^\s*(?P<name>[^\d\-]+?)\s*-?\s*(?P<qty>\d+)\s*(?P<unit>{UNIT_RE})\s*$',
    re.IGNORECASE,
)

PATTERN_DEL = re.compile(r'-\d+')

def split_products(text: str) -> list[tuple[str, str, str]]:
    """
    Возвращает список (название, количество, единица).
    Количество отделяется от названия по числу + единице.
    """

    matches = list(PATTERN_SPLIT.finditer(text))
    result = []
    prev_end = 0

    for m in matches:
        name = text[prev_end:m.start()].strip(" ,;").replace("-", "")
        qty = m.group(1).replace(".", ",")  # Excel по-русски любит запятую
        unit = (m.group(2) or "").strip()
        if name:
            result.append((name, qty, unit))
        prev_end = m.end()

    # хвост без количества (если остался)
    tail = text[prev_end:].strip(" ,;")
    if tail:
        result.append((tail, "", ""))

    return result


def sort_text(text):
    
    if PATTERN_ADD.match(text):
        return 'add_item'
    elif PATTERN_DEL.fullmatch(text):
        return 'del_item'
    else:
        return 'add_rem'



if __name__ == "__main__":
    text = 'ыва-12'
    print(sort_text(text))