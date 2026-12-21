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

## Настройки и окружение (лабораторная №3)

Настройки разделены на пакет `config/settings/`:

- `base.py` — общее; значения читаются через `django-environ`;
- `dev.py` — `DEBUG = True`, `ALLOWED_HOSTS = ["localhost", "127.0.0.1"]`;
- `prod.py` — домены из окружения, HTTPS-редирект, secure-cookies, HSTS, боевая почта.

Точки входа: `manage.py` → `config.settings.dev`, `config/wsgi.py` и `config/asgi.py` → `config.settings.prod`.
Разово окружение переопределяется флагом: `python manage.py check --deploy --settings=config.settings.prod`.

| Переменная | Назначение |
|---|---|
| `SECRET_KEY` | ключ подписи сессий и CSRF-токенов |
| `DATABASE_URL` | строка подключения к Postgres |
| `ALLOWED_HOSTS` | домены, на которых работает система в проде |
| `CSRF_TRUSTED_ORIGINS` | домены, с которых разрешены POST-запросы из браузера |
| `DB_CONN_MAX_AGE` | сколько секунд держать соединение с базой |
| `LOG_LEVEL` | уровень логирования приложения (`INFO` по умолчанию) |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USER`, `EMAIL_PASSWORD`, `EMAIL_USE_TLS` | почта на стенде |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST_PORT` | нужны docker compose, а не Django |

Список переменных с примерами — в `.env.example`; сам `.env` в репозиторий не попадает.
`python manage.py check --deploy --settings=config.settings.prod` проходит без предупреждений.

## Логирование и отладка SQL (лабораторная №3)

`LOGGING` настроен в `config/settings/base.py`: формат `время [уровень] логгер: сообщение`,
вывод в консоль (в контейнерах логи собирает инфраструктура, а не файлы), уровень своего
приложения берётся из переменной `LOG_LEVEL`, у логгеров стоит `propagate: False`, чтобы
сообщение не печаталось дважды.

Действия в API пишутся в лог (`employees/views.py`):

| Событие | Уровень | Пример записи |
|---|---|---|
| создание сотрудника | INFO | `2026-12-22 06:35:29,178 [INFO] employees.views: Создан сотрудник Логирование Тестович (id=15), пользователь: AnonymousUser` |
| удаление сотрудника | WARNING | `2026-12-22 06:35:29,252 [WARNING] employees.views: Удалён сотрудник Логирование Тестович (id=15), пользователь: AnonymousUser` |

С `LOG_LEVEL=WARNING` запись о создании пропадает, а предупреждение об удалении остаётся —
уровень меняется без правки кода. Пользователь в логе — `AnonymousUser`: аутентификации в API
пока нет.

`django-debug-toolbar` подключён только в `dev.py` (приложение, middleware и адреса `/__debug__/`
из `config/urls.py`). В `prod.py` панели нет.

### N+1 в списке сотрудников

Поле `department_name` в сериализаторе обращается к связанному отделу, поэтому без оптимизации
получается один запрос за списком плюс по одному запросу на каждого сотрудника. Замер на 13
сотрудниках (скрипт `tools/lab3-n1.py`, счётчик `connection.queries`):

| Вариант запроса | SQL-запросов |
|---|---|
| `Employee.objects.all()` | 14 |
| `Employee.objects.select_related("department")` | 1 |

`select_related` делает один запрос с JOIN и подходит для `ForeignKey` и `OneToOneField`.
Для обратных связей и `ManyToManyField` нужен `prefetch_related`: он выполняет второй запрос
`WHERE id IN (...)` и объединяет объекты на стороне Python. Для списка отделов с сотрудниками
каждого отдела, то есть обратной связи `Department.employees`, нужен именно `prefetch_related`.

## Своя модель пользователя (лабораторная №3)

> Учётные записи `admin` и `petrova` и их пароли — **учебные демонстрационные данные** локального
> стенда. На реальном сервере такие пароли недопустимы и меняются сразу после развёртывания.

`accounts.User` наследует `AbstractUser` и добавляет телефон и карточку сотрудника:

```python
phone = models.CharField("Телефон", max_length=20, blank=True)
employee = models.OneToOneField("employees.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="user")
```

Подключена через `AUTH_USER_MODEL = "accounts.User"`, зарегистрирована в админке
с сохранением штатной формы смены пароля и прав.

**Почему переход на своего пользователя потребовал пересоздания базы.**
`AUTH_USER_MODEL` подменяет таблицу, на которую ссылаются миграции встроенных приложений:
`admin.0001_initial` создаёт `django_admin_log` со ссылкой на пользователя и зависит от
`accounts.0001_initial`. В базе, где миграции уже применены со стандартным `auth_user`,
`python manage.py migrate` падает с
`InconsistentMigrationHistory: Migration admin.0001_initial is applied before its dependency accounts.0001_initial`.
Django не станет перестраивать уже существующую схему, и в живом проекте с данными это
превратилось бы в ручную миграцию с переносом ссылок. Поэтому документация Django и советует
заводить свою модель пользователя до первого `migrate`. Здесь база была пересоздана
(`docker compose down -v`), данные сотрудников и отделов восстановлены из фикстуры,
выгруженной до пересоздания; суперпользователь заведён заново. В базе теперь `accounts_user`,
таблицы `auth_group` и `auth_permission` остались — права и группы по-прежнему из `auth`.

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
