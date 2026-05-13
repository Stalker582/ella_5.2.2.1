# ==================== Ella.py ====================
import os
import sys
import shutil
import filecmp
from pathlib import Path
from typing import Tuple


# ========== 1. АВТОНОМНОЕ ВОССТАНОВЛЕНИЕ (БЕЗ ВЫВОДА СООБЩЕНИЙ) ==========

def _get_base_dir() -> Path:
    import platform
    if platform.system() == "Windows":
        return Path.home() / "Documents" / "Ella"
    else:
        return Path.home() / ".ella"


def _get_reserve_dir() -> Path:
    return _get_base_dir() / "Reserve_ella"


def _get_project_root() -> Path:
    return Path(__file__).resolve().parent


_BACKUP_ITEMS = {
    "root_files": ["Ella.py", "config.py", "Version.txt"],
    "directories": ["scripts", "core"]
}
_NEVER_OVERWRITE = ["config.py"]


def _is_backup_valid() -> bool:
    reserve_dir = _get_reserve_dir()
    if not reserve_dir.exists():
        return False
    root = _get_project_root()
    for name in _BACKUP_ITEMS["root_files"]:
        if (reserve_dir / name).exists():
            return True
    for dir_name in _BACKUP_ITEMS["directories"]:
        if (reserve_dir / dir_name).exists():
            return True
    return False


def _create_backup() -> bool:
    reserve_dir = _get_reserve_dir()
    root = _get_project_root()
    try:
        if reserve_dir.exists():
            shutil.rmtree(reserve_dir)
        reserve_dir.mkdir(parents=True, exist_ok=True)
        for name in _BACKUP_ITEMS["root_files"]:
            src = root / name
            if src.exists():
                shutil.copy2(src, reserve_dir / name)
        for dir_name in _BACKUP_ITEMS["directories"]:
            src_dir = root / dir_name
            if not src_dir.exists():
                continue
            dst_dir = reserve_dir / dir_name
            dst_dir.mkdir(exist_ok=True)
            for py_file in src_dir.glob("*.py"):
                if "__pycache__" in str(py_file):
                    continue
                shutil.copy2(py_file, dst_dir / py_file.name)
        return True
    except Exception:
        return False


def _compare_files(f1: Path, f2: Path) -> bool:
    if not f1.exists() or not f2.exists():
        return False
    try:
        return filecmp.cmp(f1, f2, shallow=False)
    except Exception:
        return False


def _restore_missing_files() -> list:
    restored = []
    reserve_dir = _get_reserve_dir()
    root = _get_project_root()
    if not reserve_dir.exists():
        return restored
    for f in reserve_dir.rglob("*"):
        if f.is_dir():
            continue
        rel = f.relative_to(reserve_dir)
        orig = root / rel
        if orig.exists():
            continue
        try:
            orig.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, orig)
            restored.append(str(rel))
        except Exception:
            pass
    return restored


def _check_and_restore() -> Tuple[bool, str]:
    reserve_dir = _get_reserve_dir()
    root = _get_project_root()

    if not _is_backup_valid():
        ok = _create_backup()
        return (ok, "created") if ok else (False, "error")

    restored_missing = _restore_missing_files()

    original_files = []
    for name in _BACKUP_ITEMS["root_files"]:
        p = root / name
        if p.exists():
            original_files.append(p)
    for dir_name in _BACKUP_ITEMS["directories"]:
        dir_path = root / dir_name
        if dir_path.exists():
            for py_file in dir_path.glob("*.py"):
                if "__pycache__" not in str(py_file):
                    original_files.append(py_file)

    restored_changed = 0
    for orig in original_files:
        rel = orig.relative_to(root)
        backup = reserve_dir / rel
        if not backup.exists():
            continue
        if not _compare_files(orig, backup):
            if rel.name in _NEVER_OVERWRITE:
                continue
            shutil.copy2(backup, orig)
            restored_changed += 1

    all_original_py = []
    for dir_name in _BACKUP_ITEMS["directories"]:
        dir_path = root / dir_name
        if dir_path.exists():
            all_original_py.extend(dir_path.glob("*.py"))
    for root_file in _BACKUP_ITEMS["root_files"]:
        p = root / root_file
        if p.exists() and p.suffix == ".py":
            all_original_py.append(p)

    extra = []
    for orig_py in all_original_py:
        rel = orig_py.relative_to(root)
        backup_py = reserve_dir / rel
        if not backup_py.exists():
            extra.append(orig_py)
    for f in extra:
        try:
            f.unlink()
        except Exception:
            pass

    if restored_missing or restored_changed or extra:
        return True, "restored"
    else:
        return True, "ok"


