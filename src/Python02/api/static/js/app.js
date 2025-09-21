// Task Management System - Web UI Application

let currentTaskId = null;
let tasks = [];

// Initialize app on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    loadTasks();
});

// Initialize application
function initializeApp() {
    // Theme toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);

    // Filters with optimized handlers
    document.getElementById('statusFilter').addEventListener('change', debounce(loadTasks, 100));
    document.getElementById('priorityFilter').addEventListener('change', debounce(loadTasks, 100));
    document.getElementById('searchInput').addEventListener('input', debounce(loadTasks, 300));

    // Buttons with passive listeners where appropriate
    document.getElementById('addTaskBtn').addEventListener('click', () => openTaskModal());
    document.getElementById('exportBtn').addEventListener('click', exportTasks);
    document.getElementById('statsBtn').addEventListener('click', showStatistics);

    // Form
    document.getElementById('taskForm').addEventListener('submit', saveTask);

    // Add passive listeners for better scroll performance
    if (typeof document.body.addEventListener === 'function') {
        // Add passive wheel listeners to prevent scroll blocking
        document.addEventListener('wheel', (e) => {}, { passive: true });
        document.addEventListener('touchstart', (e) => {}, { passive: true });
        document.addEventListener('touchmove', (e) => {}, { passive: true });
    }

    // Load saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.documentElement.classList.add('dark');
    }
}

// Theme toggle
function toggleTheme() {
    document.documentElement.classList.toggle('dark');
    localStorage.setItem('theme', document.documentElement.classList.contains('dark') ? 'dark' : 'light');
}

// Load tasks from API
async function loadTasks() {
    showLoading(true);

    const params = new URLSearchParams();
    const status = document.getElementById('statusFilter').value;
    const priority = document.getElementById('priorityFilter').value;
    const search = document.getElementById('searchInput').value;

    if (status) params.append('status', status);
    if (priority) params.append('priority', priority);
    if (search) params.append('search', search);

    try {
        const response = await fetch(`/api/tasks?${params}`);
        tasks = await response.json();
        renderTasks();
    } catch (error) {
        console.error('Error loading tasks:', error);
        showNotification('Failed to load tasks', 'error');
    } finally {
        showLoading(false);
    }
}

