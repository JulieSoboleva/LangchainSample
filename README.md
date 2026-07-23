# LangChain Literary Data Assistant

Небольшой агент на LangChain: загружает текст по URL, сохраняет его локально, считает слова кастомным инструментом и кратко резюмирует результат. В демо используется полная plain-text версия романа *The Great Gatsby* с Project Gutenberg.

## Как это работает

1. **`fetch_text_from_url`** скачивает документ, кладёт полный текст в `_last_fetched_text` и возвращает модели только превью (~1500 символов) и размер файла.
2. **`count_words_in_text`** при пустом аргументе `text` считает слова по сохранённому документу — модели не нужно передавать весь текст книги обратно в инструмент.
3. Агент (`create_agent`) вызывает инструменты, опирается на их результаты и отвечает пользователю. Состояние диалога хранится в памяти через `InMemorySaver` (thread_id: `great-gatsby-lc`).

Модель: `openai:gpt-4o-mini` через `init_chat_model` (поддерживается OpenAI-совместимый `base_url`).

## Возможности

- **`fetch_text_from_url`** — загрузка текста по URL и сохранение для дальнейшего анализа
- **`count_words_in_text`** — подсчёт слов в последнем загруженном документе (или в коротком переданном тексте)
- Чекпоинтер диалога в памяти (`InMemorySaver`)
- Системный промпт запрещает угадывать числа и вставлять полный текст в аргументы инструментов

## Требования

- Python 3.10+
- API-ключ, совместимый с OpenAI (можно указать свой `base_url`, например прокси)

## Установка

1. Создайте и активируйте виртуальное окружение:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

2. Установите зависимости:

```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` в корне проекта:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
```

`OPENAI_BASE_URL` можно не указывать при работе с официальным endpoint OpenAI; задайте его при использовании прокси или совместимого провайдера.

## Запуск

```bash
python main.py
```

Скрипт просит агента:

1. Загрузить *The Great Gatsby* с Project Gutenberg (`https://www.gutenberg.org/files/64317/64317-0.txt`)
2. Посчитать слова через `count_words_in_text` **без** передачи полного текста книги
3. Сообщить результат и кратко описать книгу одним предложением

Ответ печатается из последнего сообщения агента (`content` или `content_blocks`).

## Структура проекта

```
.
├── main.py             # Агент, инструменты и демо-вызов
├── requirements.txt    # Зависимости Python
├── .env                # API-ключи (не коммитится)
├── .gitignore
└── README.md
```

## Зависимости

- `langchain`
- `langchain-openai`
- `python-dotenv`

`langgraph` (для `InMemorySaver`) подтягивается вместе с `langchain`.
