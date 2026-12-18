# Отчёт по лабораторной работе «Статический анализ и линтеры»

**Студент:** Багандов
**Репозиторий:** https://github.com/Banyatro/lint-lab-bagandov
**Инструменты:** ruff 0.6.9, mypy 1.11.2, bandit 1.7.10, pytest 8.3.3, GitHub Actions

---

## 1. Что сделано (кратко)

1. Зафиксирован baseline: выводы четырёх инструментов на исходном коде сохранены в `reports/*-baseline.txt`.
2. Проблемы классифицированы (раздел 3, 24 строки) и исправлены по чек-листу шага 3 (раздел 4).
3. Расширена конфигурация: +5 семейств правил ruff, per-file-ignores с пояснениями, mypy `strict = true` для `src/` (раздел 6).
4. Ложные срабатывания подавлены точечно с обоснованиями (раздел 7).
5. CI `.github/workflows/lint.yml` зелёный; продемонстрированы «красная» и «зелёная» сборки (раздел 9).
6. Тесты расширены с 4 до 13, включая регресс-тесты на исправленные дефекты.

---

## 2. Baseline: «как было» (шаг 1)

Полные снимки выводов — в `reports/ruff-baseline.txt`, `reports/mypy-baseline.txt`, `reports/bandit-baseline.txt`, `reports/pytest-baseline.txt`.

### 2.1. Сводка

| Инструмент | Команда | Результат | Преобладающие категории |
|---|---|---|---|
| ruff check | `ruff check .` | **21 ошибка** | стиль (12), безопасность (4), потенциальные баги (3), упрощения (4) |
| ruff format | `ruff format --check .` | **4 файла** не отформатированы | стиль |
| mypy | `mypy src` | 0 ошибок (но strict был выключен) | — |
| bandit | `bandit -r src -ll` | **2 проблемы** (B307 eval — Medium, B324 md5 — High) | безопасность |
| bandit (полный) | `bandit -r src` | **4 проблемы** (+B105 пароль, +B311 random) | безопасность |
| pytest | `pytest -q` | **ERROR** — тесты даже не собираются (см. ниже) | баг |

### 2.2. Полный список находок ruff (baseline)

```text
src/__init__.py:1:50          W292  нет перевода строки в конце файла
src/legacy_module.py:6:1      I001  блок импортов не отсортирован
src/legacy_module.py:7:8      F401  `sys` imported but unused
src/legacy_module.py:11:20    F401  `typing.Optional` imported but unused
src/legacy_module.py:14:18    S105  Possible hardcoded password
src/legacy_module.py:17:49    B006  mutable data structure for argument defaults
src/legacy_module.py:19:17    E711  Comparison to `None` should be `is None`
src/legacy_module.py:25:12    RET504  unnecessary assignment to `result`
src/legacy_module.py:32:16    RET504  unnecessary assignment to `data`
src/legacy_module.py:33:5     E722  bare `except`
src/legacy_module.py:39:5     SIM103  return the condition directly
src/legacy_module.py:46:12    S307  use of possibly insecure `eval`
src/legacy_module.py:50:8     E721  use `is`/`isinstance` for type comparisons
src/legacy_module.py:52:12    S324  insecure hash function `md5`
src/legacy_module.py:57:15    B007  loop control variable `dirs` not used
src/legacy_module.py:65:12    S311  pseudo-random generators not for crypto
src/legacy_module.py:69:5     SIM102  nested `if` statements
src/legacy_module.py:80:5     F841  local variable `unused` assigned but never used
src/legacy_module.py:81:17    W292  нет перевода строки в конце файла
tests/__init__.py:1:23        W292  нет перевода строки в конце файла
tests/test_legacy_module.py.py:24:29  W292  нет перевода строки в конце файла
```

### 2.3. Находки bandit (baseline)

| Правило | Строка | Severity | Описание |
|---|---|---|---|
| B105 | 14 | Low | захардкоженный пароль `SuperSecret123` |
| B307 | 46 | **Medium** | `eval()` — исполнение произвольного кода |
| B324 | 52 | **High** | слабый хэш MD5 |
| B311 | 65 | Low | псевдослучайный генератор `random` |