// Render tasks to UI
function renderTasks() {
    const taskList = document.getElementById('taskList');

    if (tasks.length === 0) {
        taskList.innerHTML = `
            <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8 text-center">
                <i class="fas fa-inbox text-6xl text-gray-300 dark:text-gray-600 mb-4"></i>
                <p class="text-gray-500 dark:text-gray-400 text-lg">No tasks found</p>
                <p class="text-gray-400 dark:text-gray-500 mt-2">Create your first task to get started!</p>
            </div>
        `;
        return;
    }

    taskList.innerHTML = tasks.map(task => `
        <div class="task-card bg-white dark:bg-gray-800 rounded-lg shadow-md p-4 priority-${task.priority} fade-in">
            <div class="flex justify-between items-start">
                <div class="flex-1">
                    <div class="flex items-center gap-3 mb-2">
                        <h3 class="text-lg font-semibold text-gray-800 dark:text-white">${escapeHtml(task.title)}</h3>
                        <span class="status-${task.status} px-2 py-1 rounded-full text-xs font-medium">
                            ${formatStatus(task.status)}
                        </span>
                    </div>
                    <p class="text-gray-600 dark:text-gray-400 mb-2">${escapeHtml(task.description || 'No description')}</p>
                    <div class="flex flex-wrap items-center gap-4 text-sm text-gray-500 dark:text-gray-400">
                        <span><i class="fas fa-folder mr-1"></i>${escapeHtml(task.category)}</span>
                        <span class="${getPriorityClass(task.priority)}">
                            <i class="fas fa-flag mr-1"></i>${formatPriority(task.priority)}
                        </span>
                        ${task.due_date ? `<span><i class="fas fa-calendar mr-1"></i>${formatDate(task.due_date)}</span>` : ''}
                    </div>
                    ${task.tags && task.tags.length > 0 ? `
                        <div class="mt-2">
                            ${task.tags.map(tag => `<span class="task-tag">${escapeHtml(tag)}</span>`).join('')}
                        </div>
                    ` : ''}
                </div>
                <div class="flex gap-2">
                    ${task.status !== 'done' && task.status !== 'cancelled' ? `
                        <button onclick="completeTask('${task.id}')" class="p-2 text-green-600 hover:bg-green-50 dark:hover:bg-green-900 rounded-lg transition-colors" title="Complete">
                            <i class="fas fa-check"></i>
                        </button>
                    ` : ''}
                    <button onclick="editTask('${task.id}')" class="p-2 text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900 rounded-lg transition-colors" title="Edit">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button onclick="deleteTask('${task.id}')" class="p-2 text-red-600 hover:bg-red-50 dark:hover:bg-red-900 rounded-lg transition-colors" title="Delete">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

// Open task modal
function openTaskModal(taskId = null) {
    currentTaskId = taskId;
    const modal = document.getElementById('taskModal');
    const modalTitle = document.getElementById('modalTitle');
    const form = document.getElementById('taskForm');

    form.reset();

    if (taskId) {
        modalTitle.textContent = 'Edit Task';
        const task = tasks.find(t => t.id === taskId);
        if (task) {
            document.getElementById('taskTitle').value = task.title;
            document.getElementById('taskCategory').value = task.category;
            document.getElementById('taskDescription').value = task.description || '';
            document.getElementById('taskPriority').value = task.priority;
            document.getElementById('taskStatus').value = task.status;
            document.getElementById('taskTags').value = task.tags ? task.tags.join(', ') : '';
            if (task.due_date) {
                document.getElementById('taskDueDate').value = task.due_date.slice(0, 16);
            }
        }
    } else {
        modalTitle.textContent = 'Add New Task';
    }

    modal.classList.remove('hidden');
}

// Close task modal
function closeTaskModal() {
    document.getElementById('taskModal').classList.add('hidden');
    currentTaskId = null;
}

// Save task (create or update)
async function saveTask(event) {
    event.preventDefault();
    showLoading(true);

    const formData = {
        title: document.getElementById('taskTitle').value,
        category: document.getElementById('taskCategory').value,
        description: document.getElementById('taskDescription').value || null,
        priority: document.getElementById('taskPriority').value,
        status: document.getElementById('taskStatus').value,
        tags: document.getElementById('taskTags').value ?
               document.getElementById('taskTags').value.split(',').map(t => t.trim()).filter(t => t) : [],
        due_date: document.getElementById('taskDueDate').value || null
    };

    try {
        const url = currentTaskId ? `/api/tasks/${currentTaskId}` : '/api/tasks';
        const method = currentTaskId ? 'PUT' : 'POST';

        const response = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(formData)
        });

        if (!response.ok) throw new Error('Failed to save task');

        showNotification(`Task ${currentTaskId ? 'updated' : 'created'} successfully!`, 'success');
        closeTaskModal();
        // Use debounced reload to prevent rapid API calls
        debouncedLoadTasks();
    } catch (error) {
        console.error('Error saving task:', error);
        showNotification('Failed to save task', 'error');
    } finally {
        showLoading(false);
    }
}

// Edit task
function editTask(taskId) {
    openTaskModal(taskId);
}

// Complete task
async function completeTask(taskId) {
    showLoading(true);

    try {
        const response = await fetch(`/api/tasks/${taskId}/complete`, {
            method: 'POST'
        });

        if (!response.ok) throw new Error('Failed to complete task');

        showNotification('Task completed!', 'success');
        debouncedLoadTasks();
    } catch (error) {
        console.error('Error completing task:', error);
        showNotification('Failed to complete task', 'error');
    } finally {
        showLoading(false);
    }
}

// Delete task
async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    showLoading(true);

    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: 'DELETE'
        });

        if (!response.ok) throw new Error('Failed to delete task');

        showNotification('Task deleted successfully!', 'success');
        debouncedLoadTasks();
    } catch (error) {
        console.error('Error deleting task:', error);
        showNotification('Failed to delete task', 'error');
    } finally {
        showLoading(false);
    }
}

// Export tasks
async function exportTasks() {
    const format = confirm('Export as CSV? (Cancel for JSON)') ? 'csv' : 'json';
    showLoading(true);

    try {
        const params = new URLSearchParams();
        params.append('format', format);

        const response = await fetch(`/api/tasks/export?${params}`, {
            method: 'POST'
        });

        const data = await response.json();

        if (format === 'csv') {
            downloadFile(data.data, 'tasks.csv', 'text/csv');
        } else {
            downloadFile(JSON.stringify(data.data, null, 2), 'tasks.json', 'application/json');
        }

        showNotification('Tasks exported successfully!', 'success');
    } catch (error) {
        console.error('Error exporting tasks:', error);
        showNotification('Failed to export tasks', 'error');
    } finally {
        showLoading(false);
    }
}

// Show statistics
async function showStatistics() {
    showLoading(true);

    try {
        const response = await fetch('/api/stats/overview');
        const stats = await response.json();

        const statsContent = document.getElementById('statsContent');
        statsContent.innerHTML = `
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <div class="bg-blue-50 dark:bg-blue-900 p-4 rounded-lg">
                    <p class="text-blue-600 dark:text-blue-300 text-sm">Total Tasks</p>
                    <p class="text-2xl font-bold text-blue-800 dark:text-blue-100">${stats.overview.total}</p>
                </div>
                <div class="bg-green-50 dark:bg-green-900 p-4 rounded-lg">
                    <p class="text-green-600 dark:text-green-300 text-sm">Completed</p>
                    <p class="text-2xl font-bold text-green-800 dark:text-green-100">${stats.overview.completed}</p>
                </div>
                <div class="bg-red-50 dark:bg-red-900 p-4 rounded-lg">
                    <p class="text-red-600 dark:text-red-300 text-sm">Overdue</p>
                    <p class="text-2xl font-bold text-red-800 dark:text-red-100">${stats.overview.overdue}</p>
                </div>
                <div class="bg-purple-50 dark:bg-purple-900 p-4 rounded-lg">
                    <p class="text-purple-600 dark:text-purple-300 text-sm">Avg Completion Time</p>
                    <p class="text-2xl font-bold text-purple-800 dark:text-purple-100">${stats.overview.avgCompletionTime || 0} days</p>
                </div>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                    <h3 class="text-lg font-semibold text-gray-800 dark:text-white mb-3">By Status</h3>
                    <div class="space-y-2">
                        ${Object.entries(stats.byStatus || {}).map(([status, count]) => `
                            <div class="flex justify-between items-center p-2 bg-gray-50 dark:bg-gray-700 rounded">
                                <span class="text-gray-700 dark:text-gray-300">${formatStatus(status)}</span>
                                <span class="font-semibold text-gray-900 dark:text-white">${count}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>

                <div>
                    <h3 class="text-lg font-semibold text-gray-800 dark:text-white mb-3">By Priority</h3>
                    <div class="space-y-2">
                        ${Object.entries(stats.byPriority || {}).map(([priority, count]) => `
                            <div class="flex justify-between items-center p-2 bg-gray-50 dark:bg-gray-700 rounded">
                                <span class="text-gray-700 dark:text-gray-300">${formatPriority(priority)}</span>
                                <span class="font-semibold text-gray-900 dark:text-white">${count}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>

            <div>
                <h3 class="text-lg font-semibold text-gray-800 dark:text-white mb-3">Top Categories</h3>
                <div class="space-y-2">
                    ${Object.entries(stats.byCategory || {}).slice(0, 5).map(([category, count]) => `
                        <div class="flex justify-between items-center p-2 bg-gray-50 dark:bg-gray-700 rounded">
                            <span class="text-gray-700 dark:text-gray-300">${escapeHtml(category)}</span>
                            <span class="font-semibold text-gray-900 dark:text-white">${count}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;

        document.getElementById('statsModal').classList.remove('hidden');
    } catch (error) {
        console.error('Error loading statistics:', error);
        showNotification('Failed to load statistics', 'error');
    } finally {
        showLoading(false);
    }
}

// Close statistics modal
function closeStatsModal() {
    document.getElementById('statsModal').classList.add('hidden');
}

// Utility functions
function showLoading(show) {
    document.getElementById('loadingSpinner').classList.toggle('hidden', !show);
}

function showNotification(message, type = 'info') {
    const colors = {
        success: 'bg-green-500',
        error: 'bg-red-500',
        info: 'bg-blue-500'
    };

    const notification = document.createElement('div');
    notification.className = `fixed top-4 right-4 ${colors[type]} text-white px-6 py-3 rounded-lg shadow-lg z-50 fade-in`;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

function formatStatus(status) {
    const statusMap = {
        'todo': 'Todo',
        'in_progress': 'In Progress',
        'done': 'Done',
        'cancelled': 'Cancelled'
    };
    return statusMap[status] || status;
}

function formatPriority(priority) {
    return priority.charAt(0).toUpperCase() + priority.slice(1);
}

function getPriorityClass(priority) {
    const classes = {
        'low': 'text-blue-600',
        'medium': 'text-yellow-600',
        'high': 'text-orange-600',
        'urgent': 'text-red-600'
    };
    return classes[priority] || '';
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    window.URL.revokeObjectURL(url);
}

function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

// Create debounced version of loadTasks for performance optimization
const debouncedLoadTasks = debounce(loadTasks, 200);