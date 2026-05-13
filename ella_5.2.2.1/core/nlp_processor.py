# ==================== core/nlp_processor.py ====================
import re
import sys
from datetime import datetime

from config import config
from core.logger import ella_thoughts
from core.offense_detector import contains_scrambled_offense


class NLPProcessor:
    """Обработчик естественного языка для системы Элла"""

    def __init__(self):
        self.morph = None
        self.morph_available = False
        self._initialize_morph_analyzer()

    def _initialize_morph_analyzer(self):
        """Инициализация морфологического анализатора"""
        try:
            import pymorphy3
            self.morph = pymorphy3.MorphAnalyzer()
            self.morph_available = True
            ella_thoughts.system_action("pymorphy3 инициализирован")
        except ImportError:
            sys.stderr.write("\nПредупреждение: pymorphy3 не установлен. Используется базовая обработка текста.\n")
            ella_thoughts.system_action("pymorphy3 не доступен, используется базовая обработка")

    def normalize_text(self, text):
        """Нормализация текста: приведение к нижнему регистру, удаление лишних символов"""
        if not text:
            return ""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text

    def tokenize(self, text):
        """Токенизация текста на слова"""
        return self.normalize_text(text).split()

    def lemmatize(self, word):
        """Лемматизация слова (приведение к нормальной форме)"""
        if not self.morph_available or not self.morph or not word:
            return word
        try:
            parsed = self.morph.parse(word)[0]
            return parsed.normal_form
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка лемматизации слова '{word}': {e}")
            return word

    def analyze_sentiment(self, text, offense_list, agreement_list, negative_list):
        """
        Анализ тональности текста

        Args:
            text: анализируемый текст
            offense_list: список оскорбительных слов
            agreement_list: список слов согласия
            negative_list: список слов отрицания

        Returns:
            tuple: (is_offense, is_agreed, is_denied)
        """
        if not text:
            return False, False, False

        original_text = text.lower()
        words = self.tokenize(text)
        lemmas = [self.lemmatize(word) for word in words]

        # Проверка согласия
        agreement_lemmas = [self.lemmatize(w) for w in agreement_list]
        is_agreed = any(lemma in agreement_lemmas for lemma in lemmas)

        # Проверка отрицания
        negative_lemmas = [self.lemmatize(w) for w in negative_list]
        is_denied = any(lemma in negative_lemmas for lemma in lemmas)

        # Проверка оскорблений
        offense_lemmas = [self.lemmatize(w) for w in offense_list]
        is_offense = any(lemma in offense_lemmas for lemma in lemmas)

        # Дополнительная проверка опасного контекста
        if not is_offense:
            is_offense = self._check_dangerous_context(original_text, lemmas)

        # Проверка безопасного контекста (ложные срабатывания)
        if is_offense and self._check_safe_context(original_text):
            is_offense = False

        # Учет отрицательных частиц
        if "не" in lemmas:
            is_denied = True

        return is_offense, is_agreed, is_denied

    def _check_dangerous_context(self, text, lemmas):
        """Проверка опасных контекстов и паттернов"""
        danger_words = {
            'давал': ['врот', 'рот', 'пизд', 'жоп', 'анал', 'анус', 'мам', 'мат', 'сестр', 'баб'],
            'еба': ['мам', 'мат', 'предк', 'сестр', 'баб', 'рот', 'pизд', 'жоп'],
            'сос': ['ху', 'хер', 'член', 'пенис'],
            'хуй': ['сос', 'врот', 'встав', 'засун'],
            'пизд': ['еба', 'трах', 'встав', 'засун']
        }

        # Проверка сочетаний слов
        for i in range(len(lemmas) - 1):
            current_word = lemmas[i]
            next_word = lemmas[i + 1] if i + 1 < len(lemmas) else ""
            if current_word in danger_words:
                if any(danger in next_word for danger in danger_words[current_word]):
                    return True

        # Проверка опасных паттернов
        dangerous_patterns = [
            r'(давал|давала|ебал|ебала).{0,5}(мат|мамк|матер|сестр|бабуш)',
            r'(мат|мамк|матер|сестр|бабуш).{0,5}(давал|давала|ебал|ебала)',
            r'(в|на|за).{0,3}(рот|пизд|жоп|анал|анус)',
            r'(сос|соса|соси).{0,3}(ху|хер|член|пенис)',
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _check_safe_context(self, text):
        """Проверка безопасных контекстов (исключения)"""
        safe_patterns = [
            r'давай.{0,10}(познаком|друг|обща|говор|узна|игра|вмест|начин|дела)',
            r'(анализ|аналог|аналогичн|аналогия)',
            r'(рота|ротный|ротовой)',
            r'(пиздон|пиздец|распиздон)',
        ]
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in safe_patterns)


