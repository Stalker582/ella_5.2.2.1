# ==================== core/validation.py ====================
import re
from difflib import SequenceMatcher

from config import config
from core.logger import ella_thoughts
from core.nlp_processor import nlp_processor, normalize_for_check
from core.offense_detector import contains_scrambled_offense


def validate_name(name):
    """
    Валидация имени пользователя

    Args:
        name: имя для проверки

    Returns:
        tuple: (is_valid, reason)
    """
    ella_thoughts.begin_operation("Валидация имени")
    ella_thoughts.internal_state("Проверяемое имя", name)

    if not name or not isinstance(name, str):
        ella_thoughts.decision("Невалидное имя", "Пустая строка или не строка")
        ella_thoughts.end_operation("Валидация имени", "Пустое имя")
        return False, "пустое имя"

    name = name.strip()

    # Проверка длины
    if len(name) < config.validation.min_name_length:
        ella_thoughts.decision("Слишком короткое имя",
                               f"Длина: {len(name)}, требуется минимум {config.validation.min_name_length}")
        ella_thoughts.end_operation("Валидация имени", "Слишком короткое")
        return False, "слишком короткое"

    if len(name) > config.validation.max_name_length:
        ella_thoughts.decision("Слишком длинное имя",
                               f"Длина: {len(name)}, максимум {config.validation.max_name_length}")
        ella_thoughts.end_operation("Валидация имени", "Слишком длинное")
        return False, "слишком длинное"

    # Проверка допустимых символов
    if not re.match(config.validation.name_regex, name):
        ella_thoughts.decision("Недопустимые символы", "Имя содержит запрещенные символы")
        ella_thoughts.end_operation("Валидация имени", "Недопустимые символы")
        return False, "содержит недопустимые символы"

    # Проверка повторяющихся символов
    if re.match(r'^(.)\1{2,}$', name.lower()):
        ella_thoughts.decision("Повторяющиеся символы", "Имя состоит из повторяющихся символов")
        ella_thoughts.end_operation("Валидация имени", "Повторяющиеся символы")
        return False, "повторяющиеся символы"

    # Проверка на случайный текст
    if is_random_text(name):
        ella_thoughts.decision("Случайный текст", "Имя похоже на случайный набор символов")
        ella_thoughts.end_operation("Валидация имени", "Случайный текст")
        return False, "похоже на случайный текст"

    # Проверка на оскорбительное содержание
    if contains_offensive_content(name):
        ella_thoughts.decision("Оскорбительное имя", "Имя содержит запрещенные слова")
        ella_thoughts.end_operation("Валидация имени", "Оскорбительное содержание")
        return False, "содержит недопустимые слова"

    # Проверка на реалистичность имени
    if not is_plausible_name(name):
        ella_thoughts.decision("Нереалистичное имя", "Имя не похоже на реальное человеческое имя")
        ella_thoughts.end_operation("Валидация имени", "Нереалистичное имя")
        return False, "не похоже на реальное имя"

    ella_thoughts.decision("Имя валидно", "Имя прошло все проверки")
    ella_thoughts.end_operation("Валидация имени", "Валидное имя")
    return True, "валидное имя"


def is_random_text(text):
    """
    Проверка, является ли текст случайным набором символов

    Args:
        text: текст для проверки

    Returns:
        bool: True если текст похож на случайный
    """
    if len(text) < 4:
        return False

    common_patterns = [
        r'^[a-z]{4,}$',  # Только строчные латинские
        r'^[A-Z]{4,}$',  # Только заглавные латинские
        r'^[а-я]{4,}$',  # Только строчные русские
        r'^[А-Я]{4,}$',  # Только заглавные русские
        r'^[0-9]+$',  # Только цифры
        r'(.)\1{3,}',  # Повторяющиеся символы
    ]

    for pattern in common_patterns:
        if re.search(pattern, text):
            return True

    # Проверка последовательностей с клавиатуры
    keyboard_sequences = [
        'qwerty', 'asdf', 'zxcv', 'йцукен', 'фыва', 'ячс',
        '1234', '2345', '3456', 'abcd', 'bcde', 'cdef'
    ]

    text_lower = text.lower()
    for seq in keyboard_sequences:
        if seq in text_lower:
            return True

    return False


