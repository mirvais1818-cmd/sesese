# Экзаменационный проект: Рефакторинг легаси-сервиса (Delivery Cost Calculator)

![CI](https://github.com/mirvais1818-cmd/sesese/actions/workflows/ci.yml/badge.svg)

## Описание задачи
Прикладной сервис расчёта стоимости доставки с учётом тарифа (`standard`, `express`, `overnight`, `fragile`, `cold`), веса, дистанции, VIP-скидки, промокодов и НДС (12%).

## Структура проекта
- `v1/legacy_delivery.py` — исходная «грязная» монолитная версия (все 7 классических проблем).
- `v2/src/delivery/` — отрефакторенная версия:
  - `models.py` — dataclass-модели и enum `DeliveryType`.
  - `strategies.py` — паттерн **Стратегия (Strategy)** + словарь `TARIFF_REGISTRY`.
  - `repository.py` — слой хранения данных (in-memory + JSONL через контекстный менеджер `with`).
  - `service.py` — бизнес-логика без жёсткой привязки к `input()`/`print()` (Dependency Injection + строгая типизация).
  - `main.py` — CLI-точка входа с обработкой ошибок ввода.
- `v2/tests/test_delivery.py` — 14 тестовых функций (17 параметризованных кейсов) на `pytest`.
- `.github/workflows/ci.yml` — GitHub Actions CI (`ruff check`, `ruff format --check`, `pytest` на Python 3.10 и 3.12).
- `pyproject.toml` — конфигурация зависимостей, `ruff` (`E, F, I, UP, B, SIM, C90`) и `pytest`.
- `scripts/pre-commit` — скрипт Git-хука (локальный Quality Gate).

## Таблица метрик «Было (v1) / Стало (v2)»

| Метрика | Было (v1) | Стало (v2) |
| :--- | :---: | :---: |
| Количество модулей | 1 монолит | 5 модулей |
| Максимальная цикломатическая сложность | высокая (длинная `if/elif`-цепочка в God-функции) | ≤ 6 (ограничено `max-complexity = 6` в Ruff) |
| Магические числа и строки | есть | устранены (константы и `Enum`) |
| Дублирование кода (DRY) | есть (`calculate_bulk_orders`) | устранено (единая точка расчёта `DeliveryService.calculate_order`) |
| Опасные конструкции Python | `history=[]`, голый `except:`, нет `with` | устранены |
| Аннотации типов (type hints) | нет | 100% в `v2/src` и `v2/tests` |
| Покрытие тестами (`pytest`) | 0 тестов | 17 кейсов (позитивные, граничные, исключения, репозиторий) |
| CI (GitHub Actions) | нет | `ruff check`, `ruff format --check`, `pytest` (Python 3.10 / 3.12) |
| Ошибки `ruff check` / `ruff format --check` | множество замечаний | 0 ошибок |

## Установка зависимостей и Quality Gate
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest ruff

cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Запуск приложения и проверок
```bash
# Интерактивный CLI (v2)
PYTHONPATH=v2/src python -m delivery.main

# Легаси CLI (v1)
python v1/legacy_delivery.py

# Линтер, форматтер и тесты
ruff check v2/src v2/tests
ruff format --check v2/src v2/tests
pytest -v
```
