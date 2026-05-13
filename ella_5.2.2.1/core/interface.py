# ==================== core/interface.py ====================
import os
import random
import sys
import time
from datetime import datetime

from config import config
from core.logger import ella_thoughts
from core.backup_restore import check_and_restore_files, create_backup, get_reserve_dir, is_backup_valid

try:
    from colorama import Fore, Style, init
    COLORAMA_AVAILABLE = True
    init()
except ImportError:
    COLORAMA_AVAILABLE = False

    class Fore:
        RED = YELLOW = GREEN = CYAN = LIGHTBLUE_EX = LIGHTBLACK_EX = ""
    class Style:
        BRIGHT = RESET_ALL = ""


class LoadingScreen:
    def __init__(self):
        self.missing_deps = []
        self.missing_files = []

    def check_dependencies(self):
        self.missing_deps = []
        try:
            import pymorphy3
        except ImportError:
            self.missing_deps.append("pymorphy3")
        try:
            import colorama
        except ImportError:
            self.missing_deps.append("colorama")
        return self.missing_deps

    def check_files(self):
        self.missing_files = []
        required_files = ["scripts/words.py", "scripts/offers.py", "ella.py"]
        required_dirs = ["scripts", config.paths.log_dir, config.paths.other_dir]
        for file in required_files:
            if not os.path.exists(file):
                self.missing_files.append(f"Файл: {file}")
        for dir_path in required_dirs:
            if not os.path.exists(dir_path):
                self.missing_files.append(f"Папка: {dir_path}")
        return self.missing_files

    def print_color(self, text, color=""):
        if COLORAMA_AVAILABLE and config.system.enable_color_output:
            print(color + text + Style.RESET_ALL)
        else:
            print(text)

    def clear_terminal(self):
        if COLORAMA_AVAILABLE:
            print("\033[H\033[J", end="")
        else:
            os.system('cls' if os.name == 'nt' else 'clear')

    def progress_bar(self, percentage, width=None):
        if width is None:
            width = config.ui.progress_bar_width
        filled = int(width * percentage / 100)
        empty = width - filled
        if COLORAMA_AVAILABLE and config.system.enable_color_output:
            if percentage < 30:
                color = Fore.RED
            elif percentage < 70:
                color = Fore.YELLOW
            else:
                color = Fore.GREEN
            return color + '[' + '█' * filled + '░' * empty + ']'
        else:
            return '[' + '#' * filled + '-' * empty + ']'

    def show(self, duration=None):
        if duration is None:
            duration = config.bot.loading_duration

        ella_thoughts.begin_operation("Показ экрана загрузки")

        self.check_dependencies()
        self.check_files()
        total_steps = 100
        delay = duration / total_steps

        self.clear_terminal()

        if COLORAMA_AVAILABLE and config.system.enable_color_output:
            print(Fore.CYAN + Style.BRIGHT + r'''
          ______   _   _       
         |  ____| | | | |      
         | |____  | | | |   __ _ 
         |  ____| | | | |  / _` |
         | |____  | | | | | (_| |
         |______| |_| |_|  \__,_|
                Assistant
        ''' + Style.RESET_ALL)
        else:
            print(r'''
          ______   _   _       
         |  ____| | | | |      
         | |____  | | | |   __ _ 
         |  ____| | | | |  / _` |
         | |____  | | | | | (_| |
         |______| |_| |_|  \__,_|
                Assistant
        ''')
        print(f"Версия: {config.bot.version}\n")

        status_checks = [
            ("Проверка резервной копии...", 10),
            ("Проверка зависимостей...", 25),
            ("Проверка файлов системы...", 40),
            ("Инициализация NLP-процессора...", 60),
            ("Загрузка словарей...", 80),
            ("Запуск системы...", 100)
        ]

        backup_warning = False
        backup_msg = ""
        backup_done = False

        for i in range(total_steps + 1):
            time.sleep(delay)

            current_status = ""
            for status, step in status_checks:
                if i <= step:
                    current_status = status
                    break

            if i == 3 and not backup_done:
                reserve_dir = get_reserve_dir()
                if not is_backup_valid():
                    success = create_backup()
                    if not success:
                        backup_warning = True
                        backup_msg = "Не удалось создать резервную копию"
                    backup_done = True
                else:
                    status, msg = check_and_restore_files()
                    if not status:
                        backup_warning = True
                        backup_msg = "Ошибка восстановления файлов! Файлы могут быть повреждены."
                    elif msg == "restored":
                        backup_msg = "Файлы восстановлены из резервной копии"
                        backup_warning = True
                    backup_done = True

            phase = config.ui.loading_phases[i % len(config.ui.loading_phases)]
            bar = self.progress_bar(i)
            sys.stdout.write('\r' + ' ' * 80 + '\r')
            sys.stdout.write(f'{bar} {i:3}% {phase} {current_status}')
            sys.stdout.flush()

        sys.stdout.write('\r' + ' ' * 80 + '\r')
        self.print_color("✓ Загрузка завершена!",
                         Fore.GREEN + Style.BRIGHT if COLORAMA_AVAILABLE and config.system.enable_color_output else "")

        if backup_warning and backup_msg:
            self.print_color(f"\n⚠️ {backup_msg}",
                             Fore.YELLOW if COLORAMA_AVAILABLE and config.system.enable_color_output else "")
        if self.missing_deps or self.missing_files:
            self._show_warnings()

        message = self._get_continuation_message()
        self.print_color(message,
                         Fore.YELLOW if COLORAMA_AVAILABLE and config.system.enable_color_output else "")
        input()
        self.clear_terminal()
        ella_thoughts.end_operation("Показ экрана загрузки", "Успешно")
        return True

    def _show_warnings(self):
        if COLORAMA_AVAILABLE and config.system.enable_color_output:
            print(Fore.YELLOW + "╔══════════════════════════════════════════════════╗")
            print("║                 ПРЕДУПРЕЖДЕНИЯ                   ║")
            print("║ Некоторые компоненты отсутствуют!                ║")
            print("║ Это может привести к ошибкам в работе системы.   ║")
            print("╚══════════════════════════════════════════════════╝" + Style.RESET_ALL)
        else:
            print("======================================================")
            print("                 ПРЕДУПРЕЖДЕНИЯ")
            print(" Некоторые компоненты отсутствуют!")
            print(" Это может привести к ошибкам в работе системы.")
            print("======================================================")

        if self.missing_deps:
            self.print_color("Отсутствующие зависимости:",
                             Fore.RED if COLORAMA_AVAILABLE and config.system.enable_color_output else "")
            for dep in self.missing_deps:
                self.print_color(f"  • {dep} - установите: pip install {dep}",
                                 Fore.RED if COLORAMA_AVAILABLE and config.system.enable_color_output else "")
        if self.missing_files:
            self.print_color("Отсутствующие файлы:",
                             Fore.RED if COLORAMA_AVAILABLE and config.system.enable_color_output else "")
            for file in self.missing_files:
                self.print_color(f"  • {file}",
                                 Fore.RED if COLORAMA_AVAILABLE and config.system.enable_color_output else "")

    def _get_continuation_message(self):
        if self.missing_deps or self.missing_files:
            return "\nНажмите Enter чтобы продолжить, но будьте готовы к возможным ошибкам..."
        else:
            return "\nНажмите Enter чтобы продолжить..."


