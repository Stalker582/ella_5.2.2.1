#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Документация по боту "Элла" с переключением языка (русский / английский)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext

# ========== ТЕКСТ ДОКУМЕНТАЦИИ НА ДВУХ ЯЗЫКАХ ==========
DOC_SECTIONS = {
    "ru": {
        "Характеристики": """
═══════════════════════════════════════════════════════
                  ОСНОВНЫЕ ХАРАКТЕРИСТИКИ
═══════════════════════════════════════════════════════

📌 Имя:          Элла (Ella)
📌 Версия:       Beta 5.2.2.x
📌 Тип:          Диалоговый ассистент с анализом эмоций
📌 Язык общения: Русский (с поддержкой английских слов)
📌 Платформа:    Windows / Linux / macOS

🧠 Интеллектуальные возможности:
   • Понимает смысл фраз (согласие, отказ, оскорбление)
   • Анализирует настроение пользователя (от 0 до 200)
   • Запоминает имя пользователя (только локально)
   • Ведёт внутренний «лог мыслей» (можно посмотреть в папке)

💻 Технические детали:
   • Написан на Python 3.8+
   • Использует: pymorphy3 (для разбора слов), colorama (цвета)
   • Все данные хранятся в папке Documents/Ella (Windows) или ~/.ella (Linux)
   • Не требует интернета — всё работает офлайн

🎨 Интерфейс:
   • Поэтапный диалог в консоли
   • Эффект печатания текста (задержка между символами)
   • Цветной вывод (если установлена colorama)
   • Прогресс‑бар при загрузке
   • Редактор настроек (графический, вызывается config.py)

""",
        "Обязанности": """
═══════════════════════════════════════════════════════
                    ЧТО УМЕЕТ ЭЛЛА
═══════════════════════════════════════════════════════

✅ Приветствовать и знакомиться
   → Произносит разные варианты приветствий.
   → Предлагает познакомиться, представляется сама.

✅ Вести диалог
   → Задаёт вопросы, поддерживает разговор.
   → Проявляет интерес к ответам.

✅ Анализировать настроение
   → Распознаёт слова радости, грусти, раздражения.
   → Изменяет внутренний счётчик настроения (0–200).
   → Сохраняет историю изменений.

✅ Проверять имя пользователя
   → Не принимает слишком короткие/длинные имена.
   → Отсеивает случайный набор букв.
   → Блокирует оскорбительные никнеймы.

✅ Защищать себя от агрессии
   → Распознаёт прямые и замаскированные оскорбления (даже с точками или символами между буквами).
   → При оскорблении выставляет «бан» — при следующем запуске отказывается общаться.
   → Записывает плохое слово в специальный файл.

✅ Логировать всё
   → Каждая реплика сохраняется в log.txt.
   → Мысли Эллы (её внутренние решения) – в log_ella_thoughts.txt.
   → Непонятые фразы – в unrecognized_phrases.txt.

✅ Автоматически восстанавливаться
   → При запуске проверяет целостность своих файлов.
   → Если какой-то .py‑файл повреждён или удалён – восстанавливает из резервной копии.
   → Создаёт резервную копию в Reserve_ella.

""",
        "Для кого подходит": """
═══════════════════════════════════════════════════════
                  КОМУ ПРИГОДИТСЯ ЭЛЛА
═══════════════════════════════════════════════════════

👤 Обычным пользователям:
   • Тем, кому скучно и хочется поболтать с ИИ.
   • Тем, кто изучает Python – можно посмотреть, как устроен чат‑бот.
   • Любителям «живых» персонажей с характером.

👩‍💻 Разработчикам:
   • Пример реализации:
        - системы резервного копирования
        - валидации пользовательского ввода
        - анализа тональности на основе словарей
        - логирования с отступами
   • Легко расширяется: добавляйте свои фразы в scripts/offers.py
   • Можно отключить любую функцию (бан, автоочистку экрана и др.) через редактор настроек.

🧑‍🏫 Преподавателям и студентам:
   • Наглядный учебный проект по Python.
   • Показывает работу с файлами, датаклассами, tkinter, регулярными выражениями.

⚠️ Важно:
   • Не предназначен для серьёзных бизнес-задач.
   • Все знания Эллы ограничены заложенными словарями – она не генерирует новые идеи.

""",
        "Особенности поведения": """
═══════════════════════════════════════════════════════
                КАК ВЕДЁТ СЕБЯ ЭЛЛА
═══════════════════════════════════════════════════════

💬 Стиль общения:
   • Дружелюбный, но с чувством собственного достоинства.
   • Использует эмодзи (😊, ✨, 💫 и др.)
   • Часто переспрашивает, если ответ непонятен.

😊 Настроение:
   • Начинает с нейтрального 100 единиц.
   • Если вы пишете позитивные слова – настроение растёт.
   • Если грубые или агрессивные – падает.
   • Со временем стремится вернуться к 100.

🚫 Реакция на оскорбления:
   • Одно оскорбление → мгновенный бан.
   • Забаненный пользователь при повторном запуске увидит сообщение и программа закроется.
   • Чтобы разбандить, удалите файл ban_status.json в папке Ella/recent actions.

🧠 «Мысли» Эллы:
   • Она ведёт внутренний дневник: "анализирую настроение", "принимаю решение ответить так-то".
   • Это помогает понять, почему она сказала ту или иную фразу.
   • Файл мыслей: Ella/recent actions/log_ella_thoughts.txt.

🧹 Самоочистка:
   • Автоматически удаляет лишние .py‑файлы в папке с программой (только те, которых нет в резервной копии).
   • Это сделано для защиты от повреждённых копий.

""",
        "Техническое описание": """
═══════════════════════════════════════════════════════
                ТЕХНИЧЕСКОЕ УСТРОЙСТВО
═══════════════════════════════════════════════════════

📁 Структура папок (после первого запуска):
   Documents/Ella/
   ├── recent actions/         (логи разговоров и мыслей)
   ├── data_user/              (имя пользователя, настроение, настройки)
   ├── other/                  (непонятые фразы)
   └── Reserve_ella/           (резервная копия исходных .py файлов)

🐍 Основные модули:
   • core/logger.py           – логгер мыслей Эллы
   • core/nlp_processor.py    – анализ текста, лемматизация
   • core/validation.py       – проверка имени, оскорблений
   • core/mood_system.py      – учёт и коррекция настроения
   • core/backup_restore.py   – автоматическое восстановление
   • core/security.py         – система бана
   • core/memory_system.py    – долговременная память (сейчас пассивная)
   • scripts/offers.py        – все реплики и шаблоны фраз
   • scripts/words.py         – словари оскорблений, согласий, эмоций

⚙️ Зависимости (опционально):
   • pymorphy3 – для лемматизации (улучшает анализ)
   • colorama  – для цветного вывода в консоль
   • tkinter   – встроен в Python, нужен для редактора настроек

💾 Форматы данных:
   • user_name, настройки – JSON
   • Логи – обычный текст
   • Настроение – JSON с историей изменений
   • Бан – JSON

🔄 Процесс запуска (Ella.py):
   1. Авто‑восстановление файлов из Reserve_ella.
   2. Инициализация папок и логов.
   3. Проверка бана.
   4. Приветствие и предложение познакомиться.
   5. Сбор имени пользователя.
   6. Завершение (дальнейший диалог в разработке).

""",
        "Советы по использованию": """
═══════════════════════════════════════════════════════
                  СОВЕТЫ И РЕКОМЕНДАЦИИ
═══════════════════════════════════════════════════════

✅ Чтобы общение было приятным:
   • Отвечайте полными предложениями.
   • Избегайте мата и оскорблений – иначе Элла заблокирует вас.
   • Если она не поняла – повторите другими словами.

🛠 Как изменить поведение:
   • Запустите config.py – откроется графический редактор.
   • Там можно поменять:
        - скорость печати (typing_delay)
        - включить/отключить бан (security.enable_ban_system)
        - изменить пороги настроения (emotion.min_mood / max_mood)
        - отключить автоочистку экрана (system.auto_clear_screen)
        - и многое другое.

📁 Где что лежит:
   • Логи диалогов и мыслей → Ella/recent actions/
   • Настроение и имя → Ella/data_user/
   • Список непонятых фраз → Ella/other/

🧪 Эксперименты:
   • Добавьте свои реплики в scripts/offers.py (функции generate_greeting, ask_name...)
   • Расширьте словарь эмоций в scripts/words.py (EMOTION_WEIGHTS)
   • Создайте резервную копию перед редактированием!

❗ Что делать, если:
   • Элла говорит, что я забанен? → Удалить ban_status.json в папке recent actions.
   • Пропали мои .py файлы в папке проекта? → Восстановить из Reserve_ella.
   • Не запускается из‑за ошибок импорта? → Установить pymorphy3 и colorama (pip install pymorphy3 colorama).

""",
        "Безопасность и данные": """
═══════════════════════════════════════════════════════
              БЕЗОПАСНОСТЬ И КОНФИДЕНЦИАЛЬНОСТЬ
═══════════════════════════════════════════════════════

🔒 Что НЕ делает Элла:
   ✗ Не отправляет ваши данные в интернет (нет кода сетевых запросов).
   ✗ Не собирает пароли или личную информацию.
   ✗ Не запускает скрытые процессы.
   ✗ Не изменяет системные файлы.

📂 Какие данные хранятся:
   • Имя, которое вы назвали.
   • Текст диалогов (в логах).
   • Ваше настроение (вычисленное по словам).
   • Даты и время общения.
   • Непонятые фразы (если она не поняла что вы имели в виду).

🔐 Доступ к данным:
   • Все файлы лежат в папке Documents/Ella (или ~/.ella).
   • Никто кроме вас (и программ с доступом к этим папкам) не может их прочитать.
   • Вы можете в любой момент удалить всю папку Ella – это полностью сотрёт всю историю.

⚠️ Потенциальные риски:
   • Функция восстановления может удалить ЧУЖИЕ .py файлы в той же папке, где лежит Ella.py.
     Поэтому НЕ кладите Эллу в папку с другими важными скриптами.
   • Автоматический бан – если пошутить с матом, Элла обидится и заблокирует.
   • Логирование мыслей не шифруется – хранится как обычный текст.

🛡 Рекомендации по безопасности:
   • Запускайте Эллу в отдельной пустой папке.
   • Не используйте настоящее имя, если боитесь утечки логов (хотя они никуда не уходят).
   • При желании можно отключить логирование в настройках (logging.enable_dialogue_logging и enable_thought_logging).

"""
    },
    "en": {
        "Characteristics": """
═══════════════════════════════════════════════════════
                  MAIN CHARACTERISTICS
═══════════════════════════════════════════════════════

📌 Name:          Ella
📌 Version:       Beta 5.2.2.x
📌 Type:          Conversational assistant with emotion analysis
📌 Language:      Russian (supports English words as well)
📌 Platforms:     Windows / Linux / macOS

🧠 Features:
   • Understands meaning (agreement, refusal, offense)
   • Analyzes user mood (0 to 200 scale)
   • Remembers user name (local only)
   • Keeps an internal "thought log" (saved to file)

💻 Technical details:
   • Written in Python 3.8+
   • Uses: pymorphy3 (morphology), colorama (colors)
   • All data stored in Documents/Ella (Windows) or ~/.ella (Linux)
   • No internet required – fully offline

🎨 Interface:
   • Step‑by‑step console dialogue
   • Typing effect (character delay)
   • Color output (if colorama installed)
   • Loading progress bar
   • Graphical settings editor (config.py)

""",
        "Capabilities": """
═══════════════════════════════════════════════════════
                    WHAT ELLA CAN DO
═══════════════════════════════════════════════════════

✅ Greet and introduce herself
   → Says different greetings.
   → Offers to get acquainted, introduces herself.

✅ Conduct dialogue
   → Asks questions, keeps conversation going.
   → Shows interest in your answers.

✅ Analyze mood
   → Recognizes words of joy, sadness, irritation.
   → Changes internal mood counter (0–200).
   → Saves history of mood changes.

✅ Validate user name
   → Rejects too short/long names.
   → Filters out random letter sequences.
   → Blocks offensive nicknames.

✅ Defend against aggression
   → Detects direct and disguised insults (even with dots or symbols between letters).
   → On insult, imposes a "ban" – next launch refuses to talk.
   → Saves the bad word to a special file.

✅ Log everything
   → Every utterance saved to log.txt.
   → Ella's thoughts (internal decisions) – to log_ella_thoughts.txt.
   → Unrecognized phrases – to unrecognized_phrases.txt.

✅ Auto‑recovery
   → On startup checks integrity of its .py files.
   → If damaged or missing, restores from backup.
   → Creates backup in Reserve_ella.

""",
        "Who it's for": """
═══════════════════════════════════════════════════════
                  WHO IS ELLA FOR
═══════════════════════════════════════════════════════

👤 Regular users:
   • For fun – chat with an AI.
   • Those learning Python – see how a bot works.
   • Fans of "living" characters.

👩‍💻 Developers:
   • Example implementations:
        - backup/restore system
        - user input validation
        - sentiment analysis via dictionaries
        - indented logging
   • Easy to extend – add phrases in scripts/offers.py
   • Can disable any feature (ban, auto‑clear screen, etc.) via settings editor.

🧑‍🏫 Teachers & students:
   • Clear educational Python project.
   • Shows file handling, dataclasses, tkinter, regex.

⚠️ Important:
   • Not for serious business tasks.
   • Ella's knowledge is limited to built‑in dictionaries – she does not generate new ideas.

""",
        "Behavior": """
═══════════════════════════════════════════════════════
                HOW ELLA BEHAVES
═══════════════════════════════════════════════════════

💬 Communication style:
   • Friendly but with self‑respect.
   • Uses emojis (😊, ✨, 💫, etc.)
   • Often asks to repeat if response unclear.

😊 Mood:
   • Starts neutral at 100 units.
   • Positive words → mood increases.
   • Rude or aggressive words → mood decreases.
   • Gradually tends back to 100 over time.

🚫 Response to insults:
   • One insult → immediate ban.
   • Banned user sees a message and program closes next launch.
   • To unban, delete ban_status.json in Ella/recent actions.

🧠 Ella's "thoughts":
   • Keeps an internal diary: "analyzing mood", "deciding to answer this way".
   • Helps understand why she said something.
   • File: Ella/recent actions/log_ella_thoughts.txt.

🧹 Self‑cleaning:
   • Automatically deletes extra .py files in the program folder (only those not in backup).
   • Done to protect against corrupted copies.

""",
        "Technical description": """
═══════════════════════════════════════════════════════
                TECHNICAL STRUCTURE
═══════════════════════════════════════════════════════

📁 Folder structure (after first run):
   Documents/Ella/
   ├── recent actions/         (conversation and thought logs)
   ├── data_user/              (user name, mood, settings)
   ├── other/                  (unrecognized phrases)
   └── Reserve_ella/           (backup of original .py files)

🐍 Main modules:
   • core/logger.py           – Ella's thought logger
   • core/nlp_processor.py    – text analysis, lemmatization
   • core/validation.py       – name & offensive content validation
   • core/mood_system.py      – mood tracking and correction
   • core/backup_restore.py   – auto‑recovery
   • core/security.py         – ban system
   • core/memory_system.py    – long‑term memory (currently passive)
   • scripts/offers.py        – all replies and phrase templates
   • scripts/words.py         – dictionaries of offenses, agreements, emotions

⚙️ Dependencies (optional):
   • pymorphy3 – for lemmatization (improves analysis)
   • colorama  – for colored console output
   • tkinter   – built‑in, needed for settings editor

💾 Data formats:
   • user_name, settings – JSON
   • Logs – plain text
   • Mood – JSON with history
   • Ban – JSON

🔄 Launch process (Ella.py):
   1. Auto‑restore files from Reserve_ella.
   2. Initialize folders and logs.
   3. Check ban status.
   4. Greeting and offer to get acquainted.
   5. Collect user name.
   6. Finish (further dialogue under development).

""",
        "Tips": """
═══════════════════════════════════════════════════════
                  TIPS & RECOMMENDATIONS
═══════════════════════════════════════════════════════

✅ For pleasant communication:
   • Answer in full sentences.
   • Avoid profanity and insults – otherwise Ella will ban you.
   • If she doesn't understand, rephrase.

🛠 How to change behavior:
   • Run config.py – opens graphical settings editor.
   • You can change:
        - typing_delay (speed)
        - enable/disable ban (security.enable_ban_system)
        - mood thresholds (emotion.min_mood / max_mood)
        - auto‑clear screen (system.auto_clear_screen)
        - and many more.

📁 Where everything is:
   • Dialogue and thought logs → Ella/recent actions/
   • Mood and name → Ella/data_user/
   • Unrecognized phrases → Ella/other/

🧪 Experiments:
   • Add your own replies in scripts/offers.py (functions generate_greeting, ask_name...)
   • Expand emotion dictionary in scripts/words.py (EMOTION_WEIGHTS)
   • Create a backup before editing!

❗ What to do if:
   • Ella says I'm banned? → Delete ban_status.json in recent actions folder.
   • My .py files in project folder are missing? → Restore from Reserve_ella.
   • Import errors? → Install pymorphy3 and colorama (pip install pymorphy3 colorama).

""",
        "Security and privacy": """
═══════════════════════════════════════════════════════
              SECURITY & PRIVACY
═══════════════════════════════════════════════════════

🔒 What Ella does NOT do:
   ✗ Does NOT send your data over the internet (no network code).
   ✗ Does NOT collect passwords or personal info.
   ✗ Does NOT run hidden processes.
   ✗ Does NOT modify system files.

📂 What data is stored:
   • The name you gave.
   • Dialogue text (in logs).
   • Your mood (computed from words).
   • Dates and times of conversations.
   • Unrecognized phrases (if she didn't understand you).

🔐 Access to data:
   • All files are in Documents/Ella (or ~/.ella).
   • No one except you (and programs with access to that folder) can read them.
   • You can delete the entire Ella folder at any time – that erases all history.

⚠️ Potential risks:
   • The recovery function can delete OTHER .py files in the same folder as Ella.py.
     Therefore, DO NOT put Ella in a folder with important scripts.
   • Automatic ban – if you joke with profanity, Ella will be offended and block.
   • Thought logs are not encrypted – stored as plain text.

🛡 Security recommendations:
   • Run Ella in its own empty folder.
   • Do not use your real name if you fear log leaks (though logs never leave your PC).
   • You can disable logging in settings (logging.enable_dialogue_logging and enable_thought_logging).

"""
    }
}

