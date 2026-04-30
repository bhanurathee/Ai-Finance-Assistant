// Global State
let appData = null;
const API_BASE = '/api';

// Currency State
const currencyConfig = {
    'US': { locale: 'en-US', currency: 'USD', symbol: '$' },
    'EU': { locale: 'en-DE', currency: 'EUR', symbol: '€' },
    'IN': { locale: 'en-IN', currency: 'INR', symbol: '₹' }
};
let currentRegion = 'US';

function formatCurrency(amount) {
    const config = currencyConfig[currentRegion];
    return new Intl.NumberFormat(config.locale, { style: 'currency', currency: config.currency }).format(amount);
}

// Chart Instances
let pieChartInstance = null;
let lineChartInstance = null;
let barChartInstance = null;

// DOM Elements
const uploadForm = document.getElementById('uploadForm');
const fileInput = document.getElementById('csvFile');
const fileNameDisplay = document.getElementById('fileName');
const uploadStatus = document.getElementById('uploadStatus');
const uploadBtn = document.getElementById('uploadBtn');

// Fetch initial data
window.addEventListener('DOMContentLoaded', async () => {
    // Check Auth
    try {
        const userRes = await fetch(`${API_BASE}/user`, { credentials: 'same-origin' });
        if (!userRes.ok) {
            document.getElementById('loginOverlay').style.display = 'flex';
            return; // Stop execution, wait for login
        }
        const user = await userRes.json();
        document.getElementById('loginOverlay').style.display = 'none';
        document.getElementById('logoutBtn').style.display = 'block';
        document.getElementById('userAvatar').src = `https://ui-avatars.com/api/?name=${user.name || 'User'}&background=0D8ABC&color=fff`;
    } catch (e) {
        document.getElementById('loginOverlay').style.display = 'flex';
        return;
    }

    // Load summary
    try {
        const response = await fetch(`${API_BASE}/summary`);
        if (response.ok) {
            const data = await response.json();
            appData = data;
            uploadStatus.textContent = 'Loaded saved data from Cloudant.';
            uploadStatus.className = 'status-message status-success';
            updateDashboard();
        }
    } catch (e) {
        console.log("No saved summary found.", e);
    }

    // Load goals
    loadSavedGoals();
});

// Navigation
document.querySelectorAll('.nav-links li').forEach(item => {
    item.addEventListener('click', (e) => {
        document.querySelectorAll('.nav-links li').forEach(nav => nav.classList.remove('active'));
        e.target.classList.add('active');
        
        const targetPage = e.target.getAttribute('data-page');
        document.querySelectorAll('.page-view').forEach(page => page.classList.remove('active-view'));
        document.getElementById(targetPage).classList.add('active-view');
        
        if (targetPage === 'analytics' && appData) {
            renderAnalyticsCharts();
        }
    });
});

// Currency Selector
document.getElementById('currencySelector').addEventListener('change', (e) => {
    currentRegion = e.target.value;
    
    // Update labels
    const symbol = currencyConfig[currentRegion].symbol;
    document.querySelectorAll('.currency-label').forEach(el => el.textContent = symbol);
    
    // Re-render UI
    if (appData) {
        updateDashboard();
        const activePage = document.querySelector('.nav-links li.active').getAttribute('data-page');
        if (activePage === 'analytics') {
            renderAnalyticsCharts();
        }
    } else {
        // Update empty state KPIs if no data yet
        document.getElementById('totalSpending').textContent = formatCurrency(0);
        document.getElementById('totalIncome').textContent = formatCurrency(0);
        document.getElementById('savingsEstimate').textContent = formatCurrency(0);
    }
    loadSavedGoals();
});

// File UI Update
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        fileNameDisplay.textContent = e.target.files[0].name;
    } else {
        fileNameDisplay.textContent = 'No file chosen';
    }
});

// Upload Handler
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const file = fileInput.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    uploadBtn.textContent = 'Analyzing...';
    uploadStatus.textContent = '';
    uploadStatus.className = 'status-message';

    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to upload and process file');
        }

        appData = data;
        uploadStatus.textContent = 'Analysis complete!';
        uploadStatus.className = 'status-message status-success';
        
        updateDashboard();
        
    } catch (error) {
        uploadStatus.textContent = error.message;
        uploadStatus.className = 'status-message status-error';
    } finally {
        uploadBtn.textContent = 'Analyze Behavior';
    }
});