### 2.4. Скрытая проблема, которую линтеры не поймали

`pytest -q` на исходном стартере падает с ошибкой сбора тестов: файл
`tests/test_legacy_module.py.py` имеет двойное расширение, и pytest пытается
импортировать модуль `tests.test_legacy_module.py`:

```text
ERROR collecting tests/test_legacy_module.py.py
E   ModuleNotFoundError: No module named 'tests.test_legacy_module';
    'tests.test_legacy_module' is not a package
```

Ни ruff, ни bandit, ни mypy этот дефект не находят — он обнаружен только
запуском тестов (см. выводы в разделе 10). Файл переименован в
`tests/test_legacy_module.py`.

---

## 3. Классификация проблем (шаг 2)

Категории: **стиль / баг / типы / безопасность / ложное срабатывание**.
Решения: **исправить / подавить (с обоснованием — см. раздел 7)**.

| № | Файл:строка | Инструмент | Правило | Описание | Категория | Решение |
|---|---|---|---|---|---|---|
| 1 | legacy_module.py:7 | ruff | F401 | неиспользуемый импорт `sys` | стиль | исправить |
| 2 | legacy_module.py:11 | ruff | F401 | неиспользуемый импорт `Optional` | стиль | исправить |
| 3 | legacy_module.py:6 | ruff | I001 | блок импортов не отсортирован | стиль | исправить |
| 4 | legacy_module.py:14 | ruff | S105 | пароль захардкожен в коде | безопасность | исправить |
| 5 | legacy_module.py:14 | bandit | B105 | захардкоженный пароль | безопасность | исправить |
| 6 | legacy_module.py:17 | ruff | B006 | мутабельный дефолт `items=[]` | баг | исправить |
| 7 | legacy_module.py:19 | ruff | E711 | `== None` вместо `is None` | стиль | исправить |
| 8 | legacy_module.py:25 | ruff | RET504 | лишнее присваивание `result` | стиль | исправить |
| 9 | legacy_module.py:32 | ruff | RET504 | лишнее присваивание `data` | стиль | исправить |
| 10 | legacy_module.py:33 | ruff | E722 | bare `except:` глотает все ошибки | баг | исправить |
| 11 | legacy_module.py:39 | ruff | SIM103 | `if` возвращает True/False | стиль | исправить |
| 12 | legacy_module.py:46 | ruff | S307 | `eval()` — RCE-риск | безопасность | исправить |
| 13 | legacy_module.py:46 | bandit | B307 | `eval()` (Medium) | безопасность | исправить |
| 14 | legacy_module.py:50 | ruff | E721 | `type(data) == str` | типы | исправить |
| 15 | legacy_module.py:52 | ruff | S324 | слабый хэш MD5 | безопасность | исправить |
| 16 | legacy_module.py:52 | bandit | B324 | MD5 (High) | безопасность | исправить |
| 17 | legacy_module.py:57 | ruff | B007 | неиспользуемая переменная цикла `dirs` | баг | исправить |
| 18 | legacy_module.py:65 | ruff | S311 | `random.choice` «не для криптографии» | ложное срабатывание | подавить (`# noqa: S311`) |
| 19 | legacy_module.py:65 | bandit | B311 | `random` (Low) | ложное срабатывание | вне порога `-ll`; rationale в S311 |
| 20 | legacy_module.py:69 | ruff | SIM102 | вложенные `if` в `process` | стиль | исправить |
| 21 | legacy_module.py:80 | ruff | F841 | мёртвая переменная `unused` | баг (мёртвый код) | исправить |
| 22 | legacy_module.py:81 и др. | ruff | W292 | нет newline в конце файлов (×4) | стиль | исправить |
| 23 | tests/test_legacy_module.py.py | pytest | ImportError | двойное расширение ломает сбор тестов | баг | исправить (переименовать) |
| 24 | весь проект | ruff format | — | 4 файла не соответствуют формату | стиль | исправить (`ruff format`) |

Дополнительно после включения строгих правил (шаг 4): ruff `ARG001` на
`user` в `authenticate` признано ложным срабатыванием и подавлено (строка 18
таблицы решений — см. раздел 7), RUF002 на кириллицу докстрингов подавлен в
конфигурации.

