#!/usr/bin/env python
"""Тест OpenAI API"""
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('OPENAI_API_KEY')
print(f"API Key found: {bool(api_key)}")
print(f"API Key (first 20 chars): {api_key[:20] if api_key else 'NOT FOUND'}")

try:
    from openai import OpenAI
    
    print("\nInitializing OpenAI client...")
    client = OpenAI(api_key=api_key)
    
    print("Sending test request to OpenAI API...")
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello! Just a quick test message."}
        ],
        temperature=0.7,
        max_tokens=100
    )
    
    print(f"\n✓ SUCCESS! Response received:")
    print(f"Model: {response.model}")
    print(f"Message: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"\n❌ ERROR: {type(e).__name__}")
    print(f"Details: {e}")
