# ==================== core/security.py ====================
import json
import sys
import re
from datetime import datetime, timedelta
from typing import Tuple, Optional

from config import config
from core.logger import ella_thoughts
from core.interface import text, input123, clear_screen
from core.offense_detector import find_scrambled_offense
from scripts.offers import (
    first_offense_warning, second_offense_warning,
    third_offense_question, apology_accepted_temp_ban,
    apology_declined_permanent_ban, permanent_ban_message,
    temp_ban_message, you_deleted_ban_file_message
)

def _load_ban_status() -> dict:
    default = {
        "offense_count": 0,
        "permanent_ban": False,
        "temp_ban_until": None,
        "last_offense_time": None,
        "last_bad_word": None,
        "apology_asked_for_this_ban": False
    }
    if not config.paths.ban_file.exists():
        return default.copy()
    try:
        with open(config.paths.ban_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for k, v in default.items():
            if k not in data:
                data[k] = v
        return data
    except:
        return default.copy()

def _save_ban_status(data: dict) -> bool:
    try:
        config.paths.log_dir.mkdir(parents=True, exist_ok=True)
        with open(config.paths.ban_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка сохранения ban_status: {e}")
        return False

def _update_offense_decay(data: dict) -> dict:
    if data["permanent_ban"] or data.get("temp_ban_until"):
        return data
    last_time = data.get("last_offense_time")
    if not last_time:
        return data
    try:
        last = datetime.fromisoformat(last_time)
        now = datetime.now()
        hours_passed = int((now - last).total_seconds() / 3600)
        if hours_passed > 0:
            decay = hours_passed // config.security.offense_decay_interval_hours
            if decay > 0:
                new_count = max(0, data["offense_count"] - decay)
                if new_count != data["offense_count"]:
                    ella_thoughts.decision(f"Счётчик оскорблений уменьшен: {data['offense_count']} → {new_count}")
                    data["offense_count"] = new_count
                    if new_count == 0:
                        data["last_offense_time"] = None
        return data
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка decay оскорблений: {e}")
        return data

def _create_ban_marker():
    marker = config.paths.base_dir / config.security.ban_marker_filename
    if not marker.exists():
        try:
            marker.touch()
            ella_thoughts.system_action("Создан маркер бана")
        except Exception as e:
            ella_thoughts.error_occurred(f"Не удалось создать маркер: {e}")

def _check_marker_and_file_integrity() -> bool:
    marker = config.paths.base_dir / config.security.ban_marker_filename
    if marker.exists() and not config.paths.ban_file.exists():
        ella_thoughts.decision("Обнаружено удаление ban_status.json при существующем маркере")
        text(you_deleted_ban_file_message())
        data = {
            "offense_count": config.security.max_offenses_before_ban,
            "permanent_ban": True,
            "temp_ban_until": None,
            "last_offense_time": datetime.now().isoformat(),
            "last_bad_word": "unknown (file deleted)",
            "apology_asked_for_this_ban": False
        }
        _save_ban_status(data)
        input123("Нажмите ENTER...")
        return True
    return False

def check_ban_status() -> Tuple[bool, str]:
    if not config.security.enable_ban_system:
        return False, "no_ban"

    if _check_marker_and_file_integrity():
        return True, "permanent"

    data = _load_ban_status()
    data = _update_offense_decay(data)
    _save_ban_status(data)

    if data.get("permanent_ban"):
        return True, "permanent"

    temp_until = data.get("temp_ban_until")
    if temp_until:
        try:
            until = datetime.fromisoformat(temp_until)
            if datetime.now() < until:
                hours_left = int((until - datetime.now()).total_seconds() / 3600) + 1
                return True, f"temp_{hours_left}"
            else:
                ella_thoughts.system_action("Временный бан истёк, сбрасываем счётчик")
                data["offense_count"] = 0
                data["temp_ban_until"] = None
                data["last_offense_time"] = None
                data["apology_asked_for_this_ban"] = False
                _save_ban_status(data)
                return False, "no_ban"
        except Exception:
            pass
    return False, "no_ban"

def process_offense(bad_text: str) -> bool:
    ella_thoughts.begin_operation("Обработка оскорбления")
    if not config.security.enable_ban_system:
        ella_thoughts.decision("Система бана отключена, игнорируем")
        return True

    data = _load_ban_status()
    data = _update_offense_decay(data)

    bad_word = find_scrambled_offense(bad_text) or bad_text[:30]
    data["last_bad_word"] = bad_word
    data["last_offense_time"] = datetime.now().isoformat()

    data["offense_count"] += 1
    ella_thoughts.internal_state("Счётчик оскорблений", data["offense_count"])

    if data["offense_count"] >= config.security.max_offenses_before_ban and not data.get("apology_asked_for_this_ban"):
        data["apology_asked_for_this_ban"] = True
        _save_ban_status(data)
        _ask_apology_and_ban(bad_text)
        return False
    else:
        _show_warning(data["offense_count"])
        _save_ban_status(data)
        if data["offense_count"] == 1:
            _create_ban_marker()
        return True

def _show_warning(offense_count: int):
    clear_screen()
    if offense_count == 1:
        msg = first_offense_warning()
    elif offense_count == 2:
        msg = second_offense_warning()
    else:
        msg = "Пожалуйста, давай говорить вежливо. 😊"
    text(msg)
    input123()
    clear_screen()

def _ask_apology_and_ban(bad_text: str):
    clear_screen()
    question = third_offense_question()
    text(question)
    answer = input123().strip().lower()

    apology_words = ["извини", "прости", "sorry", "извините", "прошу прощения", "виноват", "не хотел"]
    is_apology = any(word in answer for word in apology_words)

    if is_apology:
        data = _load_ban_status()
        until = datetime.now() + timedelta(hours=config.security.temp_ban_duration_hours)
        data["permanent_ban"] = False
        data["temp_ban_until"] = until.isoformat()
        data["offense_count"] = 0
        data["apology_asked_for_this_ban"] = False
        _save_ban_status(data)
        text(apology_accepted_temp_ban())
    else:
        data = _load_ban_status()
        data["permanent_ban"] = True
        data["temp_ban_until"] = None
        data["offense_count"] = config.security.max_offenses_before_ban
        data["apology_asked_for_this_ban"] = False
        _save_ban_status(data)
        text(apology_declined_permanent_ban())

    input123("Нажмите ENTER...")
    sys.exit()

def show_ban_message_on_startup(ban_reason: str):
    if ban_reason == "permanent":
        text(permanent_ban_message())
    elif ban_reason.startswith("temp_"):
        try:
            hours = int(ban_reason.split("_")[1])
            text(temp_ban_message(hours))
        except:
            text("Мы слишком много ссорились. Давай отдохнём.")
    else:
        return
    input123()
    sys.exit()

def handle_user_agreement(is_offense, is_agreed, is_denied, user_response=""):
    """
    Обрабатывает только согласие или отказ.
    Оскорбления больше не обрабатываются здесь (см. основной цикл Ella.py).
    """
    if is_agreed:
        clear_screen()
        return True
    elif is_denied:
        from scripts.offers import Okay_no
        clear_screen()
        text(Okay_no())
        input123("Нажмите ENTER чтобы выйти...")
        sys.exit()
    else:
        return False

def save_ban_status(data: dict) -> bool:
    return _save_ban_status(data)