# ==================== core/logger.py ====================
import json
import traceback
from datetime import datetime
from pathlib import Path

from config import config


class EllaThoughtLogger:
    """Система логирования мыслей Эллы"""

    def __init__(self):
        self.thought_log_file = config.paths.thought_log_file
        self._indentation_level = 0
        self._current_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Создает файл лога если он не существует"""
        try:
            self.thought_log_file.parent.mkdir(parents=True, exist_ok=True)
            self.thought_log_file.touch(exist_ok=True)

            if self.thought_log_file.stat().st_size == 0:
                with open(self.thought_log_file, "w", encoding="utf-8") as f:
                    f.write("=== ЛОГ МЫСЛЕЙ ЭЛЛЫ ===\n")
                    f.write(f"Создан: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 50 + "\n\n")
        except Exception as e:
            print(f"Не удалось создать файл лога мыслей: {e}")

    def _write_thought(self, thought_type, message, details=None):
        """Записывает мысль в лог"""
        if not config.logging.enable_thought_logging:
            return

        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            indent = "  " * self._indentation_level if config.logging.thought_log_indentation else ""

            with open(self.thought_log_file, "a", encoding="utf-8") as f:
                if config.logging.log_timestamps:
                    f.write(f"{timestamp} | {self._current_session_id} | ")
                f.write(f"{thought_type:8} | {indent}{message}\n")

                if details:
                    for detail in details:
                        if config.logging.log_timestamps:
                            f.write(f"{timestamp} | {self._current_session_id} | ")
                        f.write(f"{'DETAIL':8} | {indent}  ↳ {detail}\n")
                f.flush()

        except Exception as e:
            try:
                with open(config.paths.log_file, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} SYSTEM | Ошибка лога мыслей: {e}\n")
            except:
                print(f"КРИТИЧЕСКАЯ ОШИБКА ЛОГИРОВАНИЯ: {e}")

    def begin_operation(self, operation_name):
        """Начало операции (увеличивает отступ)"""
        self._write_thought("BEGIN", f"🚀 {operation_name}")
        if config.logging.thought_log_indentation:
            self._indentation_level += 1

    def end_operation(self, operation_name, result=None):
        """Завершение операции (уменьшает отступ)"""
        if config.logging.thought_log_indentation:
            self._indentation_level = max(0, self._indentation_level - 1)
        message = f"✅ {operation_name}"
        if result is not None:
            message += f" → {result}"
        self._write_thought("END", message)

    def user_input(self, message):
        """Логирование пользовательского ввода"""
        self._write_thought("INPUT", f"👤 Получен ввод: '{message}'")

    def system_action(self, action, details=None):
        """Логирование системного действия"""
        self._write_thought("ACTION", f"⚙️ {action}", details)

    def nlp_analysis(self, step, data, details=None):
        """Логирование NLP анализа"""
        self._write_thought("NLP", f"🧠 {step}: {data}", details)

    def decision(self, decision, reasoning=None):
        """Логирование принятия решения"""
        details = [f"🤔 Рассуждение: {reasoning}"] if reasoning else None
        self._write_thought("DECISION", f"🎯 {decision}", details)

    def response_generation(self, response_type, result, alternatives=None):
        """Логирование генерации ответа"""
        details = []
        if alternatives:
            details.append(f"📋 Альтернативы: {alternatives}")
        self._write_thought("RESPONSE", f"💬 {response_type}: '{result}'", details)

    def error_occurred(self, error, context=None):
        """Логирование ошибки"""
        details = [f"🔧 Контекст: {context}"] if context else None
        self._write_thought("ERROR", f"❌ {error}", details)

    def internal_state(self, state_name, value):
        """Логирование внутреннего состояния"""
        self._write_thought("STATE", f"📊 {state_name} = {value}")

    def external_call(self, function_name, parameters, result):
        """Логирование внешнего вызова"""
        details = [f"📝 Параметры: {parameters}", f"📦 Результат: {result}"]
        self._write_thought("CALL", f"🔗 Вызов: {function_name}", details)


# Глобальный экземпляр логгера мыслей
ella_thoughts = EllaThoughtLogger()