# ==================== core/storage.py ====================
import json
import os
from datetime import datetime

from config import config
from core.logger import ella_thoughts


def setup_user_data_storage():
    """
    Создает папку data_user для хранения пользовательских данных

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Инициализация хранилища данных пользователя")

    try:
        config.paths.data_dir.mkdir(parents=True, exist_ok=True)
        ella_thoughts.system_action("Папка data_user создана", [f"Путь: {config.paths.data_dir}"])
        ella_thoughts.end_operation("Инициализация хранилища данных пользователя", "Успешно")
        return True
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка создания папки data_user: {str(e)}")
        return False


def save_user_name(user_name):
    """
    Сохраняет имя пользователя в файл

    Args:
        user_name: имя пользователя для сохранения

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Сохранение имени пользователя")

    try:
        # Создаем директорию если не существует
        config.paths.data_dir.mkdir(parents=True, exist_ok=True)

        # Загружаем существующие данные или создаем новые
        if config.paths.user_data_file.exists():
            try:
                with open(config.paths.user_data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except json.JSONDecodeError:
                data = {}
        else:
            data = {}

        # Обновляем данные
        data["user_name"] = user_name.strip()
        data["last_updated"] = datetime.now().isoformat()

        # Сохраняем в файл
        with open(config.paths.user_data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        ella_thoughts.system_action("Имя пользователя сохранено", [
            f"Имя: {user_name}",
            f"Файл: {config.paths.user_data_file}"
        ])
        ella_thoughts.end_operation("Сохранение имени пользователя", "Успешно")
        return True

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка сохранения имени пользователя: {str(e)}")
        return False


def load_user_name():
    """
    Загружает имя пользователя из файла

    Returns:
        str: имя пользователя или None если не найдено
    """
    ella_thoughts.begin_operation("Загрузка имени пользователя")

    try:
        if config.paths.user_data_file.exists():
            with open(config.paths.user_data_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            user_name = data.get("user_name")
            ella_thoughts.system_action("Имя пользователя загружено", [
                f"Имя: {user_name}",
                f"Файл: {config.paths.user_data_file}"
            ])
            ella_thoughts.end_operation("Загрузка имени пользователя", f"Успешно: {user_name}")
            return user_name

        ella_thoughts.decision("Файл с именем пользователя не найден", "Возвращаем None")
        ella_thoughts.end_operation("Загрузка имени пользователя", "Не найдено")
        return None

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка загрузки имени пользователя: {str(e)}")
        return None


def setup_unrecognized_storage():
    """
    Создает хранилище для непонятных фраз

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Инициализация хранилища непонятных фраз")

    try:
        config.paths.other_dir.mkdir(parents=True, exist_ok=True)
        config.paths.unrecognized_file.touch(exist_ok=True)
        ella_thoughts.system_action("Хранилище непонятных фраз создано", [
            f"Файл: {config.paths.unrecognized_file}"
        ])
        ella_thoughts.end_operation("Инициализация хранилища непонятных фраз", "Успешно")
        return True
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка создания хранилища непонятных фраз: {str(e)}")
        return False


def save_unrecognized_phrase(phrase):
    """
    Сохраняет непонятную фразу в файл

    Args:
        phrase: фраза для сохранения

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Сохранение непонятной фразы")

    try:
        if not phrase or not phrase.strip():
            ella_thoughts.decision("Пустая фраза", "Не сохраняем")
            ella_thoughts.end_operation("Сохранение непонятной фразы", "Пустая фраза")
            return False

        # Подготавливаем структуру данных
        data = {"непонятные_фразы": []}

        # Загружаем существующие данные если файл есть
        if config.paths.unrecognized_file.exists():
            try:
                with open(config.paths.unrecognized_file, "r", encoding="utf-8") as f:
                    existing_data = json.load(f)
                    if isinstance(existing_data.get("непонятные_фразы"), list):
                        data["непонятные_фразы"] = existing_data["непонятные_фразы"]
            except (json.JSONDecodeError, KeyError):
                pass

        # Добавляем новую фразу если ее еще нет
        clean_phrase = phrase.strip()
        if clean_phrase not in data["непонятные_фразы"]:
            data["непонятные_фразы"].append(clean_phrase)

            # Сохраняем обновленные данные
            with open(config.paths.unrecognized_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            ella_thoughts.system_action("Непонятная фраза сохранена", [
                f"Фраза: '{clean_phrase}'",
                f"Всего фраз: {len(data['непонятные_фразы'])}",
                f"Файл: {config.paths.unrecognized_file}"
            ])
            ella_thoughts.end_operation("Сохранение непонятной фразы", "Успешно")
            return True
        else:
            ella_thoughts.decision("Фраза уже существует", "Не сохраняем дубликат")
            ella_thoughts.end_operation("Сохранение непонятной фразы", "Дубликат")
            return False

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка сохранения непонятной фразы: {str(e)}")
        return False


def setup_logging_system():
    """
    Создает систему логирования (файлы логов)

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Инициализация системы логирования")

    try:
        # Создаем директории
        config.paths.log_dir.mkdir(parents=True, exist_ok=True)

        # Создаем основные файлы логов
        config.paths.log_file.touch(exist_ok=True)
        config.paths.thought_log_file.touch(exist_ok=True)

        # Инициализируем лог мыслей если он пустой
        if config.paths.thought_log_file.stat().st_size == 0:
            with open(config.paths.thought_log_file, "w", encoding="utf-8") as f:
                f.write("=== ЛОГ МЫСЛЕЙ ЭЛЛЫ ===\n")
                f.write(f"Создан: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")

        ella_thoughts.system_action("Система логирования инициализирована", [
            f"Основной лог: {config.paths.log_file}",
            f"Лог мыслей: {config.paths.thought_log_file}"
        ])
        ella_thoughts.end_operation("Инициализация системы логирования", "Успешно")
        return True

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка создания системы логирования: {str(e)}")
        return False


def get_unrecognized_phrases():
    """
    Загружает список непонятных фраз из файла

    Returns:
        list: список непонятных фраз
    """
    ella_thoughts.begin_operation("Загрузка непонятных фраз")

    try:
        if not config.paths.unrecognized_file.exists():
            ella_thoughts.decision("Файл непонятных фраз не найден", "Возвращаем пустой список")
            return []

        with open(config.paths.unrecognized_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        phrases = data.get("непонятные_фразы", [])
        ella_thoughts.system_action("Непонятные фразы загружены", [
            f"Количество фраз: {len(phrases)}",
            f"Файл: {config.paths.unrecognized_file}"
        ])
        ella_thoughts.end_operation("Загрузка непонятных фраз", f"Успешно: {len(phrases)} фраз")
        return phrases

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка загрузки непонятных фраз: {str(e)}")
        return []


def clear_unrecognized_phrases():
    """
    Очищает список непонятных фраз

    Returns:
        bool: True если успешно, False в случае ошибки
    """
    ella_thoughts.begin_operation("Очистка непонятных фраз")

    try:
        data = {"непонятные_фразы": []}
        with open(config.paths.unrecognized_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        ella_thoughts.system_action("Непонятные фразы очищены", [
            f"Файл: {config.paths.unrecognized_file}"
        ])
        ella_thoughts.end_operation("Очистка непонятных фраз", "Успешно")
        return True

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка очистки непонятных фраз: {str(e)}")
        return False


def get_storage_stats():
    """
    Возвращает статистику по хранилищу данных

    Returns:
        dict: статистика хранилища
    """
    ella_thoughts.begin_operation("Получение статистики хранилища")

    try:
        stats = {
            "user_data": {
                "exists": config.paths.user_data_file.exists(),
                "size": config.paths.user_data_file.stat().st_size if config.paths.user_data_file.exists() else 0
            },
            "mood_data": {
                "exists": config.paths.mood_file.exists(),
                "size": config.paths.mood_file.stat().st_size if config.paths.mood_file.exists() else 0
            },
            "unrecognized_phrases": {
                "exists": config.paths.unrecognized_file.exists(),
                "count": len(get_unrecognized_phrases()) if config.paths.unrecognized_file.exists() else 0
            },
            "log_files": {
                "main_log_size": config.paths.log_file.stat().st_size if config.paths.log_file.exists() else 0,
                "thought_log_size": config.paths.thought_log_file.stat().st_size if config.paths.thought_log_file.exists() else 0
            }
        }

        ella_thoughts.system_action("Статистика хранилища получена", [
            f"Файл пользователя: {stats['user_data']['size']} байт",
            f"Файл настроения: {stats['mood_data']['size']} байт",
            f"Непонятных фраз: {stats['unrecognized_phrases']['count']}",
            f"Лог мыслей: {stats['log_files']['thought_log_size']} байт"
        ])
        ella_thoughts.end_operation("Получение статистики хранилища", "Успешно")
        return stats

    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка получения статистики хранилища: {str(e)}")
        return {}