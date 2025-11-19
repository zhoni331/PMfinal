# 📋 INSTALLATION.md - Подробная инструкция установки

## Системные требования

- **ОС**: Windows, macOS, Linux
- **Python**: 3.8 или выше
- **Место на диске**: ~200MB (с зависимостями)

## Проверка Python

Откройте PowerShell/Terminal и проверьте версию Python:

```bash
python --version
```

Если Python не установлен, скачайте с https://www.python.org/

## Пошаговая установка

### 1️⃣ Перейдите в папку проекта

```bash
cd "c:\Users\hihel\Desktop\PMfinal"
```

### 2️⃣ Создайте виртуальное окружение

Виртуальное окружение нужно, чтобы не засорять систему Python:

```bash
python -m venv venv
```

### 3️⃣ Активируйте виртуальное окружение

**Windows (PowerShell):**
```bash
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```bash
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

✅ Если виртуальное окружение активировано, вы должны увидеть `(venv)` в начале строки.

### 4️⃣ Установите зависимости

```bash
pip install -r requirements.txt
```

Это установит:
- Flask - веб-фреймворк
- Flask-SQLAlchemy - работа с БД
- Flask-CORS - кросс-доменные запросы
- APScheduler - планировщик задач
- OpenAI - интеграция с ChatGPT (опционально)
- python-dotenv - переменные окружения

Процесс может занять несколько минут.

### 5️⃣ (Опционально) Настройте OpenAI API

Если хотите полный функционал AI:

1. Создайте аккаунт на https://platform.openai.com
2. Получите API ключ в https://platform.openai.com/api-keys
3. Отредактируйте файл `.env`:

```
FLASK_ENV=development
FLASK_PORT=5000
OPENAI_API_KEY=sk-your-key-here
```

6️⃣ **ВАЖНО: Настройте Google Gemini API (Обязательно для работы чата)**

Google Gemini API **ПОЛНОСТЬЮ БЕСПЛАТЕН**, но требует небольшой настройки:

1. Откройте: https://aistudio.google.com/app/apikey
2. Нажмите **"Create API key"** → **"Create API key in new project"**
3. Скопируйте полученный ключ (выглядит как `AIza...`)
4. Отредактируйте файл `.env` и замените строку:

```
GEMINI_API_KEY=AIza_ПаститеВашКлючЗдесь
```

Вот и всё! Чат теперь будет работать с Google Gemini API.

### 7️⃣ Запустите приложение

```bash
python run.py
```

Вы должны увидеть:
```
✓ Google Gemini API initialized successfully (model: gemini-2.5-flash)
 * Running on http://127.0.0.1:5000
```

### 8️⃣ Откройте в браузере

Перейдите по адресу:
```
http://localhost:5000
```
```

Если этот шаг пропустить, чат-бот все равно будет работать с базовыми ответами.

### 6️⃣ Запустите приложение

```bash
python run.py
```

Вы должны увидеть:
```
 * Running on http://127.0.0.1:5000
```

### 7️⃣ Откройте в браузере

Перейдите по адресу:
```
http://localhost:5000
```

## ✅ Проверка работы

Если вы видите:
- ✅ Главную страницу с кнопкой "Новый проект"
- ✅ Можете создать проект
- ✅ Можете добавить задачи
- ✅ Чат отвечает на вопросы в реальном времени (с Gemini API)

**То все установлено правильно!** 🎉

## 🛑 Остановка приложения

Нажмите `Ctrl+C` в терминале где запущено приложение.

## 🐛 Решение типичных ошибок

### Ошибка: "python command not found"
- Переустановите Python с https://www.python.org/
- Убедитесь, что Python добавлен в PATH

### Ошибка: "No module named flask"
```bash
pip install -r requirements.txt
```

### Ошибка: "Port 5000 already in use"
Либо закройте другой процесс на этом порту, либо измените в `.env`:
```
FLASK_PORT=5001
```
- Закройте другое приложение на порту 5000
- Или измените FLASK_PORT в .env на другой порт (например, 5001)

### Ошибка при загрузке файлов
- Убедитесь, что папка `uploads/` существует
- Проверьте права доступа на запись в папку

### Чат-бот отвечает как fallback
- Если OpenAI не настроен, это нормально
- Чат все равно работает с базовыми ответами
- Для полного функционала добавьте OPENAI_API_KEY в .env

## 📦 Переустановка зависимостей

Если что-то сломалось:

```bash
# Удалить все установленные пакеты
pip uninstall -r requirements.txt -y

# Переустановить
pip install -r requirements.txt
```

## 🔄 Обновление на новую версию

```bash
# Деактивируйте окружение
deactivate

# Удалите старое окружение
rm -r venv  # На Windows: rmdir /s /q venv

# Создайте новое
python -m venv venv

# Активируйте
# (как на шаге 3)

# Установите зависимости
pip install -r requirements.txt

# Запустите
python run.py
```

## 🌐 Развертывание на сервер

Для развертывания на реальном сервере используйте production сервер:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

## 📞 Если ничего не помогло

1. Удалите файл `project_manager.db` (база данных)
2. Переустановите виртуальное окружение полностью
3. Проверьте что используете Python 3.8+
4. Прочитайте README.md для более подробной информации

---

**Поздравляем! Теперь вы готовы использовать Project Manager!** 🚀
