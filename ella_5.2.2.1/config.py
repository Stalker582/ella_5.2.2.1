# ==================== config.py ====================
# Полностью локализованный GUI-редактор настроек Ella (с надёжным переключением языка)
import os
import platform
import sys
import json
from pathlib import Path
from dataclasses import dataclass, asdict, fields, is_dataclass
from typing import Dict, List, Any, Tuple

# ---------- КОНФИГУРАЦИОННЫЕ КЛАССЫ ----------
@dataclass
class PathsConfig:
    base_dir: Path = Path.home() / "Documents" / "Ella"
    log_dir: Path = base_dir / "recent actions"
    data_dir: Path = base_dir / "data_user"
    other_dir: Path = base_dir / "other"

    @property
    def log_file(self) -> Path: return self.log_dir / "log.txt"
    @property
    def thought_log_file(self) -> Path: return self.log_dir / "log_ella_thoughts.txt"
    @property
    def ban_file(self) -> Path: return self.log_dir / "ban_status.json"
    @property
    def unrecognized_file(self) -> Path: return self.other_dir / "unrecognized_phrases.txt"
    @property
    def user_data_file(self) -> Path: return self.data_dir / "user_data.json"
    @property
    def mood_file(self) -> Path: return self.data_dir / "user_mood.json"
    @property
    def reserve_dir(self) -> Path: return self.base_dir / "Reserve_ella"


@dataclass
class BotConfig:
    name: str = "Элла"
    version: str = "Beta:5.2.2.0"
    typing_delay: Tuple[float, float] = (0.03, 0.05)
    max_attempts: int = 3
    loading_duration: int = 3


@dataclass
class NLPConfig:
    similarity_threshold: float = 0.8
    mood_change_limit: int = 30
    time_correction_rate: float = 20.0
    min_correction_interval: float = 0.1


@dataclass
class ValidationConfig:
    min_name_length: int = 2
    max_name_length: int = 30
    name_regex: str = r'^[a-zA-Zа-яА-ЯёЁ\- ]+$'
    max_validation_attempts: int = 3


@dataclass
class UIElements:
    progress_bar_width: int = 30
    loading_phases: List[str] = None
    def __post_init__(self):
        if self.loading_phases is None:
            self.loading_phases = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']


@dataclass
class SecurityConfig:
    check_recent_lines: int = 5000
    enable_ban_system: bool = True
    enable_content_validation: bool = True
    # Новые параметры для системы бана
    max_offenses_before_ban: int = 3
    temp_ban_duration_hours: int = 24
    offense_decay_interval_hours: int = 1
    enable_apology_before_ban: bool = True
    ban_marker_filename: str = ".ella_ban_marker"


@dataclass
class EmotionConfig:
    initial_mood: int = 100
    min_mood: int = 0
    max_mood: int = 200
    mood_persistence: bool = True


@dataclass
class DialogueConfig:
    max_unrecognized_attempts: int = 3
    enable_natural_responses: bool = True
    response_variation: bool = True


@dataclass
class LoggingConfig:
    enable_thought_logging: bool = True
    enable_dialogue_logging: bool = True
    log_timestamps: bool = True
    thought_log_indentation: bool = True


@dataclass
class SystemConfig:
    auto_clear_screen: bool = True
    enable_color_output: bool = True
    check_dependencies: bool = True
    create_directories: bool = True


@dataclass
class LanguageConfig:
    current_language: str = "ru"  # "en" или "ru"