# Глобальный экземпляр NLP процессора
nlp_processor = NLPProcessor()


def analyze_text_sentiment(text, offense_words, agreement_words, negative_words):
    """
    Анализ тональности текста с логированием

    Args:
        text: анализируемый текст
        offense_words: список оскорбительных слов
        agreement_words: список слов согласия
        negative_words: список слов отрицания

    Returns:
        tuple: (is_offense, is_agreed, is_denied)
    """
    ella_thoughts.begin_operation("Анализ тональности текста")
    ella_thoughts.user_input(text)

    if not text:
        ella_thoughts.decision("Пустой текст", "Нет данных для анализа")
        ella_thoughts.end_operation("Анализ тональности текста", "Пустой ввод")
        return False, False, False

    # Нормализация текста
    ella_thoughts.nlp_analysis("Нормализация текста", text)
    normalized_text = nlp_processor.normalize_text(text)
    ella_thoughts.internal_state("Нормализованный текст", normalized_text)

    # Токенизация
    tokens = nlp_processor.tokenize(text)
    ella_thoughts.nlp_analysis("Токенизация", f"Получено {len(tokens)} токенов", tokens)

    # Лемматизация
    lemmas = [nlp_processor.lemmatize(word) for word in tokens]
    ella_thoughts.nlp_analysis("Лемматизация", f"Получено {len(lemmas)} лемм", lemmas)

    # Проверка оскорблений
    offense_lemmas = [nlp_processor.lemmatize(w) for w in offense_words]
    is_offense = any(lemma in offense_lemmas for lemma in lemmas)

    found_offenses = [lemma for lemma in lemmas if lemma in offense_lemmas]
    ella_thoughts.nlp_analysis(
        "Проверка оскорблений",
        f"Найдено оскорблений: {len(found_offenses)}",
        found_offenses if found_offenses else None
    )

    # ДОПОЛНИТЕЛЬНАЯ ПРОВЕРКА НА ЗАМАСКИРОВАННЫЕ ОСКОРБЛЕНИЯ
    if not is_offense and contains_scrambled_offense(text):
        is_offense = True
        ella_thoughts.decision("Обнаружено замаскированное оскорбление (с произвольными разделителями)")

    # Проверка согласия
    agreement_lemmas = [nlp_processor.lemmatize(w) for w in agreement_words]
    is_agreed = any(lemma in agreement_lemmas for lemma in lemmas)

    found_agreements = [lemma for lemma in lemmas if lemma in agreement_lemmas]
    ella_thoughts.nlp_analysis(
        "Проверка согласия",
        f"Найдено слов согласия: {len(found_agreements)}",
        found_agreements if found_agreements else None
    )

    # Проверка отрицания
    negative_lemmas = [nlp_processor.lemmatize(w) for w in negative_words]
    is_denied = any(lemma in negative_lemmas for lemma in lemmas)

    found_negatives = [lemma for lemma in lemmas if lemma in negative_lemmas]
    ella_thoughts.nlp_analysis(
        "Проверка отрицания",
        f"Найдено слов отрицания: {len(found_negatives)}",
        found_negatives if found_negatives else None
    )

    # Дополнительная проверка контекста
    if not is_offense:
        is_offense = nlp_processor._check_dangerous_context(text.lower(), lemmas)
        if is_offense:
            ella_thoughts.decision("Обнаружен опасный контекст", "Паттерн текста указывает на оскорбление")

    result = (is_offense, is_agreed, is_denied)
    reasoning = f"Оскорбление: {is_offense}, Согласие: {is_agreed}, Отрицание: {is_denied}"
    ella_thoughts.decision("Результат анализа тональности", reasoning)

    ella_thoughts.end_operation("Анализ тональности текста", result)
    return result


def normalize_for_check(text):
    """
    Нормализация текста для проверки (удаление не-буквенных символов)

    Args:
        text: исходный текст

    Returns:
        str: нормализованный текст
    """
    if not text:
        return ""
    normalized = text.lower()

    # Замена английских букв на русские (для борьбы с обходом фильтров)
    eng_to_rus = {
        'a': 'а', 'c': 'с', 'e': 'е', 'o': 'о', 'p': 'р',
        'x': 'х', 'y': 'у', 'k': 'к', 'm': 'м', 'h': 'н',
        't': 'т', 'b': 'в', 'u': 'у'
    }
    for eng, rus in eng_to_rus.items():
        normalized = normalized.replace(eng, rus)

    # Удаление всех не-буквенных символов
    normalized = re.sub(r'[^а-яё]', '', normalized)
    return normalized