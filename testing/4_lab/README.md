# Звіт до лабораторної роботи № 4

## Тема: Інтеграційне тестування

### Мета роботи

Перевірити взаємодію Flask-маршрутів, бізнес-логіки, SQLite та файлової системи. Тести використовують тимчасові бази даних і JSON-файли, тому не змінюють робочі дані.

## Виконання роботи

### Підготовка та запуск

Перейти до папки із застосунком і встановити залежності:

```bash
cd testing/4_lab/04_integration_testing
pip install flask pytest
```

Запустити весь набір або окремий тест:

```bash
python -m pytest -v
python -m pytest test_app.py::test_create_task -v
```

### Реалізований функціонал

Застосунок у `04_integration_testing/app.py` створює таблицю `tasks` у SQLite, надає маршрути для перегляду, створення та видалення завдань і після змін експортує актуальний список у JSON. Видалення наявного запису повертає HTTP 204 та оновлює JSON; для неіснуючого ID повертається HTTP 404. Створення без непорожнього `title` повертає HTTP 400.

У `04_integration_testing/test_app.py` fixture `resources` використовує `tmp_path` для окремої тестової бази та JSON-файла. Flask test client надсилає справжні HTTP-запити до тестового застосунку, а перевірки читають фактичні записи SQLite та вміст JSON.

### Тести та взаємодія компонентів

| Тест | Компоненти та перевірки |
|---|---|
| `test_create_task` | POST `/tasks` → Flask-маршрут → SQLite INSERT → JSON-експорт; перевіряє HTTP 201, відповідь, запис у таблиці та JSON. |
| `test_get_tasks` | Створює два завдання через HTTP, потім GET `/tasks`; перевіряє HTTP 200 та порядок завдань у JSON-відповіді. |
| `test_create_task_requires_title` | POST без `title`; перевіряє HTTP 400, повідомлення про помилку, відсутність записів у SQLite та відсутність JSON-експорту. |
| `test_tasks_are_returned_in_database_order` | Створює два завдання та читає SQLite; перевіряє, що записи йдуть за зростанням ID. |
| `test_empty_tasks_are_exported_after_last_task_is_deleted` | Створює та видаляє єдине завдання; перевіряє HTTP 204, порожню відповідь GET, порожню SQLite-таблицю й JSON `[]`. |
| `test_create_task_replaces_corrupted_json_export` | Записує пошкоджений JSON, створює завдання HTTP-запитом і перевіряє, що експорт перезаписано коректним JSON. |
| `test_delete_task_updates_database_and_json_export` | Видаляє одне з двох завдань; перевіряє HTTP 204, відповідь GET, залишок у SQLite та синхронізований JSON. |
| `test_delete_missing_task_returns_404` | Видаляє неіснуючий ID; перевіряє HTTP 404, JSON-повідомлення про помилку та відсутність експорту. |

### Результат виконання

Команда `python -m pytest -v` виконана в папці `testing/4_lab/04_integration_testing`. Результат:

```text
collected 8 items

test_app.py::test_create_task PASSED
test_app.py::test_get_tasks PASSED
test_app.py::test_create_task_requires_title PASSED
test_app.py::test_tasks_are_returned_in_database_order PASSED
test_app.py::test_empty_tasks_are_exported_after_last_task_is_deleted PASSED
test_app.py::test_create_task_replaces_corrupted_json_export PASSED
test_app.py::test_delete_task_updates_database_and_json_export PASSED
test_app.py::test_delete_missing_task_returns_404 PASSED

============================== 8 passed in 0.46s ==============================
```
![alt text](image.png)
## Висновок

Мету роботи досягнуто: інтеграційні тести перевіряють повний шлях від HTTP-запиту через Flask до SQLite та JSON-файла. Використання `tmp_path` ізолює тестові ресурси від робочих даних. Перевірено відповіді HTTP 200, 201 і 400, успішне та невдале видалення, порядок записів, порожній список і відновлення коректного експорту після пошкодження JSON.