---

## 4. Список исправлений (шаг 3)

Чек-лист задания → что сделано:

1. **Убраны неиспользуемые импорты** — `sys`, `typing.Optional` удалены; импорты отсортированы (F401, I001).
2. **Устранён `eval`** — заменён на `ast.literal_eval`, который вычисляет только литералы и не исполняет код (S307/B307, RCE-риск).
3. **Пароль вынесен из кода** — читается из переменной окружения `LINT_LAB_ADMIN_PASSWORD` через `os.getenv` (S105/B105).
4. **`except:` заменён** на `except (OSError, json.JSONDecodeError)` — глотаются только ошибки чтения/парсинга JSON (E722).
5. **`== None` → `is None`** в `calculate_discount` (E711).
6. **Мутабельный дефолт `items=[]`** заменён на `items: list[float] | None = None`; список мутируется только если передан явно (B006).
7. **`type(data) == str` → `isinstance(data, str)`** (E721).
8. **`hashlib.md5` → `hashlib.sha256`** (S324/B324); тест обновлён на SHA-256 от "abc".
9. **Type hints для всех публичных функций** — аннотированы аргументы и возвращаемые типы; `mypy src` проходит в strict-режиме.
10. **Мёртвый код удалён** — переменная `unused`, лишний `print`, лишние присваивания `result`/`data` (F841, RET504×2).
11. **Длинные строки** — строки длиннее 88 символов отсутствовали; все строки после рефакторинга в пределах лимита (проверено `ruff format --check`).
12. **`long_function` упрощена** — дублирующий вывод вынесен во вспомогательную `_format_total`, тело сокращено с 6 до 3 значимых строк.

Дополнительные исправления за пределами чек-листа:

- `process(None)` больше не падает с `TypeError` (баг найден при разборе SIM102);
- сравнение пароля через `secrets.compare_digest` — защита от timing-атак;
- `open(path, encoding="utf-8")` — явная кодировка (SIM115);
- волшебные числа скидки вынесены в константы `MIN_DISCOUNT`/`MAX_DISCOUNT` (PLR2004);
- неиспользуемая переменная цикла `dirs` → `_dirs` (B007);
- тест-файл переименован (фикс сборки pytest), тесты расширены 4 → 13;
- код отформатирован `ruff format` (4 файла).

---

## 5. Diff «до/после» для ключевых мест

### 5.1. Мутабельный дефолт и `== None` (B006, E711, RET504)

```diff
-def calculate_discount(price, discount=0, items=[]):
-    """Считает цену со скидкой. TODO: переписать нормально."""
-    if price == None:
+def calculate_discount(
+    price: float | None,
+    discount: float = 0,
+    items: list[float] | None = None,
+) -> float:
+    if price is None:
         return 0
-    if discount < 0 or discount > 100:
-        raise ValueError("bad discount")
-    items.append(price)
-    result = price - (price * discount / 100)
-    return result
+    if discount < MIN_DISCOUNT or discount > MAX_DISCOUNT:
+        msg = f"discount must be in [{MIN_DISCOUNT}, {MAX_DISCOUNT}], got {discount}"
+        raise ValueError(msg)
+    if items is not None:
+        items.append(price)
+    return price - (price * discount / 100)
```

### 5.2. Bare `except` (E722) и кодировка файла

```diff
 def parse_config(path):
     try:
-        with open(path) as f:
-            data = json.load(f)
-        return data
-    except:
+        with open(path, encoding="utf-8") as f:
+            data = json.load(f)
+    except (OSError, json.JSONDecodeError):
         return {}
+    return data
```

### 5.3. Пароль в коде и сравнение (S105/B105, SIM103)

```diff
-ADMIN_PASSWORD = "SuperSecret123"  # намеренная проблема безопасности
-
 def authenticate(user, password):
-    # FIXME: так нельзя делать
-    if password == ADMIN_PASSWORD:
-        return True
-    return False
+    expected = os.getenv("LINT_LAB_ADMIN_PASSWORD", "")
+    return secrets.compare_digest(password, expected)
```

### 5.4. `eval` → безопасный парсинг (S307/B307)

```diff
 def get_user_input(prompt):
     value = input(prompt)
-    return eval(value)
+    return ast.literal_eval(value)
```