# ---------- ГЛАВНЫЙ КЛАСС КОНФИГУРАЦИИ ----------
class Config:
    def __init__(self):
        self.paths = PathsConfig()
        self.bot = BotConfig()
        self.nlp = NLPConfig()
        self.validation = ValidationConfig()
        self.ui = UIElements()
        self.security = SecurityConfig()
        self.emotion = EmotionConfig()
        self.dialogue = DialogueConfig()
        self.logging = LoggingConfig()
        self.system = SystemConfig()
        self.language = LanguageConfig()

        self._setup_os_specific_paths()
        if self.system.create_directories:
            self._setup_directories()
        # Загружаем пользовательские настройки ПОСЛЕ того, как созданы папки
        self._load_user_settings()

    def _setup_os_specific_paths(self):
        if platform.system() != "Windows":
            self.paths.base_dir = Path.home() / ".ella"
            self.paths.log_dir = self.paths.base_dir / "recent actions"
            self.paths.data_dir = self.paths.base_dir / "data_user"
            self.paths.other_dir = self.paths.base_dir / "other"

    def _setup_directories(self):
        for d in [self.paths.base_dir, self.paths.log_dir, self.paths.data_dir, self.paths.other_dir]:
            d.mkdir(parents=True, exist_ok=True)

    def _to_serializable(self, obj):
        if isinstance(obj, Path):
            return str(obj)
        if isinstance(obj, tuple):
            return list(obj)
        if is_dataclass(obj):
            return {k: self._to_serializable(v) for k, v in asdict(obj).items()}
        if isinstance(obj, dict):
            return {k: self._to_serializable(v) for k, v in obj.items()}
        if isinstance(obj, (list, set)):
            return [self._to_serializable(i) for i in obj]
        return obj

    def _from_serializable(self, data, target_dataclass):
        if not is_dataclass(target_dataclass):
            return data
        field_types = {f.name: f.type for f in fields(target_dataclass)}
        init_kwargs = {}
        for name, value in data.items():
            if name not in field_types:
                continue
            ft = field_types[name]
            if ft == Path:
                init_kwargs[name] = Path(value)
            elif hasattr(ft, '__origin__') and ft.__origin__ is tuple:
                init_kwargs[name] = tuple(value)
            elif hasattr(ft, '__origin__') and ft.__origin__ is list:
                init_kwargs[name] = value
            elif is_dataclass(ft):
                init_kwargs[name] = self._from_serializable(value, ft)
            else:
                init_kwargs[name] = value
        return target_dataclass(**init_kwargs)

    def get_settings_file(self) -> Path:
        return self.paths.data_dir / "user_config.json"

    def _log(self, msg: str, is_error: bool = False):
        try:
            from core.logger import ella_thoughts
            if is_error:
                ella_thoughts.error_occurred(msg)
            else:
                ella_thoughts.system_action(msg)
        except ImportError:
            prefix = "ERROR" if is_error else "INFO"
            print(f"[{prefix}] {msg}")

    def _load_user_settings(self):
        f = self.get_settings_file()
        if not f.exists():
            return
        try:
            with open(f, 'r', encoding='utf-8') as fp:
                data = json.load(fp)
            for sec_name, sec_data in data.items():
                if hasattr(self, sec_name):
                    cur = getattr(self, sec_name)
                    if is_dataclass(cur):
                        restored = self._from_serializable(sec_data, type(cur))
                        setattr(self, sec_name, restored)
            self._log("Пользовательские настройки загружены")
        except Exception as e:
            self._log(f"Ошибка загрузки настроек: {e}", is_error=True)

    def save_user_settings(self):
        f = self.get_settings_file()
        data = {}
        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if is_dataclass(attr):
                data[attr_name] = self._to_serializable(attr)
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            with open(f, 'w', encoding='utf-8') as fp:
                json.dump(data, fp, indent=2, ensure_ascii=False)
            self._log("Настройки сохранены")
            return True
        except Exception as e:
            self._log(f"Ошибка сохранения настроек: {e}", is_error=True)
            return False

    def reset_to_defaults(self):
        current_lang = self.language.current_language
        self.paths = PathsConfig()
        self.bot = BotConfig()
        self.nlp = NLPConfig()
        self.validation = ValidationConfig()
        self.ui = UIElements()
        self.security = SecurityConfig()
        self.emotion = EmotionConfig()
        self.dialogue = DialogueConfig()
        self.logging = LoggingConfig()
        self.system = SystemConfig()
        self.language = LanguageConfig()
        self.language.current_language = current_lang
        self._setup_os_specific_paths()
        self._log("Настройки сброшены к стандартным")

    def get_ban_marker(self) -> Path:
        return self.paths.base_dir / self.security.ban_marker_filename


# Глобальный экземпляр
config = Config()
IS_DEVELOPMENT = "--dev" in sys.argv
if IS_DEVELOPMENT:
    config.bot.typing_delay = (0.001, 0.01)
    config.system.auto_clear_screen = False
    print("⚡ Режим разработки активирован")