# Соответствие заголовков вкладок для русского и английского
TAB_TITLES = {
    "ru": ["Характеристики", "Обязанности", "Для кого подходит", "Особенности поведения", "Техническое описание", "Советы по использованию", "Безопасность и данные"],
    "en": ["Characteristics", "Capabilities", "Who it's for", "Behavior", "Technical description", "Tips", "Security and privacy"]
}

class DocumentationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ella Documentation")
        self.root.geometry("900x650")
        self.root.minsize(800, 500)

        # Текущий язык (по умолчанию русский)
        self.current_lang = "ru"

        # Создаём вкладки
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Словарь для хранения текстовых виджетов
        self.text_widgets = []

        # Создаём вкладки на русском языке
        self.create_tabs(self.current_lang)

        # Нижняя панель с кнопкой переключения языка
        bottom_frame = ttk.Frame(root)
        bottom_frame.pack(fill=tk.X, padx=8, pady=(0, 8))

        self.lang_btn = ttk.Button(bottom_frame, text="English", command=self.toggle_language)
        self.lang_btn.pack(side=tk.LEFT, padx=5)

        version_label = ttk.Label(bottom_frame, text="Ella Beta 5.2.x | Fully offline | All data stored locally", font=("Arial", 9))
        version_label.pack(side=tk.LEFT, padx=5)

        close_btn = ttk.Button(bottom_frame, text="Close", command=root.destroy)
        close_btn.pack(side=tk.RIGHT, padx=5)

    def create_tabs(self, lang):
        """Создаёт вкладки с текстом на указанном языке (удаляя старые)"""
        # Удаляем существующие вкладки
        for widget in self.notebook.winfo_children():
            widget.destroy()
        self.text_widgets.clear()

        # Получаем заголовки и тексты для выбранного языка
        titles = TAB_TITLES[lang]
        sections = DOC_SECTIONS[lang]

        # Создаём вкладки
        for title in titles:
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=title)

            # Поле с прокруткой
            text_area = scrolledtext.ScrolledText(
                frame,
                wrap=tk.WORD,
                font=("Consolas", 10) if self.root.tk.call("tk", "windowingsystem") == "win32" else ("Courier", 10),
                bg="#fef9e6",
                fg="#1e2a3a"
            )
            text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # Вставляем текст (берём по ключу)
            content = sections[title]
            text_area.insert(tk.END, content)
            text_area.config(state=tk.DISABLED)

            self.text_widgets.append((title, text_area))

    def toggle_language(self):
        """Переключает язык интерфейса"""
        if self.current_lang == "ru":
            self.current_lang = "en"
            self.lang_btn.config(text="Русский")
            self.root.title("Ella Documentation (English)")
        else:
            self.current_lang = "ru"
            self.lang_btn.config(text="English")
            self.root.title("Документация Элла (русский)")

        # Пересоздаём вкладки с новым языком
        self.create_tabs(self.current_lang)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = DocumentationApp(root)
    app.run()