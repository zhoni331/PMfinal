"""
Основное Flask приложение
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json

from app.models import db, Project, Task, ChatMessage, Reminder, ProjectFile
from app.chatbot import ChatBot
from app.scheduler import start_scheduler, check_reminders

load_dotenv()

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'docx', 'doc', 'xlsx', 'pptx'}

def create_app():
    """Инициализация Flask приложения"""
    # Получаем абсолютный путь до папки app
    app_folder = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(app_folder)
    
    app = Flask(__name__, 
                template_folder=os.path.join(app_folder, 'templates'),
                static_folder=os.path.join(app_folder, 'static'))
    
    # Конфигурация
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///project_manager.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(project_root, UPLOAD_FOLDER)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
    
    # Инициализация расширений
    db.init_app(app)
    CORS(app)
    
    # Инициализация ChatBot
    app.chatbot = ChatBot()
    
    # Создание папок
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    with app.app_context():
        db.create_all()
    
    # Регистрация blueprints и routes
    register_routes(app)
    
    # Запуск scheduler для напоминаний
    with app.app_context():
        start_scheduler(app)
    
    return app


def allowed_file(filename):
    """Проверка расширения файла"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def register_routes(app):
    """Регистрация всех маршрутов"""
    
    # ==================== ГЛАВНАЯ СТРАНИЦА ====================
    @app.route('/')
    def index():
        """Главная страница со списком проектов"""
        projects = Project.query.all()
        projects_data = [p.to_dict() for p in projects]
        return render_template('index.html', projects=projects_data)
    
    
    # ==================== УПРАВЛЕНИЕ ПРОЕКТАМИ ====================
    @app.route('/api/projects', methods=['GET'])
    def get_projects():
        """Получить все проекты"""
        projects = Project.query.all()
        return jsonify([p.to_dict() for p in projects])
    
    
    @app.route('/api/projects', methods=['POST'])
    def create_project():
        """Создать новый проект"""
        data = request.get_json()
        
        try:
            project = Project(
                name=data['name'],
                subject=data['subject'],
                deadline=datetime.fromisoformat(data['deadline']),
                description=data.get('description', '')
            )
            db.session.add(project)
            db.session.commit()
            
            # Создаем напоминание за 3 дня до дедлайна
            reminder_date = project.deadline - timedelta(days=3)
            reminder = Reminder(
                project_id=project.id,
                reminder_type='deadline',
                message=f'Напоминание: осталось 3 дня до дедлайна проекта "{project.name}"',
                trigger_date=reminder_date
            )
            db.session.add(reminder)
            db.session.commit()
            
            return jsonify(project.to_dict()), 201
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/projects/<int:project_id>', methods=['GET'])
    def get_project(project_id):
        """Получить детальную информацию о проекте"""
        project = Project.query.get_or_404(project_id)
        data = project.to_dict()
        data['tasks'] = [t.to_dict() for t in project.tasks]
        data['messages_list'] = [m.to_dict() for m in project.chat_messages]
        data['reminders'] = [r.to_dict() for r in project.reminders]
        data['files'] = [f.to_dict() for f in project.files]
        return jsonify(data)
    
    
    @app.route('/api/projects/<int:project_id>', methods=['PUT'])
    def update_project(project_id):
        """Обновить проект"""
        project = Project.query.get_or_404(project_id)
        data = request.get_json()
        
        try:
            if 'name' in data:
                project.name = data['name']
            if 'subject' in data:
                project.subject = data['subject']
            if 'deadline' in data:
                project.deadline = datetime.fromisoformat(data['deadline'])
            if 'description' in data:
                project.description = data['description']
            
            project.updated_at = datetime.utcnow()
            db.session.commit()
            return jsonify(project.to_dict())
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/projects/<int:project_id>', methods=['DELETE'])
    def delete_project(project_id):
        """Удалить проект"""
        project = Project.query.get_or_404(project_id)
        
        try:
            db.session.delete(project)
            db.session.commit()
            return jsonify({'message': 'Project deleted'}), 200
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== УПРАВЛЕНИЕ ЗАДАЧАМИ ====================
    @app.route('/api/projects/<int:project_id>/tasks', methods=['POST'])
    def create_task(project_id):
        """Создать новую задачу"""
        project = Project.query.get_or_404(project_id)
        data = request.get_json()
        
        try:
            task = Task(
                project_id=project_id,
                title=data['title'],
                description=data.get('description', ''),
                order=len(project.tasks)
            )
            db.session.add(task)
            db.session.commit()
            return jsonify(task.to_dict()), 201
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/tasks/<int:task_id>', methods=['PUT'])
    def update_task(task_id):
        """Обновить задачу"""
        task = Task.query.get_or_404(task_id)
        data = request.get_json()
        
        try:
            if 'title' in data:
                task.title = data['title']
            if 'description' in data:
                task.description = data['description']
            if 'completed' in data:
                task.completed = data['completed']
            if 'order' in data:
                task.order = data['order']
            
            task.updated_at = datetime.utcnow()
            db.session.commit()
            return jsonify(task.to_dict())
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
    def delete_task(task_id):
        """Удалить задачу"""
        task = Task.query.get_or_404(task_id)
        
        try:
            db.session.delete(task)
            db.session.commit()
            return jsonify({'message': 'Task deleted'}), 200
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== ЧАТ ====================
    @app.route('/api/projects/<int:project_id>/chat', methods=['GET'])
    def get_chat(project_id):
        """Получить историю чата"""
        project = Project.query.get_or_404(project_id)
        messages = ChatMessage.query.filter_by(project_id=project_id).all()
        return jsonify([m.to_dict() for m in messages])
    
    
    @app.route('/api/projects/<int:project_id>/chat', methods=['POST'])
    def send_message(project_id):
        """Отправить сообщение и получить ответ от бота"""
        project = Project.query.get_or_404(project_id)
        data = request.get_json()
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'Message is empty'}), 400
        
        try:
            # Сохраняем сообщение студента
            student_msg = ChatMessage(
                project_id=project_id,
                sender='student',
                message=user_message
            )
            db.session.add(student_msg)
            db.session.commit()
            
            # Генерируем ответ бота
            project_context = {
                'name': project.name,
                'subject': project.subject,
                'deadline': project.deadline.isoformat() if project.deadline else None
            }
            
            bot_response = app.chatbot.generate_response(user_message, project_context)
            
            # Сохраняем ответ бота
            bot_msg = ChatMessage(
                project_id=project_id,
                sender='bot',
                message=bot_response
            )
            db.session.add(bot_msg)
            db.session.commit()
            
            return jsonify({
                'student_message': student_msg.to_dict(),
                'bot_response': bot_msg.to_dict()
            }), 201
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== ГЕНЕРАЦИЯ СТРУКТУРЫ ОТЧЕТА ====================
    @app.route('/api/projects/<int:project_id>/report-structure', methods=['GET'])
    def get_report_structure(project_id):
        """Генерировать структуру отчета"""
        project = Project.query.get_or_404(project_id)
        
        try:
            structure = app.chatbot.generate_report_structure(project.subject, project.name)
            return jsonify({
                'project_id': project_id,
                'structure': structure
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== ФОРМУЛЫ И ПРИМЕРЫ ====================
    @app.route('/api/formula-example', methods=['POST'])
    def get_formula_example():
        """Получить примеры формул по теме"""
        data = request.get_json()
        topic = data.get('topic', '')
        
        try:
            examples = app.chatbot.generate_formula_example(topic)
            return jsonify({
                'topic': topic,
                'examples': examples
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== ЗАГРУЗКА ФАЙЛОВ ====================
    @app.route('/api/projects/<int:project_id>/files', methods=['POST'])
    def upload_file(project_id):
        """Загрузить файл проекта"""
        project = Project.query.get_or_404(project_id)
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        try:
            filename = secure_filename(file.filename)
            # Добавляем уникальность с временной меткой
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Определяем тип файла
            ext = filename.rsplit('.', 1)[1].lower()
            file_type = 'image' if ext in {'jpg', 'jpeg', 'png', 'gif'} else ext
            
            # Сохраняем информацию в БД
            project_file = ProjectFile(
                project_id=project_id,
                filename=filename,
                original_filename=file.filename,
                file_type=file_type,
                file_size=os.path.getsize(filepath),
                file_path=filepath
            )
            db.session.add(project_file)
            db.session.commit()
            
            return jsonify(project_file.to_dict()), 201
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/files/<int:file_id>', methods=['GET'])
    def download_file(file_id):
        """Скачать файл"""
        project_file = ProjectFile.query.get_or_404(file_id)
        
        try:
            from flask import send_file
            return send_file(project_file.file_path, 
                           as_attachment=True,
                           download_name=project_file.original_filename)
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/files/<int:file_id>/comment', methods=['POST'])
    def add_file_comment(file_id):
        """Добавить комментарий к файлу"""
        project_file = ProjectFile.query.get_or_404(file_id)
        data = request.get_json()
        comment = data.get('comment', '')
        
        try:
            project_file.add_comment(comment)
            db.session.commit()
            return jsonify(project_file.to_dict())
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    @app.route('/api/files/<int:file_id>', methods=['DELETE'])
    def delete_file(file_id):
        """Удалить файл"""
        project_file = ProjectFile.query.get_or_404(file_id)
        
        try:
            # Удаляем физический файл
            if os.path.exists(project_file.file_path):
                os.remove(project_file.file_path)
            
            # Удаляем запись из БД
            db.session.delete(project_file)
            db.session.commit()
            return jsonify({'message': 'File deleted'}), 200
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== НАПОМИНАНИЯ ====================
    @app.route('/api/reminders', methods=['GET'])
    def get_reminders():
        """Получить все напоминания"""
        reminders = Reminder.query.filter_by(sent=False).all()
        return jsonify([r.to_dict() for r in reminders])
    
    
    @app.route('/api/projects/<int:project_id>/reminders', methods=['GET'])
    def get_project_reminders(project_id):
        """Получить напоминания для проекта"""
        reminders = Reminder.query.filter_by(project_id=project_id).all()
        return jsonify([r.to_dict() for r in reminders])
    
    
    @app.route('/api/reminders/<int:reminder_id>/mark-sent', methods=['PUT'])
    def mark_reminder_sent(reminder_id):
        """Отметить напоминание как отправленное"""
        reminder = Reminder.query.get_or_404(reminder_id)
        
        try:
            reminder.sent = True
            db.session.commit()
            return jsonify(reminder.to_dict())
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 400
    
    
    # ==================== СТРАНИЦА ПРОЕКТА ====================
    @app.route('/project/<int:project_id>')
    def project_page(project_id):
        """Страница проекта"""
        project = Project.query.get_or_404(project_id)
        return render_template('project.html', project_id=project_id)
    
    
    return app