# ------------------- Вспомогательные функции -------------------
def text(content, username=None):
    if not content:  # не выводим и не логируем пустые строки
        return
    if username is None:
        username = config.bot.name
    for char in content:
        sys.stdout.write(char)
        sys.stdout.flush()
        min_delay, max_delay = config.bot.typing_delay
        delay = max(min_delay, min_delay + random.uniform(-0.02, 0.02))
        time.sleep(delay)
    print()
    if config.logging.enable_dialogue_logging:
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(config.paths.log_file, "a", encoding="utf-8") as f:
                f.write(f"{timestamp} {username} | {content}\n")
        except Exception as e:
            sys.stderr.write(f"\nОШИБКА: Не удалось записать лог ({e})\n")


def input123(question=""):
    if question:
        for char in question:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(0.03)
        if config.logging.enable_dialogue_logging:
            try:
                with open(config.paths.log_file, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {config.bot.name} | {question}\n")
            except Exception:
                pass
    answer = input("")
    if config.logging.enable_dialogue_logging:
        try:
            import platform
            pc_name = platform.node() or "UnknownPC"
            with open(config.paths.log_file, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {pc_name} | {answer}\n")
        except Exception:
            pass
    return answer


def clear_screen():
    if config.system.auto_clear_screen:
        os.system('cls' if os.name == 'nt' else 'clear')


def nachalokonets(content, username=None):
    # Не логируем пустые строки
    if not content:
        return
    if username is None:
        username = config.bot.name
    if config.logging.enable_dialogue_logging:
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(config.paths.log_file, "a", encoding="utf-8") as f:
                f.write(f"{timestamp} {username} | {content}\n")
        except Exception as e:
            print(f"ОШИБКА: Не удалось записать лог ({e})")


def show_colors_demo():
    if COLORAMA_AVAILABLE:
        print(Fore.RED + "Красный текст")
        print(Fore.GREEN + "Зеленый текст")
        print(Fore.YELLOW + "Желтый текст")
        print(Fore.BLUE + "Синий текст")
        print(Fore.CYAN + "Бирюзовый текст")
        print(Fore.LIGHTBLUE_EX + "Светло-синий текст")
        print(Fore.LIGHTBLACK_EX + "Серый текст")
        print(Style.BRIGHT + "Яркий текст" + Style.RESET_ALL)
        print("Обычный текст")
    else:
        print("Colorama не доступен - цвета отключены")