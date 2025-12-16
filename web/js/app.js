// TimeGenie Main App JavaScript

class TimeGenieApp {
    constructor() {
        this.currentView = 'weekly';
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.setupKeyboardShortcuts();
        this.setDefaultDate();
        await this.loadAllData();
        this.updateCharts();
    }

    setupEventListeners() {
        // View selector
        document.getElementById('view-select').addEventListener('change', (e) => {
            this.currentView = e.target.value;
            this.updateCharts();
            this.toggleDateRange();
        });

        // Add task button
        document.getElementById('add-task-btn').addEventListener('click', () => {
            this.showAddTaskModal();
        });

        // Set goal button
        document.getElementById('set-goal-btn').addEventListener('click', () => {
            this.showGoalModal();
        });

        // Modal forms
        document.getElementById('add-task-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addTask();
        });

        document.getElementById('goal-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.setGoal();
        });

        // Modal close buttons
        document.getElementById('cancel-add-task').addEventListener('click', () => {
            this.hideModal('add-task-modal');
        });

        document.getElementById('cancel-goal').addEventListener('click', () => {
            this.hideModal('goal-modal');
        });

        // Update charts button for date range
        document.getElementById('update-charts').addEventListener('click', () => {
            this.updateCharts();
        });

        // Close modals when clicking outside
        document.querySelectorAll('.modal').forEach(modal => {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    this.hideModal(modal.id);
                }
            });
        });
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') {
                return;
            }

            switch(e.key.toLowerCase()) {
                case 'a':
                    this.showAddTaskModal();
                    break;
                case 'g':
                    this.showGoalModal();
                    break;
                case '1':
                    this.currentView = 'weekly';
                    document.getElementById('view-select').value = 'weekly';
                    this.updateCharts();
                    break;
                case '2':
                    this.currentView = 'monthly';
                    document.getElementById('view-select').value = 'monthly';
                    this.updateCharts();
                    break;
                case '3':
                    this.currentView = 'yearly';
                    document.getElementById('view-select').value = 'yearly';
                    this.updateCharts();
                    break;
                case '4':
                    this.currentView = 'tags';
                    document.getElementById('view-select').value = 'tags';
                    this.updateCharts();
                    break;
            }
        });
    }

    setDefaultDate() {
        const today = new Date().toISOString().split('T')[0];
        document.getElementById('task-date').value = today;
        
        // Set date range for tag view
        document.getElementById('start-date').value = new Date(new Date().getFullYear(), new Date().getMonth(), 1).toISOString().split('T')[0];
        document.getElementById('end-date').value = today;
    }

    async loadAllData() {
        try {
            // Load today's stats
            const todayStats = await this.fetch('/api/stats/today');
            this.updateSummaryCards(todayStats, 'today');

            // Load weekly stats
            const weeklyStats = await this.fetch('/api/stats/weekly');
            this.updateSummaryCards(weeklyStats, 'week');

            // Load monthly stats
            const monthlyStats = await this.fetch('/api/stats/monthly');
            this.updateSummaryCards(monthlyStats, 'month');

            // Load goal
            const goal = await this.fetch('/api/goal');
            this.updateGoal(goal);

            // Load today's tasks
            await this.loadTodayTasks();

        } catch (error) {
            console.error('Error loading data:', error);
            this.showError('Failed to load data. Please refresh the page.');
        }
    }

    async fetch(endpoint, options = {}) {
        const response = await fetch(endpoint, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return response.json();
    }

    updateSummaryCards(stats, period) {
        const prefix = period === 'today' ? 'today' : period === 'week' ? 'week' : 'month';
        
        document.getElementById(`${prefix}-total`).textContent = `${stats.total_hours.toFixed(1)}h`;
        document.getElementById(`${prefix}-deep`).textContent = `${stats.deep_hours.toFixed(1)}h`;
        document.getElementById(`${prefix}-shallow`).textContent = `${stats.shallow_hours.toFixed(1)}h`;
    }

    updateGoal(goal) {
        if (goal) {
            document.getElementById('goal-text').textContent = `${goal.target_hours}h deep work per ${goal.period}`;
            
            // Get current stats to calculate progress
            this.updateGoalProgress(goal);
        } else {
            document.getElementById('goal-text').textContent = 'No goal set';
            document.getElementById('goal-progress').style.display = 'none';
        }
    }

    async updateGoalProgress(goal) {
        try {
            let currentStats;
            if (goal.period === 'week') {
                currentStats = await this.fetch('/api/stats/weekly');
            } else {
                currentStats = await this.fetch('/api/stats/monthly');
            }

            if (currentStats.goal_progress !== null) {
                const progress = Math.min(currentStats.goal_progress, 100);
                document.getElementById('progress-fill').style.width = `${progress}%`;
                document.getElementById('progress-text').textContent = `${progress.toFixed(1)}%`;
                document.getElementById('goal-progress').style.display = 'block';
            }
        } catch (error) {
            console.error('Error updating goal progress:', error);
        }
    }

    async loadTodayTasks() {
        try {
            const tasks = await this.fetch('/api/tasks?date=' + new Date().toISOString().split('T')[0]);
            this.renderTasks(tasks);
        } catch (error) {
            console.error('Error loading tasks:', error);
        }
    }

    renderTasks(tasks) {
        const tasksList = document.getElementById('tasks-list');
        
        if (tasks.length === 0) {
            tasksList.innerHTML = '<p>No tasks for today.</p>';
            return;
        }

        tasksList.innerHTML = tasks.map(task => `
            <div class="task-item">
                <div class="task-info">
                    <div class="task-description">${this.escapeHtml(task.description)}</div>
                    <div class="task-meta">
                        <span class="task-tag">${this.escapeHtml(task.tag)}</span>
                        <span class="task-hours">${task.hours}h</span>
                        <span class="task-type ${task.work_type}">${task.work_type}</span>
                    </div>
                </div>
            </div>
        `).join('');
    }

    async updateCharts() {
        try {
            let data;
            let chartTitle;

            switch (this.currentView) {
                case 'weekly':
                    data = await this.fetch('/api/stats/weekly');
                    chartTitle = 'Weekly Deep vs Shallow Work';
                    this.renderWeeklyChart(data);
                    break;
                case 'monthly':
                    data = await this.fetch('/api/stats/monthly');
                    chartTitle = 'Monthly Deep vs Shallow Work';
                    this.renderMonthlyChart(data);
                    break;
                case 'yearly':
                    data = await this.fetch('/api/stats/yearly');
                    chartTitle = 'Yearly Overview';
                    this.renderYearlyChart(data);
                    break;
                case 'tags':
                    const startDate = document.getElementById('start-date').value;
                    const endDate = document.getElementById('end-date').value;
                    data = await this.fetch(`/api/stats/tags?start_date=${startDate}&end_date=${endDate}`);
                    chartTitle = 'Hours by Tag';
                    this.renderTagsChart(data);
                    break;
            }

            document.getElementById('chart-title').textContent = chartTitle;
            
            // Always load tag distribution for secondary chart
            this.loadTagDistribution();
            this.loadTrendChart();

        } catch (error) {
            console.error('Error updating charts:', error);
            this.showError('Failed to load chart data.');
        }
    }

    async loadTagDistribution() {
        try {
            const data = await this.fetch('/api/stats/tags');
            this.renderTagDistribution(data);
        } catch (error) {
            console.error('Error loading tag distribution:', error);
        }
    }

    async loadTrendChart() {
        try {
            const data = await this.fetch('/api/stats/monthly');
            this.renderTrendChart(data);
        } catch (error) {
            console.error('Error loading trend chart:', error);
        }
    }

    toggleDateRange() {
        const dateRange = document.getElementById('date-range');
        if (this.currentView === 'tags') {
            dateRange.style.display = 'flex';
        } else {
            dateRange.style.display = 'none';
        }
    }

    showAddTaskModal() {
        document.getElementById('add-task-modal').classList.add('active');
        document.getElementById('task-description').focus();
    }

    showGoalModal() {
        document.getElementById('goal-modal').classList.add('active');
        document.getElementById('goal-hours').focus();
    }

    hideModal(modalId) {
        document.getElementById(modalId).classList.remove('active');
    }

    async addTask() {
        const formData = {
            description: document.getElementById('task-description').value,
            tag: document.getElementById('task-tag').value,
            hours: parseFloat(document.getElementById('task-hours').value),
            work_type: document.getElementById('task-type').value,
            date: document.getElementById('task-date').value
        };

        try {
            await this.fetch('/api/tasks', {
                method: 'POST',
                body: JSON.stringify(formData)
            });

            this.hideModal('add-task-modal');
            document.getElementById('add-task-form').reset();
            this.setDefaultDate();
            
            // Reload data
            await this.loadAllData();
            this.updateCharts();
            
            this.showSuccess('Task added successfully!');
        } catch (error) {
            console.error('Error adding task:', error);
            this.showError('Failed to add task. Please try again.');
        }
    }

    async setGoal() {
        const formData = {
            target_hours: parseFloat(document.getElementById('goal-hours').value),
            period: document.getElementById('goal-period').value
        };

        try {
            await this.fetch('/api/goal', {
                method: 'POST',
                body: JSON.stringify(formData)
            });

            this.hideModal('goal-modal');
            document.getElementById('goal-form').reset();
            
            // Reload goal
            const goal = await this.fetch('/api/goal');
            this.updateGoal(goal);
            
            this.showSuccess('Goal set successfully!');
        } catch (error) {
            console.error('Error setting goal:', error);
            this.showError('Failed to set goal. Please try again.');
        }
    }

    showSuccess(message) {
        this.showToast(message, 'success');
    }

    showError(message) {
        this.showToast(message, 'error');
    }

    showToast(message, type) {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 500;
            z-index: 10000;
            opacity: 0;
            transform: translateY(-20px);
            transition: all 0.3s ease;
            ${type === 'success' ? 'background-color: #10b981;' : 'background-color: #ef4444;'}
        `;

        document.body.appendChild(toast);

        // Show toast
        setTimeout(() => {
            toast.style.opacity = '1';
            toast.style.transform = 'translateY(0)';
        }, 100);

        // Hide and remove toast
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-20px)';
            setTimeout(() => {
                document.body.removeChild(toast);
            }, 300);
        }, 3000);
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.timeGenieApp = new TimeGenieApp();
});

// Chart rendering functions are in charts.js
window.renderWeeklyChart = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderWeeklyChart(data);
    }
};

window.renderMonthlyChart = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderMonthlyChart(data);
    }
};

window.renderYearlyChart = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderYearlyChart(data);
    }
};

window.renderTagsChart = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderTagsChart(data);
    }
};

window.renderTagDistribution = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderTagDistribution(data);
    }
};

window.renderTrendChart = function(data) {
    if (window.timeGenieCharts) {
        window.timeGenieCharts.renderTrendChart(data);
    }
};