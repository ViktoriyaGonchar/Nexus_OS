# Инструкция по установке зависимостей

## Требования к системе

- Python 3.13
- PostgreSQL 14+ (или выше)
- Redis 6+ (для Celery и кэширования)

## Установка зависимостей

### Базовые зависимости (для разработки и продакшена)

```bash
pip install -r requirements.txt
```

### Для разработки (включает инструменты качества кода)

```bash
pip install -r requirements-dev.txt
```

### Для продакшена

```bash
pip install -r requirements-prod.txt
```

## Дополнительные шаги

### 1. Установка Playwright (для E2E тестов)

После установки `requirements-dev.txt` выполните:

```bash
playwright install
```

### 2. Настройка PostgreSQL

Убедитесь, что PostgreSQL установлен и запущен. Создайте базу данных:

```sql
CREATE DATABASE nexus_os;
CREATE USER nexus_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE nexus_os TO nexus_user;
```

### 3. Настройка Redis

Убедитесь, что Redis запущен:

```bash
# Windows (если установлен через Chocolatey)
redis-server

# Linux/Mac
redis-server
```

## Структура зависимостей

- **requirements.txt** - основные зависимости для работы приложения
- **requirements-dev.txt** - включает requirements.txt + инструменты разработки
- **requirements-prod.txt** - включает requirements.txt (без dev-инструментов)

## Основные компоненты

- **Django 5.x** - основной фреймворк
- **PostgreSQL** - база данных (через psycopg2-binary)
- **Celery + Redis** - фоновые задачи и кэширование
- **Gunicorn** - WSGI сервер для продакшена
- **Bootstrap 5** - будет подключен через CDN или статические файлы
- **Playwright** - для E2E тестирования