def is_plausible_name(name):
    """
    Проверка, похоже ли имя на реальное человеческое имя

    Args:
        name: имя для проверки

    Returns:
        bool: True если имя похоже на реальное
    """
    try:
        # Используем морфологический анализ если доступен
        if nlp_processor.morph_available:
            words = name.split()
            for word in words:
                if len(word) > 1:
                    parsed = nlp_processor.morph.parse(word)[0]
                    if 'Name' in parsed.tag or 'Surn' in parsed.tag:
                        return True
                    if 'NOUN' in parsed.tag:
                        return True

            # Если морфология не определила, используем эвристики
            if looks_like_human_name(name):
                return True
            return False
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка морфологического анализа имени: {e}")

    # Резервная проверка
    return looks_like_human_name(name)


def looks_like_human_name(name):
    """
    Эвристическая проверка на человеческое имя

    Args:
        name: имя для проверки

    Returns:
        bool: True если имя похоже на человеческое
    """
    common_russian_names = {
        'анна', 'мария', 'екатерина', 'софия', 'анастасия', 'дарья', 'виктория',
        'артем', 'александр', 'максим', 'дмитрий', 'иван', 'кирилл', 'николай',
        'сергей', 'михаил', 'андрей', 'евгений', 'владимир', 'павел', 'олег'
    }

    common_foreign_names = {
        'john', 'michael', 'david', 'james', 'robert', 'william', 'richard',
        'emma', 'olivia', 'sophia', 'isabella', 'ava', 'mia', 'charlotte'
    }

    name_lower = name.lower()

    # Проверка распространенных имен
    if name_lower in common_russian_names or name_lower in common_foreign_names:
        return True

    # Проверка русских окончаний
    if re.match(r'^[а-яё]+$', name_lower):
        russian_endings = ['ий', 'ей', 'ай', 'ей', 'я', 'а', 'ья', 'ла', 'на']
        for ending in russian_endings:
            if name_lower.endswith(ending):
                return True

    # Проверка английских окончаний
    if re.match(r'^[a-z]+$', name_lower):
        english_endings = ['y', 'ie', 'ey', 'ah', 'oh', 'en', 'on', 'er']
        for ending in english_endings:
            if name_lower.endswith(ending):
                return True

    # Проверка составных имен (имя + фамилия)
    if len(name.split()) in [2, 3] and all(len(word) > 2 for word in name.split()):
        return True

    return False


def are_words_similar(word1, word2, similarity_threshold=None):
    """
    Проверка схожести слов

    Args:
        word1: первое слово
        word2: второе слово
        similarity_threshold: порог схожести (по умолчанию из конфига)

    Returns:
        bool: True если слова схожи
    """
    if similarity_threshold is None:
        similarity_threshold = config.nlp.similarity_threshold

    if not word1 or not word2:
        return False

    if abs(len(word1) - len(word2)) > 1:
        return False

    if len(word1) < 4 or len(word2) < 4:
        return False

    similarity = SequenceMatcher(None, word1, word2).ratio()
    return similarity >= similarity_threshold


def contains_offensive_content(text):
    """
    Проверка текста на наличие оскорбительного контента

    Args:
        text: текст для проверки

    Returns:
        bool: True если содержит оскорбления
    """
    if not text:
        return False

    from scripts.words import offense

    offense_list = [w for category in offense.values() for w in category]
    normalized_text = normalize_for_check(text)

    if not normalized_text:
        return False

    normalized_offense = []
    for word in offense_list:
        normalized_word = normalize_for_check(word)
        if normalized_word and len(normalized_word) > 2:
            normalized_offense.append(normalized_word)

    normalized_offense = list(set(normalized_offense))

    # Прямое совпадение
    for offensive_word in normalized_offense:
        if offensive_word and offensive_word in normalized_text:
            return True

    # Проверка схожих слов
    words_in_text = re.findall(r'[а-яё]+', text.lower())
    for word in words_in_text:
        if len(word) > 3:
            for offensive_word in normalized_offense:
                if (offensive_word and len(offensive_word) > 3 and
                        are_words_similar(word, offensive_word, 0.8)):
                    return True

    # ДОПОЛНИТЕЛЬНАЯ ПРОВЕРКА НА ЗАМАСКИРОВАННЫЕ ОСКОРБЛЕНИЯ
    if contains_scrambled_offense(text):
        ella_thoughts.decision("Обнаружено замаскированное оскорбление при валидации")
        return True

    # Дополнительная проверка
    for offensive_word in normalized_offense:
        if offensive_word and offensive_word in normalized_text:
            return True

    # Проверка с пониженным порогом схожести
    words_in_text = re.findall(r'[а-яё]+', text.lower())
    for word in words_in_text:
        for offensive_word in normalized_offense:
            if offensive_word and are_words_similar(word, offensive_word, 0.7):
                return True

    return False