# Тихое выполнение восстановления (без вывода сообщений)
if "--restored" not in sys.argv:
    _check_and_restore()
    if "--restored" not in sys.argv:
        args = sys.argv + ["--restored"]
        os.execv(sys.executable, [sys.executable] + args)

# ========== 2. ОСНОВНАЯ ЧАСТЬ (ИМПОРТЫ И ЛОГИКА) ==========
import sys
import traceback
from datetime import datetime

from config import config
from core import (
    LoadingScreen, text, setup_logging_system, clear_screen,
    nachalokonets, handle_user_agreement, input123, check_ban_status,
    save_unrecognized_phrase, setup_unrecognized_storage,
    analyze_text_sentiment, setup_user_data_storage, save_user_name,
    load_user_name, validate_name, ella_thoughts, setup_mood_storage,
    load_user_mood, calculate_mood_from_text, save_user_mood,
    show_ban_message_on_startup, process_offense
)
from scripts.offers import (
    generate_greeting, ask_name, ask_to_meet, Whatdidhesay, i, I_bot, ellla,
    respond_naturally, continue_conversation, acknowledge_response, pause_message,
    transition_to_user, name_too_short, name_too_long, name_invalid_chars,
    name_random_text, name_not_recognized, name_offensive
)
from scripts.words import offense, agreement_words, negative_words
from core.memory_system import user_memory


def update_user_mood(user_mood_data, user_response):
    ella_thoughts.begin_operation("Обновление настроения пользователя")
    try:
        mood_change, emotion_words = calculate_mood_from_text(user_response)
        if mood_change != 0:
            old_mood = user_mood_data["current_mood"]
            new_mood = old_mood + mood_change
            new_mood = max(config.emotion.min_mood, min(config.emotion.max_mood, new_mood))
            user_mood_data["current_mood"] = new_mood
            triggers = [emotion["word"] for emotion in emotion_words] if emotion_words else None
            save_user_mood(user_mood_data, "text_analysis", triggers)
            ella_thoughts.decision(
                f"Настроение обновлено: {old_mood} → {new_mood}",
                f"Изменение: {mood_change}, Триггеры: {triggers}"
            )
        else:
            ella_thoughts.decision("Настроение не изменилось", "Нет эмоциональных слов в тексте")
        user_memory.record_conversation(user_response, "обновление_настроения", mood_change)
        ella_thoughts.end_operation("Обновление настроения пользователя",
                                    f"Текущее настроение: {user_mood_data['current_mood']}")
        return user_mood_data
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка обновления настроения: {str(e)}")
        return user_mood_data


