"""
Вспомогательные функции для работы с AI (Google Gemini)
"""
import os
from typing import Optional
import json


class ChatBot:
    """Класс для работы с Google Gemini"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.model = None
        self.available = False
        
        # Проверяем, есть ли api_key
        if not self.api_key:
            print("⚠️ Gemini API key not found. Chat bot will use fallback responses.")
            return
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self.available = True
            print("✓ Google Gemini API initialized successfully (model: gemini-2.5-flash)")
        except ImportError:
            print("❌ google-generativeai not installed. Install with: pip install google-generativeai")
        except Exception as e:
            print(f"❌ Failed to initialize Gemini: {type(e).__name__}: {e}")
    
    def generate_response(self, user_message: str, project_context: dict = None) -> str:
        """
        Генерирует ответ на вопрос студента
        
        Args:
            user_message: сообщение от студента
            project_context: контекст проекта (название, предмет, дедлайн)
            
        Returns:
            str: ответ от Gemini
        """
        if not self.available or not self.model:
            print(f"Using fallback response (available={self.available}, model={self.model is not None})")
            return self._fallback_response(user_message, project_context)
        
        try:
            # Формируем контекст для Gemini
            system_prompt = self._get_system_prompt(project_context)
            
            print(f"Calling Google Gemini API")
            full_prompt = f"{system_prompt}\n\nПользователь: {user_message}"
            
            response = self.model.generate_content(full_prompt)
            
            result = response.text if response.text else "Не получилось сгенерировать ответ"
            print(f"✓ Gemini response received, length: {len(result)}")
            return result
        
        except Exception as e:
            print(f"❌ Error calling Gemini API: {type(e).__name__}: {e}")
            return self._fallback_response(user_message, project_context)
    
    def generate_report_structure(self, subject: str, project_name: str) -> str:
        """
        Генерирует структуру отчёта
        
        Args:
            subject: предмет
            project_name: название проекта
            
        Returns:
            str: предложенная структура отчёта
        """
        if not self.available:
            return self._default_report_structure()
        
        try:
            prompt = f"""Создай структуру отчета для учебного проекта:
Предмет: {subject}
Название проекта: {project_name}

Предложи четкую структуру с основными разделами. Выведи в формате нумерованного списка."""
            
            response = self.model.generate_content(prompt)
            return response.text if response.text else self._default_report_structure()
        
        except Exception as e:
            print(f"Error generating report structure: {e}")
            return self._default_report_structure()
    
    def generate_formula_example(self, topic: str) -> str:
        """
        Генерирует примеры формул по теме
        
        Args:
            topic: тема/предмет
            
        Returns:
            str: примеры формул с объяснениями
        """
        if not self.available:
            return "Примеры формул недоступны. Установите Gemini API."
        
        try:
            prompt = f"""Предоставь примеры важных формул и уравнений для темы: {topic}
            
Для каждой формулы укажи:
1. Саму формулу
2. Названия переменных
3. Пример расчета

Отформатируй в виде понятного текста."""
            
            response = self.model.generate_content(prompt)
            return response.text if response.text else "Не удалось загрузить примеры формул"
        
        except Exception as e:
            print(f"Error generating formula example: {e}")
            return "Не удалось генерировать примеры формул."
    
    def _get_system_prompt(self, context: dict = None) -> str:
        """Формирует системный промпт для ChatGPT"""
        base_prompt = """Ты - помощник для студентов в работе над учебными проектами. 
Твоя роль:
1. Помогать в понимании теории и концепций
2. Давать советы по оформлению отчетов
3. Предлагать примеры кода и формул
4. Помогать с организацией работы над проектом
5. Быть поддерживающим и мотивирующим

Ответы должны быть четкие, полезные и образовательные. Не пиши весь код за студента, помогай ему разобраться."""
        
        if context:
            base_prompt += f"\n\nКонтекст проекта:"
            if context.get('subject'):
                base_prompt += f"\nПредмет: {context['subject']}"
            if context.get('name'):
                base_prompt += f"\nНазвание проекта: {context['name']}"
        
        return base_prompt
    
    def _fallback_response(self, user_message: str, context: dict = None) -> str:
        """Возвращает базовый ответ если OpenAI недоступен"""
        keywords = {
            'формула': 'Для получения примеров формул, убедитесь, что у вас установлен OpenAI API ключ.',
            'код': 'Убедитесь, что вы правильно структурируете ваш код. Рекомендуется следовать best practices вашего языка программирования.',
            'отчет': 'Хороший отчет должен включать: введение, основную часть, выводы и список использованных источников.',
            'дедлайн': 'Не забудьте о сроках сдачи проекта. Планируйте работу заблаговременно.',
            'помощь': 'Я здесь чтобы помочь. Задавайте вопросы о теории, структуре отчета, примерах или организации работы.',
        }
        
        for keyword, response in keywords.items():
            if keyword in user_message.lower():
                return response
        
        return "Спасибо за ваш вопрос! Для получения полных ответов, пожалуйста, установите OpenAI API. А пока я могу предложить общие советы по вашему проекту."
    
    @staticmethod
    def _default_report_structure() -> str:
        """Возвращает стандартную структуру отчета"""
        return """Рекомендуемая структура отчета:

1. Титульный лист
   - Название проекта
   - Ваши ФИО и группа
   - Дата сдачи

2. Содержание (оглавление)

3. Введение
   - Цель работы
   - Задачи
   - Актуальность

4. Основная часть
   - Теоретические основы
   - Описание методологии
   - Результаты и анализ

5. Выводы и рекомендации

6. Список использованных источников

7. Приложения (если необходимо)
   - Дополнительные графики
   - Результаты вычислений
   - Исходный код"""
