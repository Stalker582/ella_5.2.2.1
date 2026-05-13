# ==================== core/backup_restore.py ====================
import filecmp
import shutil
from pathlib import Path
from typing import List, Tuple

from config import config
from core.logger import ella_thoughts

BACKUP_ITEMS = {
    "root_files": ["Ella.py", "config.py", "Version.txt"],
    "directories": ["scripts", "core"]
}

ALLOWED_EXTENSIONS = {".py"}

# Файлы, которые нельзя перезаписывать, если они уже существуют (только восстанавливать при полном отсутствии)
NEVER_OVERWRITE_FILES = ["config.py"]


def get_project_root() -> Path:
    """Корень проекта – папка, где лежат Ella.py и config.py"""
    return Path(__file__).resolve().parent.parent


def get_reserve_dir() -> Path:
    return config.paths.base_dir / "Reserve_ella"


def is_backup_valid() -> bool:
    """Проверяет, существует ли резервная копия и не пуста ли она"""
    reserve_dir = get_reserve_dir()
    if not reserve_dir.exists():
        return False
    # Проверяем наличие хотя бы одного ожидаемого файла
    root = get_project_root()
    for name in BACKUP_ITEMS["root_files"]:
        if (reserve_dir / name).exists():
            return True
    for dir_name in BACKUP_ITEMS["directories"]:
        if (reserve_dir / dir_name).exists():
            return True
    return False


def collect_source_files() -> List[Path]:
    """Список оригинальных файлов, которые должны быть в резерве (только существующие)"""
    files = []
    root = get_project_root()
    for name in BACKUP_ITEMS["root_files"]:
        p = root / name
        if p.exists():
            files.append(p)
    for dir_name in BACKUP_ITEMS["directories"]:
        dir_path = root / dir_name
        if dir_path.exists():
            for py_file in dir_path.glob("*.py"):
                if "__pycache__" not in str(py_file):
                    files.append(py_file)
    return files


def create_backup() -> bool:
    """Создаёт резервную копию (полностью перезаписывает)"""
    ella_thoughts.begin_operation("Создание резервной копии файлов")
    reserve_dir = get_reserve_dir()
    root = get_project_root()
    try:
        if reserve_dir.exists():
            shutil.rmtree(reserve_dir)
        reserve_dir.mkdir(parents=True, exist_ok=True)

        for name in BACKUP_ITEMS["root_files"]:
            src = root / name
            if src.exists():
                shutil.copy2(src, reserve_dir / name)

        for dir_name in BACKUP_ITEMS["directories"]:
            src_dir = root / dir_name
            if not src_dir.exists():
                continue
            dst_dir = reserve_dir / dir_name
            dst_dir.mkdir(exist_ok=True)
            for py_file in src_dir.glob("*.py"):
                if "__pycache__" in str(py_file):
                    continue
                shutil.copy2(py_file, dst_dir / py_file.name)

        ella_thoughts.end_operation("Создание резервной копии", "Успешно")
        return True
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка создания копии: {e}")
        return False


def compare_files(file1: Path, file2: Path) -> bool:
    if not file1.exists() or not file2.exists():
        return False
    try:
        return filecmp.cmp(file1, file2, shallow=False)
    except:
        return False


def restore_missing_files() -> List[str]:
    """
    Восстанавливает файлы, которые есть в резерве, но отсутствуют в оригинале.
    Для NEVER_OVERWRITE_FILES – только если файл полностью отсутствует.
    Возвращает список восстановленных файлов.
    """
    restored = []
    reserve_dir = get_reserve_dir()
    root = get_project_root()
    if not reserve_dir.exists():
        return restored

    # Проходим по всем резервным файлам (рекурсивно по .py и корневым)
    for file_in_reserve in reserve_dir.rglob("*"):
        if file_in_reserve.is_dir():
            continue
        # Относительный путь внутри резервной копии
        rel = file_in_reserve.relative_to(reserve_dir)
        original = root / rel
        if original.exists():
            continue
        # Файл отсутствует – нужно восстановить
        # Проверяем, не запрещён ли он к восстановлению при отсутствии? Нет, запрет только на перезапись.
        try:
            original.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_in_reserve, original)
            restored.append(str(rel))
            ella_thoughts.system_action(f"Восстановлен отсутствующий файл: {rel}")
        except Exception as e:
            ella_thoughts.error_occurred(f"Ошибка восстановления {rel}: {e}")
    return restored