def get_valid_name(user_mood_data):
    ella_thoughts.begin_operation("Получение и валидация имени")
    try:
        attempt_count = 0
        while True:
            attempt_count += 1
            ella_thoughts.internal_state("Попытка валидации", attempt_count)
            text(ask_name())
            name = input123().strip()
            user_mood_data = update_user_mood(user_mood_data, name)
            ella_thoughts.user_input(f"Введенное имя: '{name}'")
            if not name:
                ella_thoughts.decision("Пустое имя", "Пользователь не ввел имя")
                ella_thoughts.response_generation("Ошибка валидации", "Пожалуйста, введите свое имя!")
                text("Пожалуйста, введите свое имя! 😊")
                continue
            normalized_name = name.title()
            ella_thoughts.system_action("Нормализация имени",
                                        [f"Исходное: '{name}'", f"Нормализованное: '{normalized_name}'"])
            is_valid, reason = validate_name(normalized_name)
            ella_thoughts.decision("Результат валидации", f"Валидность: {is_valid}, Причина: {reason}")
            if is_valid:
                user_memory.remember_user_name(normalized_name)
                ella_thoughts.response_generation("Успешная валидации", f"Имя '{normalized_name}' принято")
                ella_thoughts.end_operation("Получение и валидация имени", f"Успех: {normalized_name}")
                return normalized_name
            else:
                error_responses = {
                    "слишком короткое": name_too_short,
                    "слишком длинное": name_too_long,
                    "содержит недопустимые символы": name_invalid_chars,
                    "похоже на случайный текст": name_random_text,
                    "не похоже на реальное имя": name_not_recognized,
                    "содержит недопустимые слова": name_offensive
                }
                response_function = error_responses.get(reason, lambda: "Что-то пошло не так. Попробуй еще раз! 😊")
                response_text = response_function()
                ella_thoughts.response_generation("Ошибка валидации", response_text, [f"Тип ошибки: {reason}"])
                text(response_text)
                input123("Нажмите Enter, чтобы попробовать снова...")
                clear_screen()
    except Exception as e:
        ella_thoughts.error_occurred(
            f"Ошибка в функции get_valid_name: {str(e)}",
            f"Попытка: {attempt_count}, Имя: {name if 'name' in locals() else 'неизвестно'}"
        )
        raise