// Update Dashboard UI
function updateDashboard() {
    if (!appData) return;

    // KPI Cards
    document.getElementById('totalSpending').textContent = formatCurrency(appData.dashboard.total_spending);
    document.getElementById('totalIncome').textContent = formatCurrency(appData.dashboard.total_income);
    document.getElementById('savingsEstimate').textContent = formatCurrency(appData.dashboard.savings_estimate);
    
    // Health Score
    document.getElementById('healthScore').textContent = appData.health_score.score;
    const healthLabel = document.getElementById('healthLabel');
    healthLabel.textContent = appData.health_score.label;
    
    // reset badge classes
    healthLabel.className = 'badge';
    if (appData.health_score.label.includes('Good')) healthLabel.classList.add('good');
    else if (appData.health_score.label.includes('Moderate')) healthLabel.classList.add('moderate');
    else healthLabel.classList.add('risky');

    // Insights
    const insightsList = document.getElementById('insightsList');
    insightsList.innerHTML = '';
    appData.insights.forEach(insight => {
        const li = document.createElement('li');
        li.textContent = insight;
        insightsList.appendChild(li);
    });

    // Predictions
    document.getElementById('predictedSpending').textContent = formatCurrency(appData.predictions.end_of_month_spending);
    document.getElementById('savingsTrend').textContent = appData.predictions.savings_trend;
    
    const warningsList = document.getElementById('warningsList');
    warningsList.innerHTML = '';
    appData.predictions.warnings.forEach(warning => {
        const li = document.createElement('li');
        li.textContent = warning;
        warningsList.appendChild(li);
    });

    // Render Dashboard Pie Chart
    renderPieChart();
}

// Chart.js Default Config for Dark Theme
Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = 'Inter';

function renderPieChart() {
    const ctx = document.getElementById('categoryPieChart').getContext('2d');
    const chartData = appData.charts.pie_chart;
    
    const labels = Object.keys(chartData);
    const data = Object.values(chartData);
    
    const backgroundColors = [
        '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'
    ];

    if (pieChartInstance) pieChartInstance.destroy();

    pieChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: backgroundColors,
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right' }
            },
            cutout: '70%'
        }
    });
}

function renderAnalyticsCharts() {
    if (!appData) return;

    // Line Chart
    const lineCtx = document.getElementById('monthlyLineChart').getContext('2d');
    const lineData = appData.charts.line_chart;
    
    if (lineChartInstance) lineChartInstance.destroy();
    
    const symbol = currencyConfig[currentRegion].symbol;

    lineChartInstance = new Chart(lineCtx, {
        type: 'line',
        data: {
            labels: Object.keys(lineData),
            datasets: [{
                label: `Monthly Spending (${symbol})`,
                data: Object.values(lineData),
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });

    // Bar Chart
    const barCtx = document.getElementById('dailyBarChart').getContext('2d');
    const barData = appData.charts.bar_chart;
    
    if (barChartInstance) barChartInstance.destroy();
    
    barChartInstance = new Chart(barCtx, {
        type: 'bar',
        data: {
            labels: Object.keys(barData),
            datasets: [{
                label: `Daily Spending (${symbol})`,
                data: Object.values(barData),
                backgroundColor: '#10b981',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            }
        }
    });
}

// Purchase Advisor
document.getElementById('advisorForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const price = document.getElementById('itemPrice').value;
    
    if (!price) return;
    
    const monthlyIncome = appData ? appData.dashboard.total_income : 0;
    const currentSavings = appData ? appData.dashboard.savings_estimate : 0;
    
    try {
        const response = await fetch(`${API_BASE}/advisor`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                price: price,
                monthly_income: monthlyIncome,
                current_savings: currentSavings
            })
        });

        const data = await response.json();
        
        const resultContainer = document.getElementById('advisorResult');
        const recommendText = document.getElementById('advisorRecommend');
        const reasonText = document.getElementById('advisorReason');
        
        resultContainer.style.display = 'block';
        resultContainer.className = 'advisor-result';
        
        recommendText.textContent = data.recommendation;
        reasonText.textContent = data.reason;
        
        if (data.recommendation === 'Recommended') {
            resultContainer.classList.add('result-recommended');
            recommendText.style.color = 'var(--accent-color)';
        } else if (data.recommendation === 'Risky') {
            resultContainer.classList.add('result-risky');
            recommendText.style.color = 'var(--warning-color)';
        } else {
            resultContainer.classList.add('result-not-recommended');
            recommendText.style.color = 'var(--danger-color)';
        }
        
    } catch (error) {
        console.error("Advisor Error:", error);
    }
});

