/* Project page JavaScript */

let currentProject = null;

document.addEventListener('DOMContentLoaded', function() {
    loadProjectData();
    setupTabNavigation();
    document.getElementById('editProjectForm').addEventListener('submit', updateProject);
    document.getElementById('addTaskForm').addEventListener('submit', addTask);
});

async function loadProjectData() {
    try {
        const response = await fetch(`/api/projects/${projectId}`);
        currentProject = await response.json();
        
        // Обновляем информацию о проекте
        document.getElementById('projectTitle').textContent = currentProject.name;
        document.getElementById('projectSubject').textContent = currentProject.subject;
        document.getElementById('projectDescription').textContent = currentProject.description || 'Нет описания';
        
        const deadline = new Date(currentProject.deadline);
        document.getElementById('projectDeadline').textContent = 
            deadline.toLocaleDateString('ru-RU', {year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'});
        
        // Обновляем модал редактирования
        document.getElementById('editProjectName').value = currentProject.name;
        document.getElementById('editProjectSubject').value = currentProject.subject;
        document.getElementById('editProjectDeadline').value = new Date(currentProject.deadline).toISOString().slice(0, 16);
        document.getElementById('editProjectDescription').value = currentProject.description || '';
        
        // Загружаем данные для всех вкладок
        updateProjectProgress();
        loadTasks();
        loadChatMessages();
        loadFiles();
        loadReminders();
    } catch (error) {
        console.error('Error loading project:', error);
    }
}

function setupTabNavigation() {
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            
            // Скрываем все вкладки
            tabContents.forEach(content => content.classList.remove('active'));
            tabButtons.forEach(btn => btn.classList.remove('active'));
            
            // Показываем выбранную вкладку
            document.getElementById(tabName).classList.add('active');
            button.classList.add('active');
        });
    });
}

function updateProjectProgress() {
    const total = currentProject.tasks_count;
    const completed = currentProject.completed_tasks;
    const percent = total === 0 ? 0 : Math.round((completed / total) * 100);
    
    const progressFill = document.getElementById('progressFill');
    progressFill.style.width = percent + '%';
    progressFill.textContent = percent + '%';
    
    document.getElementById('progressText').textContent = 
        `${completed} из ${total} задач выполнено (${percent}%)`;
}

// ==================== ЗАДАЧИ ====================

async function loadTasks() {
    try {
        const tasks = currentProject.tasks || [];
        const tasksList = document.getElementById('tasksList');
        tasksList.innerHTML = '';
        
        if (tasks.length === 0) {
            tasksList.innerHTML = '<p class="placeholder">Задач нет. Создайте первую!</p>';
            return;
        }
        
        tasks.forEach(task => {
            const taskItem = document.createElement('div');
            taskItem.className = 'task-item' + (task.completed ? ' completed' : '');
            taskItem.innerHTML = `
                <input type="checkbox" ${task.completed ? 'checked' : ''} 
                       onchange="toggleTask(${task.id}, this.checked)">
                <div class="task-content">
                    <h4>${task.title}</h4>
                    ${task.description ? `<p>${task.description}</p>` : ''}
                </div>
                <div class="task-actions">
                    <button class="btn btn-secondary" onclick="deleteTask(${task.id})">Удалить</button>
                </div>
            `;
            tasksList.appendChild(taskItem);
        });
    } catch (error) {
        console.error('Error loading tasks:', error);
    }
}

