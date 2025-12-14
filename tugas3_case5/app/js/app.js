class TodoApp {
    constructor() {
        this.apiBase = '/api';
        this.init();
        this.loadData();
        
        setInterval(() => this.loadData(), 30000);
    }

    init() {
        document.getElementById('todoForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addTodo();
        });
    }

    async loadData() {
        try {
            await Promise.all([
                this.loadTodos(),
                this.loadStats()
            ]);
            this.updateLastUpdate();
        } catch (error) {
            console.error('Error loading data:', error);
            this.showError('Failed to load data');
        }
    }

    async loadTodos() {
        const response = await fetch(`${this.apiBase}/todos`);
        const data = await response.json();
        
        if (data.success) {
            this.renderTodos(data.data);
        }
    }

    async loadStats() {
        const response = await fetch(`${this.apiBase}/stats`);
        const data = await response.json();
        
        if (data.success) {
            this.renderStats(data.data);
        }
    }

    renderTodos(todos) {
        const container = document.getElementById('todoList');
        
        if (todos.length === 0) {
            container.innerHTML = `
                <div class="text-center py-4 text-muted">
                    <i class="fas fa-inbox fa-3x mb-3 d-block"></i>
                    <p>No todos yet. Add your first todo above!</p>
                </div>
            `;
            return;
        }

        container.innerHTML = todos.map(todo => `
            <div class="list-group-item todo-item ${todo.completed ? 'completed' : ''}" data-id="${todo.id}">
                <div class="d-flex justify-content-between align-items-center">
                    <div class="flex-grow-1">
                        <h6 class="mb-1">${this.escapeHtml(todo.title)}</h6>
                        ${todo.description ? `<p class="mb-1 text-muted small">${this.escapeHtml(todo.description)}</p>` : ''}
                        <small class="text-muted">Created: ${this.formatDate(todo.created_at)}</small>
                    </div>
                    <div class="btn-group">
                        <button class="btn btn-sm ${todo.completed ? 'btn-warning' : 'btn-success'}" 
                                onclick="app.toggleTodo(${todo.id}, ${todo.completed})">
                            <i class="fas fa-${todo.completed ? 'undo' : 'check'}"></i>
                        </button>
                        <button class="btn btn-sm btn-danger" onclick="app.deleteTodo(${todo.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }

    renderStats(stats) {
        document.getElementById('totalTodos').textContent = stats.total;
        document.getElementById('completedTodos').textContent = stats.completed;
        document.getElementById('pendingTodos').textContent = stats.pending;
        document.getElementById('completionRate').textContent = stats.completion_rate + '%';
    }

    async addTodo() {
        const title = document.getElementById('todoTitle').value.trim();
        if (!title) return;

        try {
            const response = await fetch(`${this.apiBase}/todos`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ title })
            });

            const data = await response.json();
            
            if (data.success) {
                document.getElementById('todoTitle').value = '';
                this.loadData();
                this.showSuccess('Todo added successfully!');
            } else {
                this.showError(data.message || 'Failed to add todo');
            }
        } catch (error) {
            console.error('Error adding todo:', error);
            this.showError('Failed to add todo');
        }
    }

    async toggleTodo(id, currentStatus) {
        try {
            const response = await fetch(`${this.apiBase}/todos/${id}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ completed: !currentStatus })
            });

            const data = await response.json();
            
            if (data.success) {
                this.loadData();
                this.showSuccess('Todo updated successfully!');
            } else {
                this.showError(data.message || 'Failed to update todo');
            }
        } catch (error) {
            console.error('Error updating todo:', error);
            this.showError('Failed to update todo');
        }
    }

    async deleteTodo(id) {
        if (!confirm('Are you sure you want to delete this todo?')) return;

        try {
            const response = await fetch(`${this.apiBase}/todos/${id}`, {
                method: 'DELETE'
            });

            const data = await response.json();
            
            if (data.success) {
                this.loadData();
                this.showSuccess('Todo deleted successfully!');
            } else {
                this.showError(data.message || 'Failed to delete todo');
            }
        } catch (error) {
            console.error('Error deleting todo:', error);
            this.showError('Failed to delete todo');
        }
    }

    updateLastUpdate() {
        const now = new Date();
        document.getElementById('lastUpdate').textContent = 
            `Last updated: ${now.toLocaleTimeString()}`;
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    showSuccess(message) {
        this.showToast(message, 'success');
    }

    showError(message) {
        this.showToast(message, 'danger');
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `alert alert-${type} position-fixed`;
        toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        toast.innerHTML = `
            <div class="d-flex justify-content-between align-items-center">
                <span>${message}</span>
                <button type="button" class="btn-close" onclick="this.parentElement.parentElement.remove()"></button>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            if (toast.parentElement) {
                toast.remove();
            }
        }, 3000);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.app = new TodoApp();
});
