# Лабораторна робота №6. Автоматизоване тестування Python-програм

Варіант 3 — інтернет-магазин. Дербаль Олександр, ФеП-33.

## Запуск на Windows
Розпакуйте Lab_06.zip. У папці Lab_06 відкрийте cmd. Потрібен Python 3.12 та
інтернет для першого встановлення залежностей. Тести виконуються локально.

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -e ".[dev]"
python -m pytest -q
```

Для Linux або macOS перші дві команди замініть на python3.12 -m venv .venv
і source .venv/bin/activate. У PyCharm виберіть інтерпретатор .venv,
запускач pytest та робочу папку Lab_06.

## Команди для захисту
Кожну команду запускайте окремо з кореня проєкту.

```bat
python -m pytest -q -m "not integration"
python -m pytest -q -m integration
python -m pytest -v tests/unit/test_products.py
python -m pytest -v tests/unit/test_dependencies.py::test_pricing_failure
python -m pytest -v tests/integration/test_pipeline.py::test_pipeline
python -m pytest -q -k boolean_cannot
python -m pytest -q --cov=src --cov-branch --cov-report=term-missing --cov-report=html
python -m mypy src
```

Повторний запуск покриття формує htmlcov/index.html. Збережений звіт міститься
в reports/htmlcov/index.html, початкові показники — у reports/before.json.
Поріг сукупного покриття 80 % налаштований у pyproject.toml.
Результат перевірки на Python 3.12.16, pytest 9.2.0, pytest-cov 7.1.0,
coverage 7.18.0 та pytest-asyncio 1.5.0 — 132 успішні випадки, 0 помилок.

## Досліди
```bat
python -m pytest -q experiments/test_examples.py
python experiments/probes.py
```

Перший запуск демонструє два тести знижки. Другий створює окремі тимчасові
файли з навмисною помилкою та нестабільним тестом. У його виведенні очікуються
failed. У робочому наборі tests цих дослідів немає. Кількість випадкових
відмов змінюється. Результати зафіксованого запуску є в reports/probes.txt.
Для перевірки ізоляції тричі запустіть test_pipeline вказаною вище командою.
У тесті перед записом перевіряється відсутність файла.

## Структура
- tests/conftest.py — спільні фікстури. tests/unit — каталог, ціни, зовнішні
  залежності та конфігурація. tests/integration — імпорт, експорт, команди.
- Тести попередніх робіт у корені tests також запускаються через pytest.
- src/domain_app — склад, кошик, знижки та асинхронний постачальник.
- src/reliable_importer — CSV, YAML і JSON. Змінна STORE_MIN_STOCK має
  пріоритет над minimum_stock. Перед кожним тестом її ізольовано.
- src/online_store, src/stream_processor — меню та обробка потоків.

Для огляду історії ЛР №6 виконайте git log --oneline 72d623b..HEAD.
Репозиторій origin — https://github.com/OlexandrDerbal/Lab_06.git.