# ---------- ТЕКСТЫ ИНТЕРФЕЙСА ----------
TEXTS = {
    "en": {
        "title": "Settings Editor - {}",
        "tabs": {
            "paths": "Paths", "bot": "Bot", "nlp": "NLP",
            "validation": "Validation", "ui": "UI", "security": "Security",
            "emotion": "Emotion", "dialogue": "Dialogue", "logging": "Logging",
            "system": "System", "language": "Language"
        },
        "save": "Save", "reset": "Reset to defaults", "refresh": "Refresh", "exit": "Exit",
        "lang_btn": "Russian",
        "save_ok": "Settings saved.",
        "save_err": "Save error",
        "reset_confirm": "Reset all settings? Current changes will be lost.",
        "reset_done": "Reset done",
        "parse_err": "Invalid value for {}.{}: {}"
    },
    "ru": {
        "title": "Редактор настроек - {}",
        "tabs": {
            "paths": "Пути", "bot": "Бот", "nlp": "NLP",
            "validation": "Валидация", "ui": "Интерфейс", "security": "Безопасность",
            "emotion": "Эмоции", "dialogue": "Диалог", "logging": "Логирование",
            "system": "Система", "language": "Язык"
        },
        "save": "Сохранить", "reset": "Сбросить к стандартным", "refresh": "Обновить", "exit": "Выход",
        "lang_btn": "English",
        "save_ok": "Настройки сохранены.",
        "save_err": "Ошибка сохранения",
        "reset_confirm": "Сбросить все настройки? Текущие изменения будут потеряны.",
        "reset_done": "Сброс выполнен",
        "parse_err": "Неверное значение для {}.{}: {}"
    }
}

FIELD_TRANSLATIONS = {
    "en": {
        "paths": {
            "base_dir": "Base directory", "log_dir": "Log directory", "data_dir": "User data directory",
            "other_dir": "Other files directory"
        },
        "bot": {
            "name": "Bot name", "version": "Version", "typing_delay": "Typing delay (min, max)",
            "max_attempts": "Max validation attempts", "loading_duration": "Loading duration (sec)"
        },
        "nlp": {
            "similarity_threshold": "Similarity threshold", "mood_change_limit": "Max mood change per message",
            "time_correction_rate": "Mood correction per hour", "min_correction_interval": "Min correction interval (hours)"
        },
        "validation": {
            "min_name_length": "Min name length", "max_name_length": "Max name length",
            "name_regex": "Name regex pattern", "max_validation_attempts": "Max attempts"
        },
        "ui": {
            "progress_bar_width": "Progress bar width", "loading_phases": "Loading animation chars"
        },
        "security": {
            "check_recent_lines": "Check recent lines for ban", "enable_ban_system": "Enable ban system",
            "enable_content_validation": "Enable content validation",
            "max_offenses_before_ban": "Max offenses before ban",
            "temp_ban_duration_hours": "Temp ban duration (hours)",
            "offense_decay_interval_hours": "Offense decay interval (hours)",
            "enable_apology_before_ban": "Ask apology before ban",
            "ban_marker_filename": "Ban marker filename"
        },
        "emotion": {
            "initial_mood": "Initial mood (0-200)", "min_mood": "Minimum mood", "max_mood": "Maximum mood",
            "mood_persistence": "Save mood between sessions"
        },
        "dialogue": {
            "max_unrecognized_attempts": "Max unrecognized attempts", "enable_natural_responses": "Natural responses",
            "response_variation": "Response variation"
        },
        "logging": {
            "enable_thought_logging": "Log Ella's thoughts", "enable_dialogue_logging": "Log dialogues",
            "log_timestamps": "Add timestamps", "thought_log_indentation": "Indentation in thought log"
        },
        "system": {
            "auto_clear_screen": "Auto clear screen", "enable_color_output": "Colored output",
            "check_dependencies": "Check dependencies", "create_directories": "Auto create directories"
        },
        "language": {
            "current_language": "Interface language"
        }
    },
    "ru": {
        "paths": {
            "base_dir": "Базовая директория", "log_dir": "Папка логов", "data_dir": "Папка данных пользователя",
            "other_dir": "Прочие файлы"
        },
        "bot": {
            "name": "Имя бота", "version": "Версия", "typing_delay": "Задержка печати (мин, макс)",
            "max_attempts": "Макс попыток валидации", "loading_duration": "Длительность загрузки (сек)"
        },
        "nlp": {
            "similarity_threshold": "Порог схожести слов", "mood_change_limit": "Макс изменение настроения за сообщение",
            "time_correction_rate": "Коррекция настроения в час", "min_correction_interval": "Мин интервал коррекции (часы)"
        },
        "validation": {
            "min_name_length": "Мин длина имени", "max_name_length": "Макс длина имени",
            "name_regex": "Регулярное выражение для имени", "max_validation_attempts": "Макс попыток"
        },
        "ui": {
            "progress_bar_width": "Ширина прогресс-бара", "loading_phases": "Символы анимации загрузки"
        },
        "security": {
            "check_recent_lines": "Проверять строки для бана", "enable_ban_system": "Включить систему бана",
            "enable_content_validation": "Включить валидацию контента",
            "max_offenses_before_ban": "Оскорблений до бана",
            "temp_ban_duration_hours": "Длительность врем. бана (часы)",
            "offense_decay_interval_hours": "Интервал уменьшения счётчика (часы)",
            "enable_apology_before_ban": "Спрашивать извинение",
            "ban_marker_filename": "Имя файла-маркера"
        },
        "emotion": {
            "initial_mood": "Начальное настроение (0-200)", "min_mood": "Минимум настроения",
            "max_mood": "Максимум настроения", "mood_persistence": "Сохранять настроение между сессиями"
        },
        "dialogue": {
            "max_unrecognized_attempts": "Макс попыток при непонятном ответе", "enable_natural_responses": "Естественные ответы",
            "response_variation": "Вариативность ответов"
        },
        "logging": {
            "enable_thought_logging": "Лог мыслей Эллы", "enable_dialogue_logging": "Лог диалогов",
            "log_timestamps": "Добавлять временные метки", "thought_log_indentation": "Отступы в логе мыслей"
        },
        "system": {
            "auto_clear_screen": "Автоочистка экрана", "enable_color_output": "Цветной вывод",
            "check_dependencies": "Проверять зависимости", "create_directories": "Автосоздание директорий"
        },
        "language": {
            "current_language": "Язык интерфейса"
        }
    }
}

