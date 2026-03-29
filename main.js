// AI LifeOS Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Initialize tooltips and popovers if using Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Setup theme toggle if available
    setupThemeToggle();

    // Setup alerts auto-close
    setupAutoCloseAlerts();
}

window.toggleTheme = function() {
    document.body.classList.toggle('light-mode');
    const isLight = document.body.classList.contains('light-mode');
    localStorage.setItem('theme', isLight ? 'light' : 'dark');
};

window.setTheme = function(theme) {
    const body = document.body;
    if (theme === 'light') {
        body.classList.add('light-mode');
        body.classList.remove('dark-mode');
    } else {
        body.classList.remove('light-mode');
        body.classList.add('dark-mode');
    }
    localStorage.setItem('theme', theme);
};

function setupThemeToggle() {
    // Restore saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
        document.body.classList.add('light-mode');
    }
    
    // Theme dropdown handlers (for base.html compatibility)
    const themeLinks = document.querySelectorAll('.dropdown-item[href="#"][onclick*="setTheme"]');
    themeLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const themeMatch = this.getAttribute('onclick').match(/['"]([^'"]+)['"]/);
            if (themeMatch) {
                setTheme(themeMatch[1]);
            }
        });
    });
}

function setupAutoCloseAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        if (!alert.classList.contains('alert-sticky')) {
            setTimeout(() => {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }, 5000);
        }
    });
}

// Chart.js Color Palette
const chartColors = {
    primary: '#00d4ff',
    secondary: '#00ff88',
    success: '#00ff88',
    warning: '#ffc107',
    danger: '#ff4444',
    info: '#00d4ff',
    light: '#e0e0e0',
    dark: '#0a0e27'
};

// Utility function to format time
function formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

// Utility function to format date
function formatDate(date) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(date).toLocaleDateString(undefined, options);
}

// Utility function to get priority color
function getPriorityColor(priority) {
    const colors = {
        'urgent': '#ff4444',
        'high': '#ffc107',
        'medium': '#00d4ff',
        'low': '#888888'
    };
    return colors[priority] || '#888888';
}

// API Helper Functions
async function fetchJSON(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: { 'Content-Type': 'application/json', ...options.headers },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Fetch error:', error);
        showAlert('An error occurred. Please try again.', 'error');
        throw error;
    }
}

// Show notification
function showAlert(message, type = 'success') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alertDiv);

    setTimeout(() => {
        const alert = new bootstrap.Alert(alertDiv);
        alert.close();
    }, 5000);
}

// Confirm dialog
function confirmAction(message) {
    return confirm(message);
}

// Task Management Functions
async function toggleTask(taskId) {
    try {
        const result = await fetchJSON(`/tasks/${taskId}/toggle`, {
            method: 'POST'
        });

        if (result.success) {
            showAlert('Task status updated!', 'success');
            setTimeout(() => location.reload(), 1000);
        }
    } catch (error) {
        showAlert('Failed to update task', 'error');
    }
}

async function deleteTask(taskId) {
    if (confirmAction('Are you sure you want to delete this task?')) {
        try {
            await fetch(`/tasks/${taskId}/delete`, { method: 'POST' });
            showAlert('Task deleted successfully!', 'success');
            setTimeout(() => location.reload(), 1000);
        } catch (error) {
            showAlert('Failed to delete task', 'error');
        }
    }
}

// Chart Helper
function createChart(canvasId, type, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) {
        console.warn(`Canvas element #${canvasId} not found`);
        return null;
    }

    return new Chart(ctx, {
        type: type,
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: { position: 'top' }
            },
            ...options
        }
    });
}

// Filter and search helpers
function filterElements(filterFunction) {
    const elements = document.querySelectorAll('[data-filterable]');
    elements.forEach(el => {
        el.style.display = filterFunction(el) ? '' : 'none';
    });
}

// Export functions
window.formatTime = formatTime;
window.formatDate = formatDate;
window.getPriorityColor = getPriorityColor;
window.fetchJSON = fetchJSON;
window.showAlert = showAlert;
window.confirmAction = confirmAction;
window.toggleTask = toggleTask;
window.deleteTask = deleteTask;
window.createChart = createChart;
window.filterElements = filterElements;
