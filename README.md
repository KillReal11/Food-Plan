# FoodPlan

FoodPlan — сайт для планирования питания по подписке. Пользователь может выбрать тип меню, количество персон, приёмы пищи и указать аллергены. В личном кабинете можно просматривать подписки, калорийность дневного меню и изменять персональные данные.

## Установка и запуск

Клонируйте репозиторий:

```bash
git clone https://github.com/KillReal11/Food-Plan.git
cd Food-Plan
```

Создайте виртуальное окружение:

```bash
python -m venv .venv
```

Активируйте его:

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux и macOS:

```bash
source .venv/bin/activate
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

## Настройка окружения

Создайте файл `.env` рядом с `manage.py`:

```dotenv
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Сгенерируйте секретный ключ и укажите его в `SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Примените миграции, создайте администратора и запустите сервер:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/

Админка: http://127.0.0.1:8000/admin/

Тарифы, типы меню и рецепты можно добавить через админку. Для отображения калорийности заполните дневное меню на текущую дату.


## Цель проекта

Проект создан в учебных целях для практики Django и командной разработки. Оплата подписок пока имитируется, страница отдельного рецепта находится в разработке.
