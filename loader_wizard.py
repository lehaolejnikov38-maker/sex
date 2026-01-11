#!/usr/bin/env python3
"""Simple download wizard with optional checksum verification."""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.request


def _prompt(text: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        value = input(f"{text}{suffix}: ").strip()
        if value:
            return value
        if default is not None:
            return default
        print("Значение обязательно.")


def _menu_choice() -> str:
    print("\nВыберите действие:")
    print("  1. Установить")
    print("  2. Деинсталлировать")
    print("  0. Отмена")
    while True:
        choice = input("Введите номер: ").strip()
        if choice in {"0", "1", "2"}:
            return choice
        print("Пожалуйста, выберите 0, 1 или 2.")


def _progress_hook() -> callable:
    last_percent = {"value": -1}

    def hook(blocks: int, block_size: int, total_size: int) -> None:
        if total_size <= 0:
            return
        downloaded = blocks * block_size
        percent = int(downloaded * 100 / total_size)
        if percent != last_percent["value"]:
            print(f"Загрузка: {percent}%", end="\r", flush=True)
            last_percent["value"] = percent

    return hook


def download(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    print(f"Скачивание {url} -> {dest}")
    urllib.request.urlretrieve(url, dest, _progress_hook())
    print("\nГотово.")


def sha256sum(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_checksum(path: str, expected: str) -> bool:
    actual = sha256sum(path)
    if actual.lower() == expected.lower():
        print("Контрольная сумма совпала.")
        return True
    print("Контрольная сумма не совпала.")
    print(f"Ожидалось: {expected}")
    print(f"Получено:  {actual}")
    return False


def run_install() -> int:
    url = _prompt("Введите URL")
    dest = _prompt("Куда сохранить", "downloaded.file")
    checksum = _prompt("SHA256 (опционально)", "").strip()

    download(url, dest)

    if checksum:
        if not verify_checksum(dest, checksum):
            return 2
    return 0


def run_uninstall() -> int:
    target = _prompt("Файл для удаления", "downloaded.file")
    if os.path.exists(target):
        os.remove(target)
        print("Файл удалён.")
        return 0
    print("Файл не найден.")
    return 1


def run_interactive() -> int:
    print("Мастер загрузки")
    choice = _menu_choice()
    if choice == "1":
        return run_install()
    if choice == "2":
        return run_uninstall()
    print("Отмена.")
    return 0


def run_args(args: argparse.Namespace) -> int:
    download(args.url, args.output)
    if args.sha256 and not verify_checksum(args.output, args.sha256):
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Мастер загрузки")
    parser.add_argument("--url", help="URL для загрузки")
    parser.add_argument("--output", help="Файл назначения")
    parser.add_argument("--sha256", help="Проверка SHA256")
    args = parser.parse_args()

    if args.url and args.output:
        return run_args(args)
    if args.url or args.output or args.sha256:
        parser.error("Используйте --url и --output вместе или запустите без аргументов.")
    return run_interactive()


if __name__ == "__main__":
    sys.exit(main())
