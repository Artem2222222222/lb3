# Corporate IS — лабораторные работы

Учебный проект курса «Разработка корпоративных информационных систем»:
мини-ИС на Django + PostgreSQL, которая к концу курса превращается в интернет-магазин
с REST API, каталогом, корзиной, заказами и SPA на React.

Лабораторная №1: рабочее окружение (Git + Docker Compose + PostgreSQL),
первое приложение Django с моделью, доступной в admin panel.

## Стек

| Компонент | Версия |
|---|---|
| Python | 3.13 |
| Django | 6.1.2 |
| PostgreSQL | 16 (в Docker) |
| psycopg2-binary | 2.9.13 |

## Как запустить

1. Скопировать переменные окружения и при необходимости поправить значения:

   ```bash
   cp .env.example .env
   ```

   `.env` в репозиторий не коммитится — в нём пароли.

2. Поднять базу данных:

   ```bash
   docker compose up -d
   docker compose ps
   ```

   Если порт 5432 занят другой базой, поменяйте в `.env`
   `POSTGRES_HOST_PORT` и `POSTGRES_PORT` на 5433.

3. Создать виртуальное окружение и поставить зависимости:

   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Применить миграции и создать администратора:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. Запустить сервер разработки: <http://127.0.0.1:8000/admin/>.

   ```bash
   python manage.py runserver
   ```

6. Проверить, что данные лежат именно в Postgres:

   ```bash
   docker compose exec db psql -U corporate_is -d corporate_is -c "SELECT * FROM employees_employee;"
   ```

## REST API (лабораторная №2)

Модели `Department` и `Employee` (связь `ForeignKey`, `related_name="employees"`)
отдаются через Django REST Framework: `ModelViewSet` + `DefaultRouter`, префикс `api/`.

| Метод | Адрес | Что делает |
|---|---|---|
| GET | `/api/employees/` | список сотрудников |
| GET | `/api/employees/<id>/` | один сотрудник |
| POST | `/api/employees/` | создать сотрудника |
| PATCH / PUT | `/api/employees/<id>/` | изменить сотрудника |
| DELETE | `/api/employees/<id>/` | удалить сотрудника |
| GET / POST | `/api/departments/` | список и создание отделов |
| GET / PATCH / DELETE | `/api/departments/<id>/` | один отдел, изменение, удаление |

Пример запроса и ответа:

```bash
curl -X POST http://127.0.0.1:8000/api/employees/ \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Иванова Анна", "position": "Менеджер", "hired_at": "2026-09-15", "department": 1}'
```

```json
{"id": 4, "full_name": "Иванова Анна", "position": "Менеджер",
 "hired_at": "2026-09-15", "department": 1, "department_name": "Отдел продаж"}
```

Те же адреса открываются в браузере как browsable API: DRF рисует HTML-форму,
через которую запросы можно отправлять без curl.

## Скриншоты (лабораторная №1)

Модели в admin panel — приложение «Сотрудники» зарегистрировано:

![Список моделей в admin panel](docs/lab1/02-admin-models.png)

Три записи, добавленные через форму админки:

![Список сотрудников в admin panel](docs/lab1/03-admin-employees.png)

## Структура

```
config/       настройки проекта (settings.py читает .env)
employees/    приложение «Сотрудники»: модели Employee и Department,
              admin, serializers.py, views.py (ViewSet'ы), urls.py (роутер)
docker-compose.yml   сервис db (postgres:16)
requirements.txt     зависимости проекта
```

## Черновая идея мини-ИС для итогового проекта (КТ-2)

Вариант по номеру в списке группы — **склад (WMS)**:

- роли: кладовщик, логист, администратор;
- сущности: товар, ячейка хранения, документ прихода и расхода со строками,
  остаток в ячейке, инвентаризация;
- процесс: документ проходит «черновик → проведён → отменён», проведение
  меняет остатки в одной транзакции, расход больше остатка — отказ;
- сложная часть: подбор ячеек при расходе (сначала ячейки с меньшим остатком),
  инвентаризация с документом расхождений и историей движения товара.