def get_text(key, *args, **kwargs):
    lang = config.language.current_language
    parts = key.split('.')
    t = TEXTS.get(lang, TEXTS["ru"])
    for p in parts:
        t = t.get(p, key)
    if args:
        return t.format(*args)
    elif kwargs:
        return t.format(**kwargs)
    return t

def get_field_name(cat_key: str, field_name: str) -> str:
    lang = config.language.current_language
    try:
        return FIELD_TRANSLATIONS[lang][cat_key][field_name]
    except KeyError:
        return field_name

# ---------- GUI РЕДАКТОР ----------
class ConfigEditor:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.root = None
        self.widgets = {}
        self.categories = []

    def run(self):
        import tkinter as tk
        self.root = tk.Tk()
        self.root.geometry("1050x700")
        self.root.minsize(900, 550)
        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.root.mainloop()

    def build_ui(self):
        import tkinter as tk
        from tkinter import ttk, messagebox

        for child in self.root.winfo_children():
            child.destroy()
        self.widgets.clear()

        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        lang_btn = ttk.Button(top_frame, text=get_text("lang_btn"), command=self.toggle_language)
        lang_btn.pack(side=tk.RIGHT, padx=5)

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.categories = [
            ("paths", self.cfg.paths), ("bot", self.cfg.bot), ("nlp", self.cfg.nlp),
            ("validation", self.cfg.validation), ("ui", self.cfg.ui), ("security", self.cfg.security),
            ("emotion", self.cfg.emotion), ("dialogue", self.cfg.dialogue), ("logging", self.cfg.logging),
            ("system", self.cfg.system), ("language", self.cfg.language)
        ]

        for cat_key, cat_obj in self.categories:
            frame = ttk.Frame(notebook, padding=10)
            notebook.add(frame, text=get_text(f"tabs.{cat_key}"))
            self._build_tab(frame, cat_key, cat_obj)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text=get_text("save"), command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=get_text("reset"), command=self.reset).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=get_text("refresh"), command=lambda: self.refresh(rebuild=False)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text=get_text("exit"), command=self.root.destroy).pack(side=tk.RIGHT, padx=5)

        self.root.title(get_text("title", self.cfg.bot.name))

        self.top_frame = top_frame
        self.lang_btn = lang_btn
        self.notebook = notebook
        self.btn_frame = btn_frame

    def _build_tab(self, parent, cat_key, cat_obj):
        import tkinter as tk
        from tkinter import ttk

        row = 0
        for field in fields(cat_obj):
            fname = field.name
            ftype = field.type
            fvalue = getattr(cat_obj, fname)

            display_name = get_field_name(cat_key, fname)
            label = ttk.Label(parent, text=display_name, width=38, anchor="e")
            label.grid(row=row, column=0, padx=5, pady=5, sticky="e")

            if ftype == bool:
                var = tk.BooleanVar(value=fvalue)
                chk = ttk.Checkbutton(parent, variable=var)
                chk.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "bool")
            elif ftype == int:
                var = tk.StringVar(value=str(fvalue))
                entry = ttk.Entry(parent, textvariable=var, width=50)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "int")
            elif ftype == float:
                var = tk.StringVar(value=str(fvalue))
                entry = ttk.Entry(parent, textvariable=var, width=50)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "float")
            elif ftype == str:
                var = tk.StringVar(value=fvalue)
                entry = ttk.Entry(parent, textvariable=var, width=70)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "str")
            elif ftype == Path:
                var = tk.StringVar(value=str(fvalue))
                entry = ttk.Entry(parent, textvariable=var, width=70)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "path")
            elif hasattr(ftype, '__origin__') and ftype.__origin__ is tuple:
                initial = ",".join(str(v) for v in fvalue)
                var = tk.StringVar(value=initial)
                entry = ttk.Entry(parent, textvariable=var, width=50)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "tuple")
            elif hasattr(ftype, '__origin__') and ftype.__origin__ is list:
                initial = ",".join(fvalue) if fvalue else ""
                var = tk.StringVar(value=initial)
                entry = ttk.Entry(parent, textvariable=var, width=70)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "list_str")
            else:
                var = tk.StringVar(value=str(fvalue))
                entry = ttk.Entry(parent, textvariable=var, width=70)
                entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                self.widgets[(cat_key, fname)] = (var, "str")
            row += 1

    def toggle_language(self):
        new_lang = "en" if self.cfg.language.current_language == "ru" else "ru"
        self.cfg.language.current_language = new_lang
        self.cfg.save_user_settings()
        self.build_ui()

    def save(self):
        from tkinter import messagebox
        for (cat_key, fname), (var, typ) in self.widgets.items():
            raw = var.get()
            cat_obj = None
            for k, obj in self.categories:
                if k == cat_key:
                    cat_obj = obj
                    break
            if cat_obj is None:
                continue
            try:
                if typ == "bool":
                    val = var.get()
                elif typ == "int":
                    val = int(raw)
                elif typ == "float":
                    val = float(raw)
                elif typ == "path":
                    val = Path(raw)
                elif typ == "tuple":
                    parts = [x.strip() for x in raw.split(',')]
                    if len(parts) != 2:
                        raise ValueError("Need two numbers")
                    val = (float(parts[0]), float(parts[1]))
                elif typ == "list_str":
                    val = [x.strip() for x in raw.split(',') if x.strip()]
                else:
                    val = raw
            except Exception as e:
                messagebox.showerror("Error", get_text("parse_err", cat_key, fname, str(e)))
                return
            setattr(cat_obj, fname, val)
        if self.cfg.save_user_settings():
            messagebox.showinfo("OK", get_text("save_ok"))
        else:
            messagebox.showerror("Error", get_text("save_err"))

    def reset(self):
        from tkinter import messagebox
        if messagebox.askyesno("Confirm", get_text("reset_confirm")):
            self.cfg.reset_to_defaults()
            self.build_ui()
            messagebox.showinfo("OK", get_text("reset_done"))

    def refresh(self, rebuild=False):
        if rebuild:
            self.build_ui()
        else:
            for (cat_key, fname), (var, typ) in self.widgets.items():
                cat_obj = None
                for k, obj in self.categories:
                    if k == cat_key:
                        cat_obj = obj
                        break
                if cat_obj is None:
                    continue
                val = getattr(cat_obj, fname)
                if typ == "bool":
                    var.set(val)
                elif typ in ("int", "float", "str", "path"):
                    var.set(str(val))
                elif typ == "tuple":
                    var.set(f"{val[0]},{val[1]}")
                elif typ == "list_str":
                    var.set(",".join(val))
                else:
                    var.set(str(val))

if __name__ == "__main__":
    try:
        import tkinter as tk
    except ImportError:
        print("Tkinter не установлен. Невозможно запустить редактор.")
        sys.exit(1)
    editor = ConfigEditor(config)
    editor.run()