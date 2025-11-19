"""
Главный entry point приложения
"""
import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()

if __name__ == '__main__':
    app = create_app()
    
    # Режим разработки
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    port = int(os.getenv('FLASK_PORT', 5000))
    
    app.run(debug=debug, host='0.0.0.0', port=port)