def check_and_restore_files() -> Tuple[bool, str]:
    """
    Проверяет целостность файлов и восстанавливает:
    - отсутствующие файлы
    - отличающиеся файлы (кроме NEVER_OVERWRITE_FILES, если они уже существуют)
    - удаляет лишние .py файлы (только если резерв не пуст)
    """
    ella_thoughts.begin_operation("Проверка целостности файлов")
    reserve_dir = get_reserve_dir()
    root = get_project_root()

    # Если резервной копии нет или она пуста – создаём её и выходим
    if not is_backup_valid():
        ella_thoughts.decision("Резервная копия отсутствует или пуста, создаём новую")
        success = create_backup()
        if success:
            ella_thoughts.end_operation("Проверка", "Резервная копия создана")
            return True, "ok"
        else:
            ella_thoughts.end_operation("Проверка", "Ошибка создания резервной копии")
            return False, "error"

    # 1. Сначала восстанавливаем отсутствующие файлы (это критично)
    restored_missing = restore_missing_files()
    if restored_missing:
        ella_thoughts.system_action(f"Восстановлено отсутствующих файлов: {len(restored_missing)}")

    # 2. Теперь проверяем существующие файлы на различия
    original_files = collect_source_files()
    need_restore = False
    files_to_restore = []

    for orig in original_files:
        rel = orig.relative_to(root)
        backup = reserve_dir / rel
        if not backup.exists():
            ella_thoughts.decision(f"Файл {rel} отсутствует в резерве, пропускаем")
            continue
        # Сравниваем содержимое
        if not compare_files(orig, backup):
            # Проверяем, можно ли перезаписывать
            if rel.name in NEVER_OVERWRITE_FILES:
                ella_thoughts.decision(f"Файл {rel} изменён, но перезапись запрещена (пропускаем)")
                continue
            else:
                ella_thoughts.decision(f"Файл {rel} отличается, требуется восстановление")
                need_restore = True
                files_to_restore.append((orig, backup, rel))

    # 3. Удаляем лишние .py файлы (которых нет в резерве)
    all_original_py = []
    for dir_name in BACKUP_ITEMS["directories"]:
        dir_path = root / dir_name
        if dir_path.exists():
            all_original_py.extend(dir_path.glob("*.py"))
    for root_file in BACKUP_ITEMS["root_files"]:
        p = root / root_file
        if p.exists() and p.suffix == ".py":
            all_original_py.append(p)

    extra_files = []
    for orig_py in all_original_py:
        rel = orig_py.relative_to(root)
        backup_py = reserve_dir / rel
        if not backup_py.exists():
            extra_files.append(orig_py)
            ella_thoughts.decision(f"Лишний файл {rel} будет удалён")
            need_restore = True

    if not need_restore and not restored_missing:
        ella_thoughts.end_operation("Проверка", "Все файлы в порядке")
        return True, "ok"

    # 4. Выполняем восстановление
    ella_thoughts.begin_operation("Восстановление файлов из резервной копии")
    try:
        # Удаляем лишние
        for extra in extra_files:
            extra.unlink()
            ella_thoughts.system_action(f"Удалён лишний файл {extra.relative_to(root)}")

        # Перезаписываем отличающиеся
        for orig, backup, rel in files_to_restore:
            shutil.copy2(backup, orig)
            ella_thoughts.system_action(f"Восстановлен изменённый файл {rel}")

        ella_thoughts.end_operation("Восстановление", "Успешно")
        return True, "restored"
    except Exception as e:
        ella_thoughts.error_occurred(f"Ошибка восстановления: {e}")
        return False, "error"