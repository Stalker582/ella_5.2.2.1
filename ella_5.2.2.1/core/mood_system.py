# ==================== core/mood_system.py ====================
import json
from datetime import datetime

from config import config
from core.logger import ella_thoughts
from core.nlp_processor import nlp_processor


def setup_mood_storage():
    """
    Создает папку и файл для хранения настроения пользователя

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Инициализация хранилища настроения")

    try:
        # Создаем директорию если не существует
        config.paths.data_dir.mkdir(parents=True, exist_ok=True)

        # Если файла нет, создаем с начальными значениями
        if not config.paths.mood_file.exists():
            initial_mood_data = {
                "current_mood": config.emotion.initial_mood,
                "last_update": datetime.now().isoformat(),
                "last_session": datetime.now().isoformat(),
                "mood_history": []
            }

            with open(config.paths.mood_file, "w", encoding="utf-8") as f:
                json.dump(initial_mood_data, f, ensure_ascii=False, indent=2)

            ella_thoughts.system_action("Создан файл настроения", [
                f"Файл: {config.paths.mood_file}",
                f"Начальное настроение: {config.emotion.initial_mood} (нейтрал)"
            ])

        ella_thoughts.end_operation("Инициализация хранилища настроения", "Успешно")
        return True

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка создания хранилища настроения: {str(e)}")
        return False


def load_user_mood():
    """
    Загружает настроение пользователя и применяет временную коррекцию

    Returns:
        dict: данные настроения пользователя
    """
    ella_thoughts.begin_operation("Загрузка настроения пользователя")

    try:
        # Если файла нет, создаем его
        if not config.paths.mood_file.exists():
            ella_thoughts.decision("Файл настроения не найден", "Создаем новый")
            setup_mood_storage()

        # Загружаем данные
        with open(config.paths.mood_file, "r", encoding="utf-8") as f:
            mood_data = json.load(f)

        ella_thoughts.internal_state("Загруженные данные настроения", mood_data)

        # Применяем временную коррекцию
        corrected_mood_data = apply_time_correction(mood_data)

        ella_thoughts.end_operation("Загрузка настроения пользователя",
                                    f"Успешно: {corrected_mood_data['current_mood']}")
        return corrected_mood_data

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка загрузки настроения: {str(e)}")
        # Возвращаем данные по умолчанию при ошибке
        return {
            "current_mood": config.emotion.initial_mood,
            "last_update": datetime.now().isoformat(),
            "last_session": datetime.now().isoformat(),
            "mood_history": []
        }


def apply_time_correction(mood_data):
    """
    Применяет временную коррекцию к настроению

    Args:
        mood_data: данные настроения

    Returns:
        dict: скорректированные данные настроения
    """
    ella_thoughts.begin_operation("Временная коррекция настроения")

    try:
        current_mood = mood_data["current_mood"]
        last_update = datetime.fromisoformat(mood_data["last_update"])
        current_time = datetime.now()

        # Вычисляем разницу в часах
        time_diff = current_time - last_update
        hours_passed = time_diff.total_seconds() / 3600

        ella_thoughts.internal_state("Параметры коррекции", [
            f"Текущее настроение: {current_mood}",
            f"Прошло времени: {hours_passed:.2f} часов",
            f"Последнее обновление: {last_update}"
        ])

        # Применяем коррекцию только если прошло достаточно времени
        if hours_passed > config.nlp.min_correction_interval:
            if current_mood < config.emotion.initial_mood:
                # Двигаемся к нейтралу
                mood_improvement = config.nlp.time_correction_rate * hours_passed
                new_mood = min(config.emotion.initial_mood, current_mood + mood_improvement)
                correction_type = "улучшение"

            elif current_mood > config.emotion.initial_mood:
                # Двигаемся к нейтралу
                mood_decline = config.nlp.time_correction_rate * hours_passed
                new_mood = max(config.emotion.initial_mood, current_mood - mood_decline)
                correction_type = "нормализация"

            else:
                new_mood = current_mood
                correction_type = "без изменений"

            # Добавляем запись в историю если было изменение
            if new_mood != current_mood:
                mood_data["mood_history"].append({
                    "timestamp": datetime.now().isoformat(),
                    "mood": new_mood,
                    "reason": "time_correction",
                    "change": new_mood - current_mood
                })

                mood_data["current_mood"] = new_mood
                mood_data["last_update"] = current_time.isoformat()

                ella_thoughts.decision(
                    f"Применена коррекция: {current_mood} → {new_mood}",
                    f"Тип: {correction_type}, Изменение: {new_mood - current_mood:.1f}"
                )
            else:
                ella_thoughts.decision("Коррекция не требуется", "Настроение уже нейтральное")

        else:
            ella_thoughts.decision("Коррекция не применяется", "Прошло слишком мало времени")

        ella_thoughts.end_operation("Временная коррекция настроения",
                                    f"Новое настроение: {mood_data['current_mood']}")
        return mood_data

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка временной коррекции: {str(e)}")
        return mood_data


def calculate_mood_from_text(text):
    """
    Анализирует текст и вычисляет изменение настроения с учетом всех фраз

    Args:
        text: анализируемый текст

    Returns:
        tuple: (total_change, found_emotions)
    """
    ella_thoughts.begin_operation("Анализ текста на эмоции")

    try:
        if not text or not text.strip():
            ella_thoughts.decision("Пустой текст", "Нет данных для анализа")
            ella_thoughts.end_operation("Анализ текста на эмоции", "Пустой ввод")
            return 0, []

        # Нормализуем текст
        normalized_text = nlp_processor.normalize_text(text)
        tokens = nlp_processor.tokenize(normalized_text)

        ella_thoughts.nlp_analysis("Токенизация текста", f"Найдено {len(tokens)} слов", tokens)

        from scripts.words import EMOTION_WEIGHTS, get_emotion_weight

        total_change = 0
        found_emotions = []
        used_indices = set()

        # Сначала ищем фразы из 3 слов
        if len(tokens) >= 3:
            for i in range(len(tokens) - 2):
                trigram = tokens[i] + " " + tokens[i + 1] + " " + tokens[i + 2]
                weight = EMOTION_WEIGHTS.get(trigram, 0)
                if weight != 0 and i not in used_indices and (i + 1) not in used_indices and (
                        i + 2) not in used_indices:
                    total_change += weight
                    found_emotions.append({
                        "word": trigram,
                        "weight": weight
                    })
                    used_indices.add(i)
                    used_indices.add(i + 1)
                    used_indices.add(i + 2)
                    ella_thoughts.nlp_analysis("Найдена фраза из 3 слов",
                                               f"Фраза: '{trigram}', вес: {weight}")

        # Затем ищем фразы из 2 слов
        if len(tokens) >= 2:
            for i in range(len(tokens) - 1):
                if i not in used_indices and (i + 1) not in used_indices:
                    bigram = tokens[i] + " " + tokens[i + 1]
                    weight = EMOTION_WEIGHTS.get(bigram, 0)
                    if weight != 0:
                        total_change += weight
                        found_emotions.append({
                            "word": bigram,
                            "weight": weight
                        })
                        used_indices.add(i)
                        used_indices.add(i + 1)
                        ella_thoughts.nlp_analysis("Найдена фраза из 2 слов",
                                                   f"Фраза: '{bigram}', вес: {weight}")

        # Затем ищем отдельные слова
        for i, token in enumerate(tokens):
            if i not in used_indices:
                weight = get_emotion_weight(token)
                if weight != 0:
                    found_emotions.append({
                        "word": token,
                        "weight": weight
                    })
                    total_change += weight
                    used_indices.add(i)

        # Применяем ограничение изменения настроения
        if total_change > config.nlp.mood_change_limit:
            ella_thoughts.decision("Ограничение изменения",
                                   f"Максимум +{config.nlp.mood_change_limit} за сообщение")
            total_change = config.nlp.mood_change_limit
        elif total_change < -config.nlp.mood_change_limit:
            ella_thoughts.decision("Ограничение изменения",
                                   f"Минимум -{config.nlp.mood_change_limit} за сообщение")
            total_change = -config.nlp.mood_change_limit

        # Ограничиваем общий диапазон настроения
        ella_thoughts.nlp_analysis(
            "Итоговый анализ эмоций",
            f"Общее изменение: {total_change}",
            [f"{emotion['word']}: {emotion['weight']}" for emotion in found_emotions] if found_emotions else None
        )

        ella_thoughts.end_operation("Анализ текста на эмоции", f"Изменение: {total_change}")
        return total_change, found_emotions

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка анализа текста: {str(e)}")
        return 0, []


def save_user_mood(mood_data, change_reason="text_analysis", trigger_words=None):
    """
    Сохраняет настроение пользователя

    Args:
        mood_data: данные настроения
        change_reason: причина изменения
        trigger_words: слова вызвавшие изменение

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Сохранение настроения пользователя")

    try:
        # Обновляем временные метки
        current_time = datetime.now()
        mood_data["last_update"] = current_time.isoformat()
        mood_data["last_session"] = current_time.isoformat()

        # Ограничиваем диапазон настроения
        mood_data["current_mood"] = max(config.emotion.min_mood,
                                        min(config.emotion.max_mood, mood_data["current_mood"]))

        # Добавляем запись в историю если было изменение
        if change_reason != "no_change":
            history_entry = {
                "timestamp": current_time.isoformat(),
                "mood": mood_data["current_mood"],
                "reason": change_reason
            }

            if trigger_words:
                history_entry["trigger_words"] = trigger_words

            mood_data["mood_history"].append(history_entry)

        # Сохраняем в файл
        with open(config.paths.mood_file, "w", encoding="utf-8") as f:
            json.dump(mood_data, f, ensure_ascii=False, indent=2)

        ella_thoughts.system_action("Настроение сохранено", [
            f"Текущее настроение: {mood_data['current_mood']}",
            f"Причина: {change_reason}",
            f"Триггеры: {trigger_words if trigger_words else 'нет'}"
        ])

        ella_thoughts.end_operation("Сохранение настроения пользователя", "Успешно")
        return True

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка сохранения настроения: {str(e)}")
        return False