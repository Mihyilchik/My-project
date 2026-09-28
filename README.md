pip install -r requirements.txt
```
**Что делает:**
- Устанавливает все пакеты из файла `requirements.txt` (Django и др.).
- Устанавливает все пакеты из файла `requirements.txt` (Django и др.).

## Миграции базы данных
```bash
python manage.py makemigrations
python manage.py migrate
```
**Что делает:**
- `makemigrations` — создает файлы миграций на основе моделей Django.
- `migrate` — применяет миграции к базе данных.

## Создание суперпользователя (опционально)
```bash
python manage.py createsuperuser
```
**Что делает:**
- Создает администратора для доступа к панели Django (`/admin`).