async function addTask(event) {
    event.preventDefault();
    
    const taskData = {
        title: document.getElementById('taskTitle').value,
        description: document.getElementById('taskDescription').value
    };
    
    try {
        const response = await fetch(`/api/projects/${projectId}/tasks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(taskData)
        });
        
        if (response.ok) {
            closeAddTaskModal();
            await loadProjectData();
            document.getElementById('addTaskForm').reset();
        }
    } catch (error) {
        console.error('Error adding task:', error);
    }
}

async function toggleTask(taskId, completed) {
    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ completed })
        });
        
        if (response.ok) {
            await loadProjectData();
        }
    } catch (error) {
        console.error('Error updating task:', error);
    }
}

async function deleteTask(taskId) {
    if (!confirm('Удалить задачу?')) return;
    
    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            await loadProjectData();
        }
    } catch (error) {
        console.error('Error deleting task:', error);
    }
}

// ==================== ЧАТ ====================

async function loadChatMessages() {
    try {
        const response = await fetch(`/api/projects/${projectId}/chat`);
        const messages = await response.json();
        
        const chatMessages = document.getElementById('chatMessages');
        if (messages.length === 0) {
            chatMessages.innerHTML = '<div class="system-message"><p>Привет! 👋 Я помощник для вашего учебного проекта. Спрашивайте о теории, помощи с отчётом, примерах кода и формул!</p></div>';
            return;
        }
        
        chatMessages.innerHTML = '<div class="system-message"><p>Привет! 👋 Я помощник для вашего учебного проекта. Спрашивайте о теории, помощи с отчётом, примерах кода и формул!</p></div>';
        
        messages.forEach(msg => {
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + msg.sender;
            messageDiv.innerHTML = `<div class="message-content">${escapeHtml(msg.message)}</div>`;
            chatMessages.appendChild(messageDiv);
        });
        
        // Скроллим вниз
        chatMessages.scrollTop = chatMessages.scrollHeight;
    } catch (error) {
        console.error('Error loading chat:', error);
    }
}

async function sendMessage(event) {
    event.preventDefault();
    
    const chatInput = document.getElementById('chatInput');
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    try {
        const response = await fetch(`/api/projects/${projectId}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message })
        });
        
        if (response.ok) {
            chatInput.value = '';
            await loadChatMessages();
        }
    } catch (error) {
        console.error('Error sending message:', error);
    }
}

// ==================== СТРУКТУРА ОТЧЕТА ====================

async function generateReportStructure() {
    try {
        const button = event.target;
        button.disabled = true;
        button.textContent = 'Генерирование...';
        
        const response = await fetch(`/api/projects/${projectId}/report-structure`);
        const data = await response.json();
        
        document.getElementById('reportStructureContent').innerHTML = 
            `<div class="content-box">${escapeHtml(data.structure)}</div>`;
        
        button.disabled = false;
        button.textContent = 'Сгенерировать';
    } catch (error) {
        console.error('Error generating report:', error);
        button.disabled = false;
        button.textContent = 'Сгенерировать';
    }
}

// ==================== ФАЙЛЫ ====================

