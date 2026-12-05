#!/usr/bin/env python3
"""
sort_files.py — разбор папки: раскладывает файлы по подпапкам по типу.

Рутинная операция "до": вручную раскидывать файлы из папки загрузок — 10–15 минут в неделю.
Рутинная операция "после": одна команда, 2 секунды.

Запуск:
    python sort_files.py ~/Downloads           # реально раскладывает
    python sort_files.py ~/Downloads --dry-run # только показать план, ничего не трогать
"""
import argparse
import shutil
from pathlib import Path

CATEGORIES = {
    "01_Изображения": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic"},
    "02_Документы":   {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".csv"},
    "03_Архивы":      {".zip", ".rar", ".7z", ".tar", ".gz"},
    "04_Видео":       {".mp4", ".mkv", ".mov", ".avi"},
    "05_Аудио":       {".mp3", ".wav", ".flac", ".m4a"},
    "06_Код":         {".py", ".js", ".html", ".css", ".json", ".ipynb"},
}
UNKNOWN = "99_Прочее"


def category_for(suffix: str) -> str:
    for cat, exts in CATEGORIES.items():
        if suffix.lower() in exts:
            return cat
    return UNKNOWN


def unique_path(dest: Path) -> Path:
    """Если файл с таким именем уже есть — добавляет счётчик: отчет (1).pdf"""
    if not dest.exists():
        return dest
    i = 1
    while True:
        cand = dest.with_name(f"{dest.stem} ({i}){dest.suffix}")
        if not cand.exists():
            return cand
        i += 1


def sort_folder(folder: Path, dry_run: bool = False) -> list:
    moved = []
    for f in sorted(folder.iterdir()):
        if f.is_dir() or f.name.startswith("."):
            continue
        target_dir = folder / category_for(f.suffix)
        dest = unique_path(target_dir / f.name)
        moved.append((f, dest))
        if not dry_run:
            target_dir.mkdir(exist_ok=True)
            shutil.move(str(f), str(dest))
    return moved


def main() -> None:
    parser = argparse.ArgumentParser(description="Разложить файлы в папке по типам")
    parser.add_argument("folder", type=Path, help="какую папку разобрать")
    parser.add_argument("--dry-run", action="store_true", help="показать план без перемещения")
    args = parser.parse_args()

    if not args.folder.is_dir():
        raise SystemExit(f"Папка не найдена: {args.folder}")

    moved = sort_folder(args.folder, dry_run=args.dry_run)
    if not moved:
        print("Папка уже чистая — файлов нет.")
        return

    mode = "ПЛАН (ничего не перемещено)" if args.dry_run else "ПЕРЕМЕЩЕНО"
    print(f"{mode}: {len(moved)} шт.")
    for src, dest in moved:
        print(f"  {src.name}  ->  {dest.relative_to(args.folder)}")


if __name__ == "__main__":
    main()
