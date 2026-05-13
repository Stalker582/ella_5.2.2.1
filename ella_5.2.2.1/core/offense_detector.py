import re
from scripts.words import offense

# Объединённый список всех оскорбительных слов из словаря
_OFFENSE_WORDS = [word for category in offense.values() for word in category]

def _word_to_scrambled_pattern(word: str) -> str:
    """
    Превращает слово в регулярное выражение, которое находит его,
    даже если между буквами есть любые не-русские-буквенные символы.
    Добавляет границы слов, чтобы не находить внутри других слов.
    """
    letters = [re.escape(ch) for ch in word]
    # Между буквами может быть любое количество символов, не являющихся русскими буквами
    inner = r'[^а-яё]*'.join(letters)
    # Границы: перед первой буквой не должно быть русской буквы, после последней тоже
    return r'(?<![а-яё])' + inner + r'(?![а-яё])'

# Компилируем общий шаблон один раз при импорте
_SCREAMBLED_PATTERN = None

def _get_scrambled_pattern():
    global _SCREAMBLED_PATTERN
    if _SCREAMBLED_PATTERN is None:
        patterns = []
        for word in _OFFENSE_WORDS:
            # Пропускаем слишком короткие слова (менее 2 букв)
            if len(word) < 2:
                continue
            patterns.append(_word_to_scrambled_pattern(word))
        if patterns:
            _SCREAMBLED_PATTERN = re.compile('|'.join(patterns), re.IGNORECASE)
        else:
            # Пустой шаблон, который никогда не сработает
            _SCREAMBLED_PATTERN = re.compile(r'(?!x)x')
    return _SCREAMBLED_PATTERN

def contains_scrambled_offense(text: str) -> bool:
    """
    Проверяет, содержится ли в тексте какое-либо оскорбительное слово,
    даже если между его буквами вставлены произвольные не-буквенные символы.
    Возвращает True при первом же совпадении.
    """
    if not text or not isinstance(text, str):
        return False
    pattern = _get_scrambled_pattern()
    return bool(pattern.search(text))

def find_scrambled_offense(text: str):
    """
    Ищет в тексте оскорбительное слово, даже с произвольными разделителями.
    Возвращает каноническую форму слова из словаря offense, если найдено,
    иначе None.
    """
    if not contains_scrambled_offense(text):
        return None
    # Перебираем все слова из словаря и проверяем каждое отдельно
    for word in _OFFENSE_WORDS:
        if len(word) < 2:
            continue
        pattern = re.compile(_word_to_scrambled_pattern(word), re.IGNORECASE)
        if pattern.search(text):
            return word
    return None