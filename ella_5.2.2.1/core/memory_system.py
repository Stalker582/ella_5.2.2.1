# ==================== core/memory_system.py ====================
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from config import config
from core.logger import ella_thoughts
from core.nlp_processor import nlp_processor


class UserMemorySystem:
    """Система памяти пользователя - каркас для будущего использования"""

    def __init__(self):
        self.memory_file = config.paths.data_dir / "user_memory.json"
        self._is_active = False  # Память отключена от диалога
        self._ensure_memory_file()
        ella_thoughts.system_action("Система памяти инициализирована в режиме наблюдения")

    def _ensure_memory_file(self):
        """Создает файл памяти если не существует"""
        try:
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            if not self.memory_file.exists():
                base_memory = {
                    "system_info": {
                        "version": "1.0",
                        "created": datetime.now().isoformat(),
                        "mode": "observation",
                        "last_updated": datetime.now().isoformat()
                    },
                    "user_profile": {
                        "basic_info": {},
                        "conversation_stats": {
                            "total_messages": 0,
                            "conversation_count": 0,
                            "average_message_length": 0
                        }
                    },
                    "interests_data": {
                        "keyword_frequency": {},
                        "topic_clusters": {},
                        "emotional_weights": {}
                    },
                    "learning_system": {
                        "adaptive_thresholds": {},
                        "semantic_network": {},
                        "clarification_history": {}
                    },
                    "conversation_history": {
                        "recent_messages": [],
                        "topic_flow": [],
                        "emotional_timeline": []
                    }
                }
                self._save_memory(base_memory)
                ella_thoughts.system_action("Файл памяти создан в режиме наблюдения")
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка создания файла памяти: {e}")

    def record_conversation(self, user_input: str, bot_response: str, mood_change: int = 0) -> bool:
        """
        Записывает разговор в память (пассивный режим)
        НЕ ИСПОЛЬЗУЕТСЯ в диалоге - только сбор данных
        """
        if not self._is_active:
            return self._passive_data_collection(user_input, bot_response, mood_change)
        return False

    def _passive_data_collection(self, user_input: str, bot_response: str, mood_change: int) -> bool:
        """Пассивный сбор данных без влияния на диалог"""
        try:
            memory = self._load_memory()

            # Обновляем статистику
            memory["user_profile"]["conversation_stats"]["total_messages"] += 1
            memory["system_info"]["last_updated"] = datetime.now().isoformat()

            # Собираем базовые данные (не влияющие на диалог)
            self._collect_basic_metrics(memory, user_input, mood_change)
            self._analyze_keywords(memory, user_input, mood_change)
            self._update_learning_system(memory, user_input, mood_change)

            self._save_memory(memory)

            ella_thoughts.system_action(
                "Данные разговора записаны (пассивный режим)",
                [f"Сообщение: {user_input[:30]}...", f"Настроение: {mood_change}"]
            )
            return True

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка пассивного сбора данных: {e}")
            return False

    def _collect_basic_metrics(self, memory: Dict, user_input: str, mood_change: int):
        """Сбор базовых метрик (не влияет на диалог)"""
        # Статистика длины сообщений
        msg_length = len(user_input)
        current_avg = memory["user_profile"]["conversation_stats"]["average_message_length"]
        total_msgs = memory["user_profile"]["conversation_stats"]["total_messages"]

        if total_msgs == 1:
            memory["user_profile"]["conversation_stats"]["average_message_length"] = msg_length
        else:
            memory["user_profile"]["conversation_stats"]["average_message_length"] = (
                    (current_avg * (total_msgs - 1) + msg_length) / total_msgs
            )

    def _analyze_keywords(self, memory: Dict, user_input: str, mood_change: int):
        """Анализ ключевых слов (не влияет на диалог)"""
        keywords = self._extract_keywords(user_input)

        for keyword in keywords:
            if keyword in memory["interests_data"]["keyword_frequency"]:
                memory["interests_data"]["keyword_frequency"][keyword]["count"] += 1
                memory["interests_data"]["keyword_frequency"][keyword]["total_mood"] += mood_change
                memory["interests_data"]["keyword_frequency"][keyword]["last_mentioned"] = datetime.now().isoformat()
            else:
                memory["interests_data"]["keyword_frequency"][keyword] = {
                    "count": 1,
                    "total_mood": mood_change,
                    "first_mentioned": datetime.now().isoformat(),
                    "last_mentioned": datetime.now().isoformat(),
                    "avg_mood": mood_change
                }

            # Обновляем среднее настроение
            kw_data = memory["interests_data"]["keyword_frequency"][keyword]
            kw_data["avg_mood"] = kw_data["total_mood"] / kw_data["count"]

    def _extract_keywords(self, text: str) -> List[str]:
        """Извлекает ключевые слова из текста"""
        if not text or not text.strip():
            return []

        normalized = nlp_processor.normalize_text(text)
        tokens = nlp_processor.tokenize(normalized)

        # Фильтрация стоп-слов
        stop_words = {
            "это", "что", "как", "очень", "просто", "свой", "своя", "свои",
            "так", "вот", "еще", "уже", "нет", "да", "но", "а", "и", "или"
        }

        keywords = [
            token for token in tokens
            if len(token) > 2 and token not in stop_words and token.isalpha()
        ]

        return keywords

    def _update_learning_system(self, memory: Dict, user_input: str, mood_change: int):
        """Обновление системы обучения (не влияет на диалог)"""
        keywords = self._extract_keywords(user_input)

        for keyword in keywords:
            # Инициализация адаптивных порогов
            if keyword not in memory["learning_system"]["adaptive_thresholds"]:
                memory["learning_system"]["adaptive_thresholds"][keyword] = {
                    "importance_threshold": 3.0,
                    "mentions_count": 0,
                    "positive_mentions": 0
                }

            threshold_data = memory["learning_system"]["adaptive_thresholds"][keyword]
            threshold_data["mentions_count"] += 1

            if mood_change > 0:
                threshold_data["positive_mentions"] += 1

            # Адаптация порога (только вычисление, не использование)
            success_rate = (
                threshold_data["positive_mentions"] / threshold_data["mentions_count"]
                if threshold_data["mentions_count"] > 0 else 0
            )
            new_threshold = 5.0 - (success_rate * 4.0)
            threshold_data["importance_threshold"] = max(1.0, min(5.0, new_threshold))

    def get_memory_stats(self) -> Dict[str, Any]:
        """Возвращает статистику памяти (для отладки)"""
        try:
            memory = self._load_memory()

            # Топ-5 ключевых слов
            top_keywords = sorted(
                memory["interests_data"]["keyword_frequency"].items(),
                key=lambda x: x[1]["count"],
                reverse=True
            )[:5]

            return {
                "total_messages": memory["user_profile"]["conversation_stats"]["total_messages"],
                "unique_keywords": len(memory["interests_data"]["keyword_frequency"]),
                "top_keywords": [
                    {
                        "keyword": kw,
                        "count": data["count"],
                        "avg_mood": data.get("avg_mood", 0)
                    }
                    for kw, data in top_keywords
                ],
                "memory_mode": memory["system_info"]["mode"],
                "last_updated": memory["system_info"]["last_updated"]
            }

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка получения статистики памяти: {e}")
            return {}

    def _load_memory(self) -> Dict[str, Any]:
        """Загружает данные памяти из файла"""
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка загрузки памяти: {e}")
            return self._get_default_memory()

    def _save_memory(self, memory_data: Dict[str, Any]) -> bool:
        """Сохраняет данные памяти в файл"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка сохранения памяти: {e}")
            return False

    def _get_default_memory(self) -> Dict[str, Any]:
        """Возвращает память по умолчанию"""
        return {
            "system_info": {
                "version": "1.0",
                "created": datetime.now().isoformat(),
                "mode": "observation",
                "last_updated": datetime.now().isoformat()
            },
            "user_profile": {
                "basic_info": {},
                "conversation_stats": {
                    "total_messages": 0,
                    "conversation_count": 0,
                    "average_message_length": 0
                }
            },
            "interests_data": {
                "keyword_frequency": {},
                "topic_clusters": {},
                "emotional_weights": {}
            },
            "learning_system": {
                "adaptive_thresholds": {},
                "semantic_network": {},
                "clarification_history": {}
            }
        }

    def _analyze_interests_for_clarification(self, memory: Dict, user_input: str, mood_change: int):
        """Анализирует интересы для возможного уточнения (пассивно)"""
        keywords = self._extract_keywords(user_input)

        for keyword in keywords:
            kw_data = memory["interests_data"]["keyword_frequency"].get(keyword)
            if not kw_data:
                continue

            # Проверяем условия для уточнения (только вычисления, без действий)
            needs_clarification = self._check_clarification_needed(kw_data, keyword, memory)

            if needs_clarification and keyword not in memory["learning_system"]["clarification_history"]:
                # Сохраняем информацию о необходимости уточнения (пассивно)
                memory["learning_system"]["clarification_history"][keyword] = {
                    "detected_at": datetime.now().isoformat(),
                    "mention_count": kw_data["count"],
                    "mood_impact": kw_data["avg_mood"],
                    "clarification_asked": False,  # В пассивном режиме никогда не спрашиваем
                    "user_explanation": None
                }

                ella_thoughts.system_action(
                    "Обнаружена тема для уточнения (пассивно)",
                    [f"Тема: {keyword}", f"Упоминаний: {kw_data['count']}", f"Настроение: {kw_data['avg_mood']}"]
                )

    def _check_clarification_needed(self, kw_data: Dict, keyword: str, memory: Dict) -> bool:
        """Проверяет, требуется ли уточнение по теме (только логика)"""
        # Условия для уточнения (можно настраивать)
        conditions = [
            kw_data["count"] >= 2,  # Упоминалось минимум 2 раза
            kw_data["avg_mood"] > -5,  # Не вызывает сильных негативных эмоций
            len(keyword) > 3,  # Достаточно длинное слово
            keyword not in self._get_common_words(),  # Не common word
            keyword not in memory["learning_system"]["clarification_history"]  # Еще не уточняли
        ]

        return all(conditions)

    def _get_common_words(self) -> set:
        """Возвращает список common words для фильтрации"""
        return {
            "спасибо", "пожалуйста", "здравствуйте", "привет", "пока",
            "хорошо", "плохо", "нормально", "интересно", "понятно",
            "конечно", "возможно", "наверное", "точно", "абсолютно"
        }

    def _build_semantic_network(self, memory: Dict, user_input: str):
        """Строит семантические связи между словами (пассивно)"""
        keywords = self._extract_keywords(user_input)

        if len(keywords) < 2:
            return

        # Обновляем связи между всеми парами слов в сообщении
        for i, word1 in enumerate(keywords):
            for word2 in keywords[i + 1:]:
                if word1 != word2:
                    self._update_semantic_link(memory, word1, word2)

    def _update_semantic_link(self, memory: Dict, word1: str, word2: str):
        """Обновляет семантическую связь между двумя словами"""
        semantic_net = memory["learning_system"]["semantic_network"]

        # Инициализируем связи если нужно
        if word1 not in semantic_net:
            semantic_net[word1] = {}
        if word2 not in semantic_net:
            semantic_net[word2] = {}

        # Обновляем силу связи word1 -> word2
        if word2 in semantic_net[word1]:
            semantic_net[word1][word2] += 1
        else:
            semantic_net[word1][word2] = 1

        # Обновляем силу связи word2 -> word1 (симметрично)
        if word1 in semantic_net[word2]:
            semantic_net[word2][word1] += 1
        else:
            semantic_net[word2][word1] = 1

    def get_clarification_candidates(self) -> List[Dict]:
        """Возвращает темы, требующие уточнения (для будущего использования)"""
        try:
            memory = self._load_memory()
            clarification_history = memory["learning_system"]["clarification_history"]

            candidates = []
            for keyword, data in clarification_history.items():
                if not data.get("clarification_asked", False):
                    candidates.append({
                        "keyword": keyword,
                        "mention_count": data["mention_count"],
                        "mood_impact": data["mood_impact"],
                        "detected_at": data["detected_at"]
                    })

            return sorted(candidates, key=lambda x: x["mention_count"], reverse=True)

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка получения кандидатов для уточнения: {e}")
            return []

    def get_semantic_network_stats(self) -> Dict[str, Any]:
        """Возвращает статистику семантической сети (для отладки)"""
        try:
            memory = self._load_memory()
            semantic_net = memory["learning_system"]["semantic_network"]

            # Находим самые сильные связи
            strong_links = []
            for word1, connections in semantic_net.items():
                for word2, strength in connections.items():
                    if strength >= 2:  # Минимум 2 совместных упоминания
                        strong_links.append({
                            "words": f"{word1} - {word2}",
                            "strength": strength
                        })

            # Сортируем по силе связи
            strong_links.sort(key=lambda x: x["strength"], reverse=True)

            return {
                "total_words": len(semantic_net),
                "total_connections": sum(len(connections) for connections in semantic_net.values()) // 2,
                "strong_links": strong_links[:10],  # Топ-10 самых сильных связей
                "most_connected_words": sorted(
                    [(word, len(connections)) for word, connections in semantic_net.items()],
                    key=lambda x: x[1],
                    reverse=True
                )[:5]
            }

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка получения статистики семантической сети: {e}")
            return {}

    # Обновляем метод _passive_data_collection для использования новых функций:
    def _passive_data_collection(self, user_input: str, bot_response: str, mood_change: int) -> bool:
        """Пассивный сбор данных без влияния на диалог"""
        try:
            memory = self._load_memory()

            # Обновляем статистику
            memory["user_profile"]["conversation_stats"]["total_messages"] += 1
            memory["system_info"]["last_updated"] = datetime.now().isoformat()

            # Собираем базовые данные (не влияющие на диалог)
            self._collect_basic_metrics(memory, user_input, mood_change)
            self._analyze_keywords(memory, user_input, mood_change)
            self._update_learning_system(memory, user_input, mood_change)

            # 🔄 ДОБАВЛЯЕМ НОВЫЕ АНАЛИТИЧЕСКИЕ ФУНКЦИИ
            self._analyze_interests_for_clarification(memory, user_input, mood_change)
            self._build_semantic_network(memory, user_input)

            self._save_memory(memory)

            ella_thoughts.system_action(
                "Данные разговора записаны (пассивный режим)",
                [f"Сообщение: {user_input[:30]}...", f"Настроение: {mood_change}"]
            )
            return True

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка пассивного сбора данных: {e}")
            return False

    def remember_user_name(self, user_name: str, memory_debugger=None) -> bool:
        """Запоминает имя пользователя (пассивно)"""
        try:
            memory = self._load_memory()

            # Сохраняем имя в профиль
            memory["user_profile"]["basic_info"]["name"] = user_name
            memory["user_profile"]["basic_info"]["name_saved_at"] = datetime.now().isoformat()
            memory["system_info"]["last_updated"] = datetime.now().isoformat()

            self._save_memory(memory)

            ella_thoughts.system_action(
                "Имя пользователя сохранено в память (пассивно)",
                [f"Имя: {user_name}"]
            )

            # Логируем для отладки
            memory_debugger.log_memory_operation("name_saved", {
                "user_name": user_name,
                "timestamp": datetime.now().isoformat()
            })

            return True

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка сохранения имени в память: {e}")
            return False

    def get_user_name(self) -> Optional[str]:
        """Возвращает имя пользователя из памяти (если известно)"""
        try:
            memory = self._load_memory()
            name = memory["user_profile"]["basic_info"].get("name")
            if name:
                ella_thoughts.system_action("Имя пользователя извлечено из памяти", [f"Имя: {name}"])
            return name
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка получения имени из памяти: {e}")
            return None

# Глобальный экземпляр системы памяти
user_memory = UserMemorySystem()