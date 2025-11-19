/* Main page JavaScript */

document.addEventListener('DOMContentLoaded', function() {
    loadProjects();
    document.getElementById('createProjectForm').addEventListener('submit', createProject);
});

async function loadProjects() {
    try {
        const response = await fetch('/api/projects');
        const projects = await response.json();
        
        const projectsList = document.getElementById('projectsList');
        projectsList.innerHTML = '';
        
        if (projects.length === 0) {
            projectsList.innerHTML = '<p class="placeholder">У вас нет проектов. Создайте первый!</p>';
            return;
        }
        
        projects.forEach(project => {
            const deadline = new Date(project.deadline);
            const today = new Date();
            const daysLeft = Math.ceil((deadline - today) / (1000 * 60 * 60 * 24));
            
            let deadlineColor = '';
            if (daysLeft < 0) {
                deadlineColor = 'color: #dc3545;'; // Просрочено
            } else if (daysLeft <= 3) {
                deadlineColor = 'color: #ffc107;'; // Близко
            }
            
            const card = document.createElement('div');
            card.className = 'project-card';
            card.onclick = () => goToProject(project.id);
            card.innerHTML = `
                <h3>${project.name}</h3>
                <p><strong>Предмет:</strong> ${project.subject}</p>
                <p><strong>Дедлайн:</strong> <span style="${deadlineColor}">${deadline.toLocaleDateString('ru-RU', {year: 'numeric', month: 'long', day: 'numeric'})}</span></p>
                <p class="deadline" style="margin-top: 5px;">⏰ ${daysLeft > 0 ? daysLeft + ' дней' : 'Просрочено!'}</p>
                <div class="progress">
                    ${project.completed_tasks}/${project.tasks_count} задач выполнено
                </div>
            `;
            projectsList.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading projects:', error);
    }
}

async function createProject(event) {
    event.preventDefault();
    
    const projectData = {
        name: document.getElementById('projectName').value,
        subject: document.getElementById('projectSubject').value,
        deadline: document.getElementById('projectDeadline').value + ':00',
        description: document.getElementById('projectDescription').value
    };
    
    try {
        const response = await fetch('/api/projects', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(projectData)
        });
        
        if (response.ok) {
            closeCreateProjectModal();
            loadProjects();
            document.getElementById('createProjectForm').reset();
        } else {
            const error = await response.json();
            alert('Ошибка: ' + error.error);
        }
    } catch (error) {
        console.error('Error creating project:', error);
        alert('Ошибка при создании проекта');
    }
}

function goToProject(projectId) {
    window.location.href = `/project/${projectId}`;
}

function openCreateProjectModal() {
    document.getElementById('createProjectModal').classList.add('show');
}

function closeCreateProjectModal() {
    document.getElementById('createProjectModal').classList.remove('show');
}

// Закрытие модала при клике вне его
window.onclick = function(event) {
    const modal = document.getElementById('createProjectModal');
    if (event.target === modal) {
        modal.classList.remove('show');
    }
};
