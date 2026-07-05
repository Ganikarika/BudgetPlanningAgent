/* AI-Powered Budget Planning Agent - Main Frontend JavaScript */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Sidebar toggling behavior
    const sidebarCollapse = document.getElementById("sidebarCollapse");
    const sidebar = document.getElementById("sidebar");
    if (sidebarCollapse && sidebar) {
        sidebarCollapse.addEventListener("click", function () {
            sidebar.classList.toggle("active");
        });
    }

    // 2. Light / Dark Theme switching
    const toggleSwitch = document.querySelector('.theme-switch input[type="checkbox"]');
    const currentTheme = localStorage.getItem('theme') || 'light';
    
    // Apply current theme
    document.documentElement.setAttribute('data-theme', currentTheme);
    if (toggleSwitch) {
        toggleSwitch.checked = (currentTheme === 'dark');
        
        toggleSwitch.addEventListener('change', function (e) {
            const theme = e.target.checked ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', theme);
            localStorage.setItem('theme', theme);
            // Re-fetch and re-render charts if on dashboard/reports to update themes
            if (typeof renderCharts === "function") {
                renderCharts();
            }
        });
    }

    // 3. Loading Spinner actions
    const spinnerContainer = document.getElementById("spinnerContainer");
    
    window.showLoader = function() {
        if (spinnerContainer) {
            spinnerContainer.classList.add("show");
        }
    };
    
    window.hideLoader = function() {
        if (spinnerContainer) {
            spinnerContainer.classList.remove("show");
        }
    };

    // Attach loader trigger to non-GET forms to give premium responsive feedback
    document.querySelectorAll("form").forEach(form => {
        if (form.method && form.method.toLowerCase() === "post") {
            form.addEventListener("submit", function() {
                // If it's valid, show loader
                if (form.checkValidity()) {
                    window.showLoader();
                }
            });
        }
    });

    // Attach spinner to AI advisor button or report exports
    const refreshAiBtn = document.getElementById("refreshAiBtn");
    if (refreshAiBtn) {
        refreshAiBtn.addEventListener("click", function() {
            window.showLoader();
        });
    }

    // 4. Chart rendering logic
    renderCharts();
});

// Chart.js global configurations and builders
function renderCharts() {
    const isDark = (localStorage.getItem('theme') === 'dark');
    const textColor = isDark ? '#a1a1aa' : '#475569';
    const gridColor = isDark ? 'rgba(63, 63, 70, 0.3)' : 'rgba(226, 232, 240, 0.6)';

    // Common options
    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                labels: {
                    color: textColor,
                    font: { family: 'Outfit', size: 12 }
                }
            }
        },
        scales: {
            x: {
                grid: { color: gridColor },
                ticks: { color: textColor, font: { family: 'Outfit' } }
            },
            y: {
                grid: { color: gridColor },
                ticks: { color: textColor, font: { family: 'Outfit' } }
            }
        }
    };

    // 4a. Expense by Category Chart
    const expCategoryCtx = document.getElementById("expenseCategoryChart");
    if (expCategoryCtx) {
        fetch("/api/chart/expense-by-category")
            .then(res => res.json())
            .then(data => {
                // Destroy old instance if exists to avoid hover glitches
                if (window.expCategoryChartInstance) {
                    window.expCategoryChartInstance.destroy();
                }
                
                window.expCategoryChartInstance = new Chart(expCategoryCtx, {
                    type: 'doughnut',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            data: data.data,
                            backgroundColor: [
                                '#4f46e5', '#06b6d4', '#10b981', '#f59e0b', 
                                '#ef4444', '#ec4899', '#8b5cf6', '#3b82f6', '#6b7280'
                            ],
                            borderWidth: isDark ? 2 : 1,
                            borderColor: isDark ? '#18181b' : '#fff'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'right',
                                labels: { color: textColor, font: { family: 'Outfit' } }
                            }
                        }
                    }
                });
            });
    }

    // 4b. Monthly Spending Line Chart
    const monthlySpendingCtx = document.getElementById("monthlySpendingChart");
    if (monthlySpendingCtx) {
        fetch("/api/chart/monthly-spending")
            .then(res => res.json())
            .then(data => {
                if (window.monthlySpendingChartInstance) {
                    window.monthlySpendingChartInstance.destroy();
                }
                
                window.monthlySpendingChartInstance = new Chart(monthlySpendingCtx, {
                    type: 'line',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            label: 'Monthly Expense (INR)',
                            data: data.data,
                            borderColor: '#4f46e5',
                            backgroundColor: 'rgba(79, 70, 229, 0.1)',
                            fill: true,
                            tension: 0.3,
                            borderWidth: 3
                        }]
                    },
                    options: chartOptions
                });
            });
    }

    // 4c. Income vs Expenses Bar Chart
    const incomeVsExpenseCtx = document.getElementById("incomeVsExpenseChart");
    if (incomeVsExpenseCtx) {
        fetch("/api/chart/income-vs-expense")
            .then(res => res.json())
            .then(data => {
                if (window.incomeVsExpenseChartInstance) {
                    window.incomeVsExpenseChartInstance.destroy();
                }
                
                window.incomeVsExpenseChartInstance = new Chart(incomeVsExpenseCtx, {
                    type: 'bar',
                    data: {
                        labels: data.labels,
                        datasets: [{
                            data: data.data,
                            backgroundColor: ['#10b981', '#ef4444'],
                            borderRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: {
                                grid: { display: false },
                                ticks: { color: textColor, font: { family: 'Outfit' } }
                            },
                            y: {
                                grid: { color: gridColor },
                                ticks: { color: textColor, font: { family: 'Outfit' } }
                            }
                        }
                    }
                });
            });
    }

    // 4d. Savings Progress Grouped Bars
    const savingsProgressCtx = document.getElementById("savingsProgressChart");
    if (savingsProgressCtx) {
        fetch("/api/chart/savings-progress")
            .then(res => res.json())
            .then(data => {
                if (window.savingsProgressChartInstance) {
                    window.savingsProgressChartInstance.destroy();
                }
                
                window.savingsProgressChartInstance = new Chart(savingsProgressCtx, {
                    type: 'bar',
                    data: {
                        labels: data.labels,
                        datasets: [
                            {
                                label: 'Saved Progress (INR)',
                                data: data.currents,
                                backgroundColor: '#10b981',
                                borderRadius: 6
                            },
                            {
                                label: 'Goal Target (INR)',
                                data: data.targets,
                                backgroundColor: '#e2e8f0',
                                borderRadius: 6
                            }
                        ]
                    },
                    options: chartOptions
                });
            });
    }

    // 4e. Budget Distribution Comparison Grouped Bars
    const budgetDistributionCtx = document.getElementById("budgetDistributionChart");
    if (budgetDistributionCtx) {
        fetch("/api/chart/budget-distribution")
            .then(res => res.json())
            .then(data => {
                if (window.budgetDistributionChartInstance) {
                    window.budgetDistributionChartInstance.destroy();
                }
                
                window.budgetDistributionChartInstance = new Chart(budgetDistributionCtx, {
                    type: 'bar',
                    data: {
                        labels: data.labels,
                        datasets: [
                            {
                                label: 'Recommended Limit (INR)',
                                data: data.recommended,
                                backgroundColor: '#6366f1',
                                borderRadius: 6
                            },
                            {
                                label: 'Actual Spent (INR)',
                                data: data.actual,
                                backgroundColor: '#f43f5e',
                                borderRadius: 6
                            }
                        ]
                    },
                    options: chartOptions
                });
            });
    }
}
