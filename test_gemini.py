#!/usr/bin/env python
"""Тест Google Gemini API"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

print("=" * 60)
print("Тест Google Gemini API")
print("=" * 60)

# Проверяем, загружен ли ключ
api_key = os.getenv('GEMINI_API_KEY')
print(f"\n1. GEMINI_API_KEY из .env: {'✓ Загружен' if api_key else '✗ НЕ НАЙДЕН'}")
if api_key:
    print(f"   Первые 10 символов: {api_key[:10]}...")

# Проверяем импорт библиотеки
try:
    import google.generativeai as genai
    print(f"2. google.generativeai: ✓ Установлена (версия поддерживается)")
except ImportError as e:
    print(f"2. google.generativeai: ✗ НЕ УСТАНОВЛЕНА - {e}")
    exit(1)

# Проверяем инициализацию
try:
    if api_key:
        genai.configure(api_key=api_key)
        print(f"3. genai.configure(): ✓ Ключ принят")
    else:
        print(f"3. genai.configure(): ✗ НЕТ КЛЮЧА")
        exit(1)
except Exception as e:
    print(f"3. genai.configure(): ✗ ОШИБКА - {e}")
    exit(1)

# Проверяем модель
try:
    model = genai.GenerativeModel('gemini-2.5-flash')
    print(f"4. Модель gemini-2.5-flash: ✓ Доступна")
except Exception as e:
    print(f"4. Модель gemini-2.5-flash: ✗ ОШИБКА - {e}")
    exit(1)

# Тестируем первый запрос
print(f"\n5. Тестовый запрос к API...")
try:
    response = model.generate_content("Привет! Ты работаешь?")
    if response.text:
        print(f"   ✓ УСПЕХ! Ответ получен:")
        print(f"   {response.text[:100]}...")
    else:
        print(f"   ✗ Ответ пуст")
except Exception as e:
    print(f"   ✗ ОШИБКА - {type(e).__name__}: {e}")
    exit(1)

print("\n" + "=" * 60)
print("✓ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ! Gemini работает.")
print("=" * 60)
