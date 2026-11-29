# Используем официальный Python-образ (slim-версия для меньшего размера)
FROM python:3.11-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Переменные окружения:
# - PYTHONDONTWRITEBYTECODE — не создавать .pyc файлы
# - PYTHONUNBUFFERED — выводить логи без буферизации (важно для poll-бота)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Копируем список зависимостей и устанавливаем их
# (создайте requirements.txt — см. ниже)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем файлы проекта (включая ru-ca.pem и файл бота)
COPY . .

# Запускаем бота
CMD ["python", "-u", "app.py"]