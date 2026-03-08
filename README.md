# Voxio

Локальный TTS-сервис для macOS (Apple Silicon) с OpenAI-compatible API.

Доступные endpoints:

- `POST /v1/audio/speech`
- `GET /health`
- `GET /ready`

Цель MVP: один процесс, один backend (Qwen3/MLX), один голос и один выходной формат (`wav`), чтобы клиент мог сразу ходить в совместимый endpoint без дополнительной обвязки.

## Что внутри

- Внешнее имя модели в API: `qwen3-tts-0.6b`
- Backend: `mlx-audio`
- Синтез: только через MLX/Qwen, без fallback на системный TTS
- Выходной формат: `audio/wav`

## Требования

- macOS на Apple Silicon
- Python 3.12+
- Интернет при первом запуске, если модель нужно скачать

## Быстрый старт

Из корня репозитория:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
cp .env.example .env
```

Или через `make`:

```bash
make setup
```

## Запуск

Через `uvicorn`:

```bash
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Через модуль Python:

```bash
source .venv/bin/activate
python -m app.main
```

Через `make`:

```bash
make run
```

Полезные target-ы:

```bash
make venv
make deps
make env
make setup
```

## Проверка API

`health`:

```bash
curl -s http://127.0.0.1:8000/health
```

`ready`:

```bash
curl -s http://127.0.0.1:8000/ready
```

`speech`:

```bash
curl -s -X POST http://127.0.0.1:8000/v1/audio/speech \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-tts-0.6b",
    "input": "Привет, это тест",
    "voice": "default",
    "response_format": "wav",
    "speed": 1.0
  }' \
  --output out.wav
```

## Smoke test

```bash
source .venv/bin/activate
python scripts/smoke_test.py --base-url http://127.0.0.1:8000 --out out.wav --timeout 1800
```

Или:

```bash
make smoke
```

## Запуск как macOS service (`launchd`)

Установить и запустить сервис:

```bash
make install-service
```

Полезные команды:

```bash
make service-status
make service-logs
make stop-service
make start-service
make uninstall-service
```

`make gen-plist` генерирует plist в `~/Library/LaunchAgents/`, а логи сервиса пишет в каталог `./logs/`.

## Конфигурация через env

Используйте `.env.example` как шаблон для `.env`.

- `HOST`
- `PORT`
- `MODEL_NAME`
- `DEFAULT_VOICE`
- `LOG_LEVEL`
- `PRELOAD_MODEL`
- `MAX_INPUT_CHARS`
- `MLX_MODEL_REPO`
- `MLX_QWEN_VOICE`
- `MLX_LANGUAGE`

По коду значения по умолчанию такие:

- `MODEL_NAME=qwen3-tts-0.6b`
- `DEFAULT_VOICE=default`
- `LOG_LEVEL=INFO`
- `PRELOAD_MODEL=false`
- `MAX_INPUT_CHARS=2000`
- `MLX_MODEL_REPO=mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16`
- `MLX_QWEN_VOICE=serena`
- `MLX_LANGUAGE=Auto`

Примечание: в `.env.example` можно указать другой `MLX_MODEL_REPO`, например локальный каталог с моделью.

## Ограничения MVP

- Поддерживается только `response_format=wav`
- Поддерживается только `voice=default`
- Поддерживается только `model=qwen3-tts-0.6b`
- Один процесс, без очередей и распределения
- Без Wyoming
- Значение `speed` передается в MLX backend без дополнительной обработки