### 5.5. `type() ==` и MD5 (E721, S324/B324)

```diff
 def compute_hash(data):
-    if type(data) == str:
+    if isinstance(data, str):
         data = data.encode()
-    return hashlib.md5(data).hexdigest()
+    return hashlib.sha256(data).hexdigest()
```

### 5.6. Баг `process(None)` и вложенные `if` (SIM102)

```diff
 def process(data):
-    if len(data) > 0:
-        if data is not None:
-            return [x for x in data if x]
+    if not data:
         return []
+    return [item for item in data if item]
```

До: `process(None)` вызывал `TypeError: object of type 'NoneType' has no len()`.
После: возвращает `[]`.

### 5.7. Мёртвый код и разбивка `long_function` (F841)

```diff
 def long_function(a, b, c, d, e):
     total = a + b + c + d + e
-    message = "The total value is calculated as the sum of all five input parameters"
-    print(message)
-    print(f"The total is {total}")
-    unused = total * 2
+    print(_format_total(total))
     return total
```

---

## 6. Настройка правил (шаг 4)

### 6.1. Расширение набора правил ruff

К стартовому набору (E, F, W, I, B, UP, S, SIM, C4, RET) добавлены **пять
семейств** (требование — минимум два):

| Семейство | Источник | Что добавило |
|---|---|---|
| `N` | pep8-naming | контроль имён функций/переменных |
| `PL` | pylint | магические числа (PLR2004), len-условия (PLC1802), сложность |
| `RUF` | ruff-specific | неиспользуемые `noqa` (RUF100), омоглифы (RUF001–003) |
| `PT` | flake8-pytest-style | `pytest.raises` с `match`, стиль тестов |
| `ARG` | flake8-unused-arguments | неиспользуемые аргументы функций |

```toml
select = ["E", "F", "W", "I", "B", "UP", "S", "SIM", "C4", "RET", "N", "PL", "RUF", "PT", "ARG"]
```

Новые правила не ломают сборку: реальные замечания (PLR2004 на «магические»
100/0 скидки) устранены введением констант `MIN_DISCOUNT`/`MAX_DISCOUNT`,
остальные подавлены обоснованно (раздел 7).

### 6.2. per-file-ignores с пояснением

```toml
[tool.ruff.lint.per-file-ignores]
# assert в тестах — стандартный механизм pytest (безопасность не при чём),
# а «магические» числа — это ожидаемые значения проверок: вынос каждого
# числа в констант ухудшил бы читаемость тестов.
"tests/*" = ["S101", "PLR2004"]
```

### 6.3. mypy strict только для `src/`

```toml
[[tool.mypy.overrides]]
module = ["src", "src.*"]
strict = true
```

Строгий режим включён точечно для пакета `src` — тесты остаются в мягком
режиме (типизация тестовых данных избыточна). Строгий режим потребовал
аннотировать все функции `src/`: исходный «legacy»-код его бы не прошёл
(`disallow_untyped_defs`), что подтверждает пользу типизации. Итог:
`mypy src` → `Success: no issues found in 2 source files`.

---

## 7. Подавленные предупреждения с обоснованием (шаг 5)

### 7.1. `# noqa: S311` — `random.choice` в `pick_random`

```python
return random.choice(items)  # noqa: S311
```

**Почему ложное срабатывание:** функция выбирает случайный элемент из
коллекции для обычных (не криптографических) задач — например, случайный
вопрос из списка. Семантика «случайности», а не защищённости.
**Что будет, если не подавить:** `ruff check` упадёт, CI станет красным.
**Почему не заменить на `secrets.choice`:** возможна, но это изменит смысл
функции (криптостойкий генератор медленнее и не нужен здесь); случай bandit
B311 (Low) в CI отфильтрован флагом `-ll`, так что отдельного подавления не
требует.

### 7.2. `# noqa: ARG001` — аргумент `user` в `authenticate`

```python
def authenticate(user: str, password: str) -> bool:  # noqa: ARG001
```

