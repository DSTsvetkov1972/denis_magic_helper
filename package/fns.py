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
PATTERN = re.compile(
    rf'(\d+(?:[.,]\d+)?)\s*({UNIT_RE})?(?=\s|$)',
    re.IGNORECASE,
)

trial = datetime(2026, 12, 6)
trial_massage = 'Нравится программка? Позолотите ручку!'

def split_products(text: str) -> list[tuple[str, str, str]]:
    """
    Возвращает список (название, количество, единица).
    Количество отделяется от названия по числу + единице.
    """
    matches = list(PATTERN.finditer(text))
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


def to_tsv(items: list[tuple[str, str, str]]) -> str:
    """Формирует TSV: Название \t Кол-во \t Ед.изм."""
    
    lines = ["Название\tКоличество\tЕд.изм.\n"]
    for name, qty, unit in items:
        lines.append(f"{name}\t{qty}\t{unit}")
    return "".join(lines)


def main():

    text = pyperclip.paste().strip()


    items = split_products(text)
    tsv = to_tsv(items)

    if datetime.now()<=trial:
        pyperclip.copy(tsv)
    else:
        pyperclip.copy(trial_massage)                



if __name__ == "__main__":
    main()