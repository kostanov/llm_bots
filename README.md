# llm-bots

Два Telegram-бота для общения с LLM на базе [aiogram](https://docs.aiogram.dev/) и [OpenAI SDK](https://github.com/openai/openai-python).

| Бот | Каталог | Память |
|-----|---------|--------|
| **Winnie-the-Pooh** | `winnie/` | нет — каждый запрос независим |
| **Piglet** | `piglet/` | да — `dict[user_id → list[{"question","answer"}]]`; LLM отвечает JSON `theses` + `message` (в чат только `message`, тезисы в лог) |

Модули ботов устроены одинаково (`config`, `llm`, `bot`, `main`), лежат в отдельных каталогах и **не импортируют** код друг друга.

## Настройка

1. Скопируйте пример окружения и заполните значения:

```bash
cp .env.example .env
```

2. Обязательные переменные: `WINNIE_BOT_TOKEN`, `PIGLET_BOT_TOKEN`, `OPENAI_API_KEY`.

3. Для [ProxyAPI](https://proxyapi.ru): укажите `OPENAI_BASE_URL`, например `https://api.proxyapi.ru/openai/v1`.

4. Для локального эмулятора Telegram API (опционально):

- `BOT_BASE_URL` — базовый URL API, например `http://127.0.0.1:8081`
- `BOT_BASE_FILE_URL` — URL для файлов (если отличается от `BOT_BASE_URL`)

Некоторые эмуляторы не реализуют `sendChatAction` (индикатор «печатает…») — бот продолжит работу без него.

## Запуск

```bash
just winnie   # бот без памяти
just piglet   # бот с короткой памятью
```

Команды `/start`, `/help`; у Piglet ещё `/clear` — сброс истории для пользователя.

Piglet запрашивает у модели JSON: `theses` (список тезисов диалога) и `message` (текст в чат). Тезисы пишутся в консоль (`INFO`), пользователь их не видит. После каждого ответа тезисы сохраняются в `db.sqlite3` (таблица `theses`: `user_id`, `thesis_id`, `thesis_text`); при следующем запросе все тезисы пользователя подставляются в системный промпт. `/clear` очищает и память, и тезисы в БД.

## Скриншоты Piglet

### Короткая память

![Piglet: короткая память — чат](<screenshots/piglet с короткой памятью.png>)

### Память и тезисы в логе

![Piglet: память и тезисы — чат](<screenshots/piglet с памятью и тезисами - chat.png>)

![Piglet: память и тезисы — лог](<screenshots/piglet с памятью и тезисами - log.png>)

### Память, тезисы и SQLite

![Piglet: тезисы в БД — чат](<screenshots/piglet с памятью и тезисами в бд - chat.png>)

![Piglet: тезисы в БД — лог](<screenshots/piglet с памятью и тезисами в бд - log.png>)

### Очистка `/clear`

![Piglet: /clear — чат](<screenshots/piglet очистка памяти и тезисов в бд - chat.png>)

![Piglet: /clear — лог](<screenshots/piglet очистка памяти и тезисов в бд - log.png>)

## Разработка

```bash
just lint
just fix
just format
```

## Структура

```
winnie/
  config.py   # .env
  llm.py      # OpenAI chat
  bot.py      # aiogram handlers
  main.py
piglet/
  config.py
  memory.py   # контекст по user_id
  db.py       # SQLite, таблица theses
  llm.py
  bot.py
  main.py
```