// Goals Tracking
document.getElementById('goalsForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const amount = document.getElementById('goalAmount').value;
    const months = document.getElementById('targetMonths').value;
    
    if (!amount || !months) return;
    
    const monthlyIncome = appData ? appData.dashboard.total_income : 0;
    const currentSavings = appData ? appData.dashboard.savings_estimate : 0;
    
    try {
        const response = await fetch(`${API_BASE}/goals/evaluate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                goal_amount: amount,
                target_months: months,
                monthly_income: monthlyIncome,
                current_savings: currentSavings
            })
        });

        const data = await response.json();
        
        const resultContainer = document.getElementById('goalsResult');
        const statusText = document.getElementById('goalsStatus');
        const reasonText = document.getElementById('goalsReason');
        
        resultContainer.style.display = 'block';
        resultContainer.className = 'advisor-result'; // Reuse styling
        
        statusText.textContent = data.status;
        reasonText.textContent = data.recommendation;
        
        if (data.status === 'On Track') {
            resultContainer.classList.add('result-recommended');
            statusText.style.color = 'var(--accent-color)';
        } else if (data.status === 'Needs Adjustment') {
            resultContainer.classList.add('result-risky');
            statusText.style.color = 'var(--warning-color)';
        } else {
            resultContainer.classList.add('result-not-recommended');
            statusText.style.color = 'var(--danger-color)';
        }
        
        loadSavedGoals(); // Refresh goals list
        
    } catch (error) {
        console.error("Goals Error:", error);
    }
});

async function loadSavedGoals() {
    try {
        const response = await fetch(`${API_BASE}/goals`);
        if (response.ok) {
            const goals = await response.json();
            const list = document.getElementById('savedGoalsList');
            if (goals && goals.length > 0) {
                list.innerHTML = '';
                goals.forEach(g => {
                    const li = document.createElement('li');
                    let badgeClass = 'risky';
                    if (g.status === 'On Track') badgeClass = 'good';
                    else if (g.status === 'Needs Adjustment') badgeClass = 'moderate';
                    
                    li.innerHTML = `<strong>${g.goal_name || 'Goal'}</strong>: ${formatCurrency(g.goal_amount)} in ${g.target_months} months <br>
                    <span class="badge ${badgeClass}" style="margin-top: 8px; display: inline-block;">${g.status}</span>`;
                    list.appendChild(li);
                });
            }
        }
    } catch (e) {
        console.log("Error loading goals:", e);
    }
}

// ==========================================
// Scan Receipt Logic (OCR)
// ==========================================

const scanForm = document.getElementById('scanForm');
const receiptFileInput = document.getElementById('receiptFile');
const scanFileName = document.getElementById('scanFileName');
const scanStatus = document.getElementById('scanStatus');

if (receiptFileInput) {
    receiptFileInput.addEventListener('change', function() {
        if(this.files.length > 0) {
            scanFileName.textContent = this.files[0].name;
        } else {
            scanFileName.textContent = 'No file chosen';
        }
    });
}

if (scanForm) {
    scanForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (receiptFileInput.files.length === 0) return;
        
        scanStatus.textContent = 'Scanning receipt using Watson AI...';
        scanStatus.className = 'status-message';
        
        const formData = new FormData();
        formData.append('receipt', receiptFileInput.files[0]);
        
        try {
            const response = await fetch(`${API_BASE}/scan-receipt`, {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            if (response.ok) {
                const confirmAdd = confirm(`Watson extracted:\n\nVendor: ${data.vendor}\nAmount: ${formatCurrency(data.amount)}\nCategory: ${data.category}\n\nDo you want to add this to your dashboard?`);
                
                if (confirmAdd && appData) {
                    // Update local state
                    appData.dashboard.total_spending += data.amount;
                    appData.dashboard.savings_estimate -= data.amount;
                    
                    if (appData.charts.pie_chart[data.category]) {
                        appData.charts.pie_chart[data.category] += data.amount;
                    } else {
                        appData.charts.pie_chart[data.category] = data.amount;
                    }
                    
                    // Save updated summary to Cloudant
                    await fetch(`${API_BASE}/summary`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(appData)
                    });
                    
                    scanStatus.textContent = 'Receipt added successfully!';
                    scanStatus.className = 'status-message status-success';
                    updateDashboard();
                } else if (!appData) {
                    scanStatus.textContent = 'Please upload a CSV first to initialize your dashboard.';
                    scanStatus.className = 'status-message status-error';
                } else {
                    scanStatus.textContent = 'Receipt scan discarded.';
                    scanStatus.className = 'status-message';
                }
            } else {
                scanStatus.textContent = 'Error: ' + data.error;
                scanStatus.className = 'status-message status-error';
            }
        } catch (error) {
            scanStatus.textContent = 'Server error during scan.';
            scanStatus.className = 'status-message status-error';
            console.error(error);
        }
    });
}
