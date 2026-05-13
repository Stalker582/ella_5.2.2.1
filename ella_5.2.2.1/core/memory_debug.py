# ==================== core/memory_debug.py ====================
import json
from datetime import datetime
from typing import Dict, Any, List

from config import config
from core.logger import ella_thoughts
from core.memory_system import user_memory


class MemoryDebugger:
    """Утилиты для отладки и мониторинга системы памяти"""

    def __init__(self):
        self.debug_file = config.paths.log_dir / "memory_debug.log"

    def log_memory_operation(self, operation: str, details: Dict[str, Any]):
        """Логирует операции памяти для отладки"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = {
                "timestamp": timestamp,
                "operation": operation,
                "details": details,
                "memory_stats": user_memory.get_memory_stats()
            }

            with open(self.debug_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка логирования памяти: {e}")

    def get_detailed_memory_analysis(self) -> Dict[str, Any]:
        """Возвращает детальный анализ состояния памяти"""
        try:
            memory_stats = user_memory.get_memory_stats()
            clarification_candidates = user_memory.get_clarification_candidates()
            semantic_stats = user_memory.get_semantic_network_stats()

            analysis = {
                "timestamp": datetime.now().isoformat(),
                "basic_stats": memory_stats,
                "learning_analysis": {
                    "clarification_candidates_count": len(clarification_candidates),
                    "top_candidates": clarification_candidates[:5],
                    "semantic_network_analysis": semantic_stats
                },
                "interest_analysis": self._analyze_interests_evolution(),
                "system_health": self._check_memory_health()
            }

            return analysis

        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка анализа памяти: {e}")
            return {}

    def _analyze_interests_evolution(self) -> Dict[str, Any]:
        """Анализирует эволюцию интересов пользователя"""
        try:
            memory = user_memory._load_memory()
            keywords = memory["interests_data"]["keyword_frequency"]

            if not keywords:
                return {"status": "no_data", "message": "Пока недостаточно данных для анализа"}

            # Анализ самых стабильных интересов
            stable_interests = []
            trending_interests = []

            for keyword, data in keywords.items():
                mention_count = data["count"]
                first_mentioned = datetime.fromisoformat(data["first_mentioned"])
                last_mentioned = datetime.fromisoformat(data["last_mentioned"])

                days_since_first = (datetime.now() - first_mentioned).days
                days_since_last = (datetime.now() - last_mentioned).days

                interest_data = {
                    "keyword": keyword,
                    "total_mentions": mention_count,
                    "days_active": days_since_first,
                    "mentions_per_day": mention_count / max(1, days_since_first),
                    "avg_mood_impact": data.get("avg_mood", 0)
                }

                # Стабильный интерес: упоминается долго и регулярно
                if days_since_first >= 2 and days_since_last <= 1:
                    stable_interests.append(interest_data)

                # Трендовый интерес: много упоминаний за короткое время
                if mention_count >= 3 and days_since_first <= 1:
                    trending_interests.append(interest_data)

            # Сортируем по разным критериям
            stable_interests.sort(key=lambda x: x["total_mentions"], reverse=True)
            trending_interests.sort(key=lambda x: x["mentions_per_day"], reverse=True)

            return {
                "total_interests": len(keywords),
                "stable_interests": stable_interests[:5],
                "trending_interests": trending_interests[:5],
                "most_positive_interests": sorted(
                    [{"keyword": k, "avg_mood": v.get("avg_mood", 0)}
                     for k, v in keywords.items() if v.get("avg_mood", 0) > 0],
                    key=lambda x: x["avg_mood"],
                    reverse=True
                )[:5],
                "most_negative_interests": sorted(
                    [{"keyword": k, "avg_mood": v.get("avg_mood", 0)}
                     for k, v in keywords.items() if v.get("avg_mood", 0) < 0],
                    key=lambda x: x["avg_mood"]
                )[:5]
            }

        except Exception as e:
            return {"error": str(e)}

    def _check_memory_health(self) -> Dict[str, Any]:
        """Проверяет здоровье системы памяти"""
        try:
            memory = user_memory._load_memory()
            stats = user_memory.get_memory_stats()

            health_indicators = {
                "memory_file_exists": user_memory.memory_file.exists(),
                "memory_file_size_kb": user_memory.memory_file.stat().st_size / 1024,
                "data_integrity": self._check_data_integrity(memory),
                "learning_progress": self._assess_learning_progress(memory),
                "storage_efficiency": self._check_storage_efficiency(memory)
            }

            # Оценка общего здоровья
            health_score = 0
            if health_indicators["memory_file_exists"]:
                health_score += 25
            if health_indicators["data_integrity"]["is_valid"]:
                health_score += 25
            if health_indicators["learning_progress"]["has_learning"]:
                health_score += 25
            if health_indicators["storage_efficiency"]["is_efficient"]:
                health_score += 25

            health_indicators["overall_health_score"] = health_score
            health_indicators["health_status"] = (
                "excellent" if health_score >= 90 else
                "good" if health_score >= 70 else
                "fair" if health_score >= 50 else
                "poor"
            )

            return health_indicators

        except Exception as e:
            return {"error": str(e)}

    def _check_data_integrity(self, memory: Dict) -> Dict[str, Any]:
        """Проверяет целостность данных памяти"""
        required_sections = ["system_info", "user_profile", "interests_data", "learning_system"]
        missing_sections = [section for section in required_sections if section not in memory]

        return {
            "is_valid": len(missing_sections) == 0,
            "missing_sections": missing_sections,
            "total_keywords": len(memory.get("interests_data", {}).get("keyword_frequency", {})),
            "last_update": memory.get("system_info", {}).get("last_updated", "unknown")
        }

    def _assess_learning_progress(self, memory: Dict) -> Dict[str, Any]:
        """Оценивает прогресс обучения системы"""
        learning_data = memory.get("learning_system", {})
        adaptive_thresholds = learning_data.get("adaptive_thresholds", {})
        semantic_network = learning_data.get("semantic_network", {})
        clarification_history = learning_data.get("clarification_history", {})

        return {
            "has_learning": len(adaptive_thresholds) > 0,
            "adaptive_thresholds_count": len(adaptive_thresholds),
            "semantic_network_size": len(semantic_network),
            "clarification_candidates": len(clarification_history),
            "learning_activity": "active" if len(adaptive_thresholds) >= 3 else "developing"
        }

    def _check_storage_efficiency(self, memory: Dict) -> Dict[str, Any]:
        """Проверяет эффективность хранения данных"""
        total_keywords = len(memory.get("interests_data", {}).get("keyword_frequency", {}))
        total_messages = memory.get("user_profile", {}).get("conversation_stats", {}).get("total_messages", 0)

        # Эффективность: сколько ключевых слов на сообщение
        efficiency_ratio = total_keywords / max(1, total_messages)

        return {
            "is_efficient": 0.1 <= efficiency_ratio <= 2.0,  # разумный диапазон
            "keywords_per_message": efficiency_ratio,
            "data_density": "high" if efficiency_ratio > 1.0 else "medium" if efficiency_ratio > 0.3 else "low"
        }

    def generate_memory_report(self) -> str:
        """Генерирует текстовый отчет о состоянии памяти"""
        analysis = self.get_detailed_memory_analysis()

        if not analysis:
            return "Не удалось сгенерировать отчет о памяти"

        report_lines = [
            "📊 ОТЧЕТ СИСТЕМЫ ПАМЯТИ",
            "=" * 50,
            f"Время отчета: {analysis['timestamp']}",
            "",
            "📈 ОСНОВНЫЕ МЕТРИКИ:",
            f"• Сообщений обработано: {analysis['basic_stats'].get('total_messages', 0)}",
            f"• Уникальных интересов: {analysis['basic_stats'].get('unique_keywords', 0)}",
            f"• Тем для уточнения: {analysis['learning_analysis']['clarification_candidates_count']}",
            "",
            "🔍 ТОП-5 ИНТЕРЕСОВ:"
        ]

        # Добавляем топ интересы
        for i, interest in enumerate(analysis['basic_stats'].get('top_keywords', [])[:5], 1):
            report_lines.append(
                f"  {i}. {interest['keyword']} "
                f"(упоминаний: {interest['count']}, "
                f"настроение: {interest['avg_mood']:+.1f})"
            )

        report_lines.extend([
            "",
            "🧠 СЕМАНТИЧЕСКАЯ СЕТЬ:",
            f"• Всего слов: {analysis['learning_analysis']['semantic_network_analysis'].get('total_words', 0)}",
            f"• Всего связей: {analysis['learning_analysis']['semantic_network_analysis'].get('total_connections', 0)}",
        ])

        # Добавляем сильные связи
        strong_links = analysis['learning_analysis']['semantic_network_analysis'].get('strong_links', [])
        if strong_links:
            report_lines.append("• Сильные связи:")
            for link in strong_links[:3]:
                report_lines.append(f"  - {link['words']} (сила: {link['strength']})")

        report_lines.extend([
            "",
            "❤️ ЗДОРОВЬЕ СИСТЕМЫ:",
            f"• Общий балл: {analysis['system_health'].get('overall_health_score', 0)}/100",
            f"• Статус: {analysis['system_health'].get('health_status', 'unknown')}",
            f"• Целостность данных: {'✓' if analysis['system_health'].get('data_integrity', {}).get('is_valid') else '✗'}",
        ])

        return "\n".join(report_lines)


# Глобальный экземпляр дебаггера
memory_debugger = MemoryDebugger()