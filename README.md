# Экзаменационный проект: Рефакторинг легаси-сервиса (Delivery Cost Calculator)

## Описание задачи
Прикладной сервис расчёта стоимости доставки с учётом тарифа (`standard`, `express`, `overnight`, `fragile`, `cold`), веса, дистанции, VIP-скидки, промокодов и НДС (12%).

## Структура проекта
- `v1/legacy_delivery.py` — исходная «грязная» монолитная версия (все 7 классических проблем).
- `v2/src/delivery/` — отрефакторенная версия:
  - `models.py` — dataclass-модели и enum `DeliveryType`.
  - `strategies.py` — паттерн **Стратегия (Strategy)** + словарь `TARIFF_REGISTRY`.
  - `repository.py` — слой хранения данных (in-memory + JSONL через контекстный менеджер `with`).
  - `service.py` — бизнес-логика без жёсткой привязки к `input()`/`print()`.
  - `main.py` — CLI-точка входа.
- `v2/tests/test_delivery.py` — 12 модульных тестов на `pytest`.
- `pyproject.toml` — конфигурация `ruff` (`E, F, I, UP, B, SIM, C90`) и `pytest`.
- `scripts/pre-commit` — скрипт Git-хука (Quality Gate).

## Таблица метрик «Было (v1) / Стало (v2)»

| Метрика | Было (v1) | Стало (v2) |
| :--- | :---: | :---: |
| Количество модулей | 1 монолит | 5 модулей |
| Максимальная цикломатическая сложность | высокая (длинная `if/elif`-цепочка в God-функции) | ≤ 6 (ограничено `max-complexity = 6` в Ruff) |
| Магические числа и строки | есть | устранены (константы и `Enum`) |
| Дублирование кода (DRY) | есть (`calculate_bulk_orders`) | устранено |
| Опасные конструкции Python | `history=[]`, голый `except:`, нет `with` | устранены |
| Аннотации типов (type hints) | нет | 100% в `v2/src` и `v2/tests` |
| Покрытие тестами (`pytest`) | 0 тестов | 12 тестов (позитивные, граничные, исключения) |
| Ошибки `ruff check` / `ruff format --check` | множество замечаний | 0 ошибок |

## Установка Quality Gate (`.git/hooks/pre-commit`)
```bash
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Запуск тестов и линтера
```bash
ruff check v2/src v2/tests
ruff format --check v2/src v2/tests
pytest -v
```

## Как оформить историю Git / GitHub для сдачи
1. Создайте репозиторий на GitHub и залейте первый коммит в `main` только с папкой `v1/` и `README.md`.
2. Создайте минимум **3 GitHub Issues**:
   - Issue #1: `Добавить страховочную сетку тестов (pytest)`
   - Issue #2: `Декомпозиция God-модуля v1 и внедрение паттерна Strategy`
   - Issue #3: `Настроить pyproject.toml (Ruff) и pre-commit хук`
3. Для каждого Issue создайте отдельную ветку (`git checkout -b feature/...`), выполните коммиты и влейте в `main` через **Pull Request**.