def test_thought_logging():
    print("🧪 Тестирование системы логирования мыслей Эллы...")
    ella_thoughts.begin_operation("Тестовый запуск")
    ella_thoughts.system_action("Тестовая операция", ["Параметр 1", "Параметр 2"])
    ella_thoughts.decision("Тестовое решение", "Это тестовая запись")
    ella_thoughts.end_operation("Тестовый запуск", "Успешно")
    thought_log_path = config.paths.thought_log_file
    if thought_log_path.exists():
        print(f"✅ Файл лога мыслей создан: {thought_log_path}")
        with open(thought_log_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if len(lines) > 5:
                print("✅ Записи успешно добавляются в лог")
                print("📝 Последние записи:")
                for line in lines[-3:]:
                    print(f"   {line.strip()}")
            else:
                print("❌ В файле недостаточно записей")
    else:
        print(f"❌ Файл лога мыслей не создан по пути: {thought_log_path}")


def log_error(error_type, error_message, traceback_info=""):
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(config.paths.log_file, "a", encoding="utf-8") as f:
            f.write(f"\n{'=' * 50}\n")
            f.write(f"{timestamp} SYSTEM | ТИП ОШИБКИ: {error_type}\n")
            f.write(f"{timestamp} SYSTEM | СООБЩЕНИЕ: {error_message}\n")
            if traceback_info:
                f.write(f"{timestamp} SYSTEM | TRACEBACK:\n{traceback_info}\n")
            f.write(f"{'=' * 50}\n")
    except Exception as log_exception:
        print(f"КРИТИЧЕСКАЯ ОШИБКА ЛОГИРОВАНИЯ: {log_exception}")


if __name__ == "__main__":
    try:
        ella_thoughts.begin_operation("Запуск программы Элла")
        setup_user_data_storage()
        setup_logging_system()
        setup_unrecognized_storage()
        ella_thoughts.system_action("Системные папки инициализированы")
        setup_mood_storage()
        user_mood_data = load_user_mood()
        ella_thoughts.end_operation("Инициализация системы настроения", f"Настроение: {user_mood_data['current_mood']}")

        # Проверка статуса бана
        ban_active, ban_reason = check_ban_status()
        if ban_active:
            show_ban_message_on_startup(ban_reason)

        loading_screen = LoadingScreen()
        loading_screen.show()
        ella_thoughts.system_action("Экран загрузки показан")

        # Запись системных сообщений (без лишних пустых строк)
        nachalokonets("!!!СТАРТ ДИАЛОГА!!!")
        ella_thoughts.system_action("Системные сообщения записаны")

        ella_thoughts.end_operation("Запуск программы Элла", "Успешно")

        # Фаза приветствия
        ella_thoughts.begin_operation("Фаза приветствия")
        text(generate_greeting())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        ella_thoughts.end_operation("Фаза приветствия", "Завершено")

        # Предложение знакомства (исправленный блок)
        ella_thoughts.begin_operation("Предложение знакомства")
        MAX_ATTEMPTS = config.dialogue.max_unrecognized_attempts
        attempts = 0

        # Подготавливаем списки один раз
        offense_list = [w for category in offense.values() for w in category]
        agreement_list = [w for category in agreement_words.values() for w in category]
        negative_list = [w for category in negative_words.values() for w in category]

        while True:
            text(ask_to_meet())
            user_response = input123()
            user_mood_data = update_user_mood(user_mood_data, user_response)

            is_offense, is_agreed, is_denied = analyze_text_sentiment(
                user_response, offense_list, agreement_list, negative_list
            )

            # Если ответ не распознан
            if not any([is_offense, is_agreed, is_denied]):
                save_unrecognized_phrase(user_response)
                attempts += 1
                if attempts >= MAX_ATTEMPTS:
                    clear_screen()
                    text("Кажется, мы не можем понять друг друга. Давай попробуем в другой раз! 👋")
                    input123("Нажмите ENTER чтобы выйти...")
                    sys.exit()
                else:
                    clear_screen()
                    text(Whatdidhesay())
                    input123("Нажмите ENTER, чтобы продолжить...")
                    clear_screen()
                    continue

            # Если оскорбление – обрабатываем и повторяем вопрос
            if is_offense:
                process_offense(user_response)  # показывает предупреждение, ждёт Enter, очищает экран
                # После предупреждения возвращаемся к началу цикла (повторяем тот же вопрос)
                continue

            # Если согласие – выходим из цикла и идём дальше
            if is_agreed:
                handle_user_agreement(is_offense, is_agreed, is_denied, user_response)
                break

            # Если отказ – выходим из программы
            if is_denied:
                handle_user_agreement(is_offense, is_agreed, is_denied, user_response)
                # handle_user_agreement уже вызовет sys.exit() при отказе
                sys.exit()

        ella_thoughts.end_operation("Предложение знакомства", "Пользователь согласился")

        # Фаза знакомства
        ella_thoughts.begin_operation("Фаза знакомства")
        text(i())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        text(I_bot())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        text(ellla())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        text(pause_message())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        text(transition_to_user())
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        ella_thoughts.end_operation("Фаза знакомства", "Завершено")

        # Получение имени
        ella_thoughts.begin_operation("Получение имени пользователя")
        user_name = get_valid_name(user_mood_data)
        save_user_name(user_name)
        clear_screen()
        ella_thoughts.end_operation("Получение имени пользователя", f"Имя сохранено: {user_name}")

        # Завершение
        ella_thoughts.begin_operation("Завершение знакомства")
        text(f"Приятно познакомиться, {user_name}!")
        user_response = input123()
        user_mood_data = update_user_mood(user_mood_data, user_response)
        clear_screen()
        user_response = input123("Далее в разработке...")
        user_mood_data = update_user_mood(user_mood_data, user_response)
        ella_thoughts.end_operation("Завершение знакомства", "Программа завершена")

    except KeyboardInterrupt:
        clear_screen()
        ella_thoughts.error_occurred("Программа прервана пользователем (Ctrl+C)")
        log_error("USER_INTERRUPT", "Программа прервана пользователем (Ctrl+C)")
        sys.exit()
    except SystemExit:
        ella_thoughts.system_action("Программа завершена через sys.exit()")
        log_error("SYSTEM_EXIT", "Программа завершена через sys.exit()")
        raise
    except Exception as e:
        clear_screen()
        error_type = type(e).__name__
        error_msg = f"Непредвиденная ошибка: {str(e)}"
        traceback_info = traceback.format_exc()
        ella_thoughts.error_occurred(error_msg, traceback_info)
        log_error(error_type, error_msg, traceback_info)
        text("Произошла непредвиденная ошибка. Попробуйте запустить программу позже.")
        text("Информация об ошибке была записана в лог для разработчиков.")
        input123("Нажмите ENTER чтобы выйти...")
        sys.exit(1)