async function loadFiles() {
    try {
        const files = currentProject.files || [];
        const filesList = document.getElementById('filesList');
        filesList.innerHTML = '';
        
        if (files.length === 0) {
            filesList.innerHTML = '<p class="placeholder">Файлов нет</p>';
            return;
        }
        
        const fileIcons = {
            'pdf': '📄',
            'docx': '📝',
            'doc': '📝',
            'xlsx': '📊',
            'pptx': '🎁',
            'image': '🖼️',
            'txt': '📄'
        };
        
        files.forEach(file => {
            const icon = fileIcons[file.file_type] || '📎';
            const fileSize = (file.file_size / 1024).toFixed(2) + ' KB';
            
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <div class="file-icon">${icon}</div>
                <div class="file-info">
                    <h4>${file.original_filename}</h4>
                    <div class="file-meta">
                        <span>Размер: ${fileSize}</span>
                        <span>Загружено: ${new Date(file.created_at).toLocaleDateString('ru-RU')}</span>
                    </div>
                    ${file.comments.length > 0 ? `
                        <div class="file-comments">
                            ${file.comments.map(c => `<div class="file-comment">${escapeHtml(c.text)}</div>`).join('')}
                        </div>
                    ` : ''}
                </div>
                <div class="file-actions">
                    <button class="btn btn-secondary" onclick="downloadFile(${file.id})">Скачать</button>
                    <button class="btn btn-secondary" onclick="addFileComment(${file.id})">Комментарий</button>
                    <button class="btn btn-danger" onclick="deleteFile(${file.id})">Удалить</button>
                </div>
            `;
            filesList.appendChild(fileItem);
        });
    } catch (error) {
        console.error('Error loading files:', error);
    }
}

async function uploadFile(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch(`/api/projects/${projectId}/files`, {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            await loadProjectData();
            document.getElementById('fileInput').value = '';
        } else {
            const error = await response.json();
            alert('Ошибка: ' + error.error);
        }
    } catch (error) {
        console.error('Error uploading file:', error);
        alert('Ошибка при загрузке файла');
    }
}

async function downloadFile(fileId) {
    window.location.href = `/api/files/${fileId}`;
}

async function addFileComment(fileId) {
    const comment = prompt('Добавьте комментарий:');
    if (!comment) return;
    
    try {
        const response = await fetch(`/api/files/${fileId}/comment`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ comment })
        });
        
        if (response.ok) {
            await loadProjectData();
        }
    } catch (error) {
        console.error('Error adding comment:', error);
    }
}

async function deleteFile(fileId) {
    if (!confirm('Удалить файл?')) return;
    
    try {
        const response = await fetch(`/api/files/${fileId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            await loadProjectData();
        }
    } catch (error) {
        console.error('Error deleting file:', error);
    }
}

// ==================== НАПОМИНАНИЯ ====================

async function loadReminders() {
    try {
        const response = await fetch(`/api/projects/${projectId}/reminders`);
        const reminders = await response.json();
        
        const remindersList = document.getElementById('remindersList');
        remindersList.innerHTML = '';
        
        if (reminders.length === 0) {
            remindersList.innerHTML = '<p class="placeholder">Напоминаний нет</p>';
            return;
        }
        
        reminders.forEach(reminder => {
            const triggerDate = new Date(reminder.trigger_date);
            const reminderItem = document.createElement('div');
            reminderItem.className = 'reminder-item' + (reminder.sent ? ' sent' : '');
            reminderItem.innerHTML = `
                <div class="reminder-content">
                    <h4>${reminder.reminder_type.toUpperCase()}</h4>
                    <p>${reminder.message}</p>
                    <p style="font-size: 0.85em; color: #999;">
                        Дата: ${triggerDate.toLocaleDateString('ru-RU', {year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'})}
                    </p>
                </div>
                <span>${reminder.sent ? '✓ Отправлено' : '⏳ Ожидание'}</span>
            `;
            remindersList.appendChild(reminderItem);
        });
    } catch (error) {
        console.error('Error loading reminders:', error);
    }
}

// ==================== МОДАЛЬНЫЕ ОКНА ====================

async function updateProject(event) {
    event.preventDefault();
    
    const projectData = {
        name: document.getElementById('editProjectName').value,
        subject: document.getElementById('editProjectSubject').value,
        deadline: document.getElementById('editProjectDeadline').value + ':00',
        description: document.getElementById('editProjectDescription').value
    };
    
    try {
        const response = await fetch(`/api/projects/${projectId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(projectData)
        });
        
        if (response.ok) {
            closeEditProjectModal();
            await loadProjectData();
        }
    } catch (error) {
        console.error('Error updating project:', error);
    }
}

async function deleteProject() {
    if (!confirm('Вы уверены? Это удалит весь проект и все его данные!')) return;
    
    try {
        const response = await fetch(`/api/projects/${projectId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            window.location.href = '/';
        }
    } catch (error) {
        console.error('Error deleting project:', error);
    }
}

function openEditProjectModal() {
    document.getElementById('editProjectModal').classList.add('show');
}

function closeEditProjectModal() {
    document.getElementById('editProjectModal').classList.remove('show');
}

function openAddTaskModal() {
    document.getElementById('addTaskModal').classList.add('show');
}

function closeAddTaskModal() {
    document.getElementById('addTaskModal').classList.remove('show');
}

function openFormulaModal() {
    document.getElementById('formulaModal').classList.add('show');
}

function closeFormulaModal() {
    document.getElementById('formulaModal').classList.remove('show');
}

async function getFormulaExamples(event) {
    event.preventDefault();
    
    const topic = document.getElementById('formulaTopic').value;
    
    try {
        const response = await fetch('/api/formula-example', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ topic })
        });
        
        const data = await response.json();
        document.getElementById('formulaContent').innerHTML = 
            `<div class="content-box">${escapeHtml(data.examples)}</div>`;
    } catch (error) {
        console.error('Error getting formula examples:', error);
    }
}

// ==================== УТИЛИТЫ ====================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Закрытие модальных окон при клике вне их
window.onclick = function(event) {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        if (event.target === modal) {
            modal.classList.remove('show');
        }
    });
};

// Закрытие по кнопке close
document.querySelectorAll('.close').forEach(closeBtn => {
    closeBtn.addEventListener('click', function() {
        this.closest('.modal').classList.remove('show');
    });
});
