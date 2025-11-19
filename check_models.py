#!/usr/bin/env python
"""Проверка доступных моделей Gemini"""
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("✗ GEMINI_API_KEY не найден!")
    exit(1)

import google.generativeai as genai
genai.configure(api_key=api_key)

print("Доступные модели:")
print("=" * 60)

try:
    models = genai.list_models()
    for model in models:
        # Проверяем только text генерирующие модели
        if 'generateContent' in model.supported_generation_methods:
            print(f"✓ {model.name}")
            print(f"  Display Name: {model.display_name}")
            print()
except Exception as e:
    print(f"✗ Ошибка при получении списка моделей: {e}")
    exit(1)
