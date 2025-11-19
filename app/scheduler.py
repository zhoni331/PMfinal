"""
Scheduler для отправки напоминаний о дедлайнах
"""
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from app.models import db, Reminder

scheduler = None


def start_scheduler(app):
    """Запустить scheduler для напоминаний"""
    global scheduler
    
    if scheduler is None:
        scheduler = BackgroundScheduler()
        
        # Добавляем job для проверки напоминаний каждую минуту
        scheduler.add_job(
            func=lambda: check_reminders(app),
            trigger="interval",
            minutes=1,
            id='check_reminders',
            replace_existing=True
        )
        
        scheduler.start()
        print("Scheduler started for reminders")


def check_reminders(app):
    """Проверить и отправить напоминания"""
    with app.app_context():
        now = datetime.utcnow()
        
        # Находим все непроверенные напоминания, которые пора отправить
        pending_reminders = Reminder.query.filter(
            Reminder.sent == False,
            Reminder.trigger_date <= now
        ).all()
        
        for reminder in pending_reminders:
            # Здесь можно добавить логику отправки (email, push, etc)
            print(f"Reminder triggered: {reminder.message}")
            
            # Отмечаем как отправленное
            reminder.sent = True
        
        if pending_reminders:
            db.session.commit()