**Почему ложное срабатывание:** аргумент `user` не используется в теле
(проверяется только пароль), но он часть публичной сигнатуры модуля из
стартера: `authenticate(user, password)`. Сигнатура сохранена ради
совместимости с вызывающим кодом.
**Что будет, если не подавить:** придётся либо ломать API
(`authenticate(password)`, `_user`), либо CI красный.

### 7.3. `ignore = ["RUF002"]` — кириллица в докстрингах (уровень конфигурации)

**Почему ложное срабатывание:** RUF002 ищет «омоглифы» — кириллические буквы,
замаскированные под латиницу (`с` vs `c`). В проекте документация намеренно
ведётся на русском, поэтому правило срабатывает на 18 нормальных слов
(«с», «баг», «отчёт»...). Подавлено в `pyproject.toml` с комментарием.
**Что будет, если не подавить:** 18 ложных срабатываний на каждый файл с
русским докстрингом, либо перевод всей документации на английский.

---

## 8. Результат после исправлений: выводы всех инструментов

```text
$ ruff check .
All checks passed!

$ ruff format --check .
4 files already formatted

$ mypy src
Success: no issues found in 2 source files

$ bandit -r src -ll
No issues identified.          # 0 проблем уровня medium+ (единственная
                               # находка B311 — Low, отфильтрована -ll)

$ pytest -q
13 passed in 0.02s
```

Сравнение «до/после»:

| Инструмент | Baseline | После |
|---|---|---|
| ruff check | 21 ошибка | **0** |
| ruff format --check | 4 файла к переформатированию | **0** |
| mypy src | 0 (strict выключен) | **0 в strict-режиме** |
| bandit -r src -ll | 2 (B307, B324) | **0** |
| pytest | ERROR (сбор сломан) | **13 passed** |

Полные after-выводы — в `reports/*-after.txt`.

---

## 9. CI (шаг 6)

Workflow `.github/workflows/lint.yml` проверяет на каждый push/PR: ruff,
ruff format, mypy, bandit, pytest. Бейдж статуса добавлен в README.md.

Демонстрация «красной» сборки выполнена коммитом
`ci: намеренно сломан пайплайн (демонстрация красного CI)` — во временный
файл `src/_ci_break_demo.py` добавлены неиспользуемый импорт `string` (F401)
и строка длиной >88 символов (E501). Следующий коммит
`ci: устранена намеренная поломка (зелёный CI)` удаляет его.

**Скриншот «красного» CI:** ![red CI](screenshots/ci-red.png)
**Скриншот «зелёного» CI:** ![green CI](screenshots/ci-green.png)


---

## 10. Выводы

**Что ловится линтерами (до запуска кода):**
- стилевой хаос: порядок импортов, длина/форматирование файлов, «лишние» присваивания (12 из 21 находок ruff);
- реальные дефекты безопасности: `eval` (RCE), MD5, пароль в коде — это 4 находки ruff + 4 bandit, часть продублирована обоими инструментами;
- потенциальные баги: мутабельные дефолты (B006), bare `except` (E722), мёртвый код (F841), `type() ==` (E721).

**Что линтеры НЕ ловят (нашлось только тестами или ревью):**
- сломанную сборку тестов из-за имени файла `test_legacy_module.py.py` — ни один из трёх линтеров это не видит;
- логическую корректность: `process(None)` падал с `TypeError` — линтер показал только стиль (SIM102), настоящий краш выявил тест;
- выбор безопасного сравнения пароля (`compare_digest` вместо `==`) — решение из ревью, а не находка инструмента;
- отсутствие type hints в нестрогом mypy: код проходил `mypy src`, и только включение strict сделал отсутствие аннотаций ошибкой.

**Ложные срабатывания:** S311/B311 (случайный выбор без криптографии), RUF002
(кириллица русской документации), ARG001 (параметр публичного API). Все три
подавлены с обоснованиями (раздел 7): подавление — нормальный инструмент,
если обоснование отвечает на вопрос «что сломается, если убрать подавление».

**Практический итог:** связка «линтеры в CI + тесты + строгий mypy» ловит
дополняющие друг друга классы дефектов. Линтеры дешевле всего — они отдают
результат за секунды и до запуска кода; тесты — единственный источник правды
о поведении; конфигурация должна подстраиваться под проект (русский язык,
переносимость API), а не наоборот.
