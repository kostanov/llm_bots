# Список доступных команд (по умолчанию)
default:
    @just --list

# Бот Winnie (без памяти)
winnie:
    uv run python -m winnie.main

# Бот Piglet (с короткой памятью)
piglet:
    uv run python -m piglet.main

# Линтинг
lint:
    uv run ruff check

# Линтинг с автоисправлением
fix:
    uv run ruff check --fix

# Форматирование кода
format:
    uv run ruff format
