/**
 * 💰 Finance Tracker - Frontend Application
 * Modern dashboard with vanilla JS + FastAPI backend
 */

// =============================================================================
// 🌐 КОНСТАНТЫ И СОСТОЯНИЕ
// =============================================================================
const API_BASE = '/api/v1';

const state = {
    token: localStorage.getItem('ft_token'),
    user: JSON.parse(localStorage.getItem('ft_user') || 'null'),
    categories: [],
    transactions: [],
    analytics: null,
    currentMonth: null
};

// =============================================================================
// 🔗 DOM КЭШ (ленивая инициализация)
// =============================================================================
let dom = null;

const getDOM = () => {
    if (dom) return dom;
    
    dom = {
        // Экраны
        landingScreen: document.getElementById('landing-screen'),
        dashboardScreen: document.getElementById('dashboard-screen'),
        
        // Авторизация
        authTabs: document.querySelectorAll('.auth-tab'),
        loginForm: document.getElementById('login-form'),
        registerForm: document.getElementById('register-form'),
        
        // Дашборд
        userEmail: document.getElementById('user-email'),
        logoutBtn: document.getElementById('logout-btn'),
        
        // Summary cards
        summaryIncome: document.getElementById('summary-income'),
        summaryExpense: document.getElementById('summary-expense'),
        summaryBalance: document.getElementById('summary-balance'),
        summaryOperations: document.getElementById('summary-operations'),
        
        // Категории
        categoriesList: document.getElementById('categories-list'),
        addCategoryBtn: document.getElementById('add-category-btn'),
        
        // Транзакции
        transactionsList: document.getElementById('transactions-list'),
        addTransactionBtn: document.getElementById('add-transaction-btn'),
        transactionCategorySelect: document.getElementById('transaction-category-select'),
        
        // Monthly snapshot
        leaderCategory: document.getElementById('leader-category'),
        leaderAmount: document.getElementById('leader-amount'),
        currentMonth: document.getElementById('current-month'),
        
        // Аналитика
        reportMonth: document.getElementById('report-month'),
        loadReportBtn: document.getElementById('load-report-btn'),
        monthlyAnalytics: document.getElementById('monthly-analytics'),
        categoriesBreakdown: document.getElementById('categories-breakdown'),
        
        // Модальные окна
        modalCategory: document.getElementById('modal-category'),
        modalTransaction: document.getElementById('modal-transaction'),
        formCategory: document.getElementById('form-category'),
        formTransaction: document.getElementById('form-transaction'),
        modalCategoryTitle: document.getElementById('modal-category-title'),
        modalTransactionTitle: document.getElementById('modal-transaction-title'),
        closeModals: document.querySelectorAll('.close-modal'),
        
        // Уведомления
        toastContainer: document.getElementById('toast-container')
    };
    
    return dom;
};

// =============================================================================
// 🔧 УТИЛИТЫ
// =============================================================================
const utils = {
    show: el => el?.classList.remove('hidden'),
    hide: el => el?.classList.add('hidden'),
    
    toast: (message, type = 'success') => {
        const { toastContainer } = getDOM();
        if (!toastContainer) return;
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        toastContainer.appendChild(toast);
        
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    },
    
    formatCurrency: (amount) => {
        const num = typeof amount === 'string' ? parseFloat(amount) : amount;
        return new Intl.NumberFormat('ru-RU', {
            style: 'currency',
            currency: 'RUB',
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(num || 0);
    },
    
    formatDate: (dateString) => {
        if (!dateString) return '—';
        const date = new Date(dateString);
        return date.toLocaleDateString('ru-RU', {
            day: '2-digit',
            month: 'short',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    formatMonth: (year, month) => {
        return new Date(year, month - 1).toLocaleDateString('ru-RU', { 
            month: 'long', year: 'numeric' 
        });
    },
    
    // 🔗 HTTP клиент с авторизацией и обработкой ошибок
    async api(path, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (state.token) {
            headers['Authorization'] = `Bearer ${state.token}`;
        }
        
        const response = await fetch(`${API_BASE}${path}`, {
            ...options,
            headers
        });
        
        // Обработка 401
        if (response.status === 401) {
            utils.logout();
            throw new Error('Сессия истекла');
        }
        
        // Обработка ошибок
        if (!response.ok) {
            let errorData;
            try {
                errorData = await response.json();
            } catch {
                throw new Error(`Ошибка сервера: ${response.status}`);
            }
            
            let message = 'Произошла ошибка';
            
            if (typeof errorData.detail === 'string') {
                message = errorData.detail;
            } else if (Array.isArray(errorData.detail)) {
                message = errorData.detail
                    .map(err => {
                        const field = err.loc?.[1] || err.loc?.[0] || 'Поле';
                        return `${field}: ${err.msg || 'Неверное значение'}`;
                    })
                    .join('; ');
            } else if (errorData.message) {
                message = errorData.message;
            }
            
            throw new Error(message);
        }
        
        return response.json();
    },
    
    logout: () => {
        localStorage.removeItem('ft_token');
        localStorage.removeItem('ft_user');
        state.token = null;
        state.user = null;
        utils.render();
        utils.toast('Вы вышли из аккаунта');
    },
    
    // 🎨 Рендер основного состояния
    render: () => {
        const { landingScreen, dashboardScreen, userEmail } = getDOM();
        
        if (state.token && state.user) {
            utils.hide(landingScreen);
            utils.show(dashboardScreen);
            if (userEmail) userEmail.textContent = state.user.email;
        } else {
            utils.show(landingScreen);
            utils.hide(dashboardScreen);
        }
    }
};

// =============================================================================
// 🔐 АВТОРИЗАЦИЯ
// =============================================================================
function setupAuth() {
    const { authTabs, loginForm, registerForm } = getDOM();
    
    // Переключение вкладок авторизации
    authTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            authTabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            
            if (tab.dataset.tab === 'login') {
                utils.hide(registerForm);
                utils.show(loginForm);
            } else {
                utils.hide(loginForm);
                utils.show(registerForm);
            }
        });
    });
    
    // Форма входа
    loginForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const email = document.getElementById('login-email')?.value.trim();
        const password = document.getElementById('login-password')?.value;
        
        try {
            const data = await utils.api('/auth/login', {
                method: 'POST',
                body: JSON.stringify({ email, password })
            });
            
            state.token = data.access_token;
            localStorage.setItem('ft_token', data.access_token);
            
            state.user = await utils.api('/auth/me');
            localStorage.setItem('ft_user', JSON.stringify(state.user));
            
            utils.toast('✓ Успешный вход!');
            utils.render();
            await loadDashboard();
        } catch (err) {
            utils.toast(err.message, 'error');
        }
    });
    
    // Форма регистрации
    registerForm?.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const email = document.getElementById('reg-email')?.value.trim();
        const password = document.getElementById('reg-password')?.value;
        
        try {
            // Валидация
            if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
                throw new Error('Введите корректный email');
            }
            if (password.length < 8) {
                throw new Error('Пароль должен содержать минимум 8 символов');
            }
            
            // Регистрация
            await utils.api('/auth/register', {
                method: 'POST',
                body: JSON.stringify({ email, password })
            });
            
            // Автоматический вход
            const data = await utils.api('/auth/login', {
                method: 'POST',
                body: JSON.stringify({ email, password })
            });
            
            state.token = data.access_token;
            state.user = { email }; // Пока только email
            
            localStorage.setItem('ft_token', state.token);
            localStorage.setItem('ft_user', JSON.stringify(state.user));
            
            // Получаем полные данные пользователя
            state.user = await utils.api('/auth/me');
            localStorage.setItem('ft_user', JSON.stringify(state.user));
            
            utils.toast('✓ Аккаунт создан!');
            utils.render();
            await loadDashboard();
        } catch (err) {
            utils.toast(err.message, 'error');
        }
    });
    
    // Выход
    getDOM().logoutBtn?.addEventListener('click', () => {
        utils.logout();
    });
}

// =============================================================================
// 📊 ЗАГРУЗКА ДАННЫХ ДАШБОРДА
// =============================================================================
async function loadDashboard() {
    try {
        await Promise.all([
            loadCategories(),
            loadTransactions()
        ]);
        updateSummaryCards();
        setupMonthlySnapshot();
    } catch (err) {
        utils.toast('Ошибка загрузки данных', 'error');
    }
}

// 🏷️ Загрузка категорий
async function loadCategories() {
    const { categoriesList, transactionCategorySelect } = getDOM();
    
    try {
        const response = await utils.api('/categories?limit=100');
        state.categories = response.items || [];
        
        // Рендер списка категорий
        if (categoriesList) {
            if (!state.categories.length) {
                categoriesList.innerHTML = '<div class="empty-state">Нет категорий. Создайте первую!</div>';
            } else {
                categoriesList.innerHTML = state.categories.map(cat => `
                    <div class="category-chip ${cat.is_expense ? 'expense' : 'income'}">
                        ${cat.is_expense ? '💸' : '💵'} ${cat.name}
                        <button class="delete-btn" onclick="deleteCategory(${cat.id})" title="Удалить">×</button>
                    </div>
                `).join('');
            }
        }
        
        // Обновление select в форме транзакции
        if (transactionCategorySelect) {
            const options = state.categories.map(cat => 
                `<option value="${cat.id}">${cat.is_expense ? '💸' : '💵'} ${cat.name}</option>`
            ).join('');
            
            transactionCategorySelect.innerHTML = state.categories.length 
                ? `<option value="">Выберите категорию</option>${options}`
                : '<option value="">Сначала создайте категорию</option>';
        }
    } catch (err) {
        console.error('Ошибка загрузки категорий:', err);
    }
}

// 💰 Загрузка транзакций
async function loadTransactions() {
    const { transactionsList } = getDOM();
    
    try {
        const response = await utils.api('/transactions?page=1&limit=10');
        state.transactions = response.items || [];
        
        if (transactionsList) {
            if (!state.transactions.length) {
                transactionsList.innerHTML = '<div class="empty-state">Нет транзакций. Добавьте первую!</div>';
            } else {
                transactionsList.innerHTML = state.transactions.map(txn => {
                    const category = state.categories.find(c => c.id === txn.category_id);
                    const isIncome = txn.amount >= 0;
                    
                    return `
                        <div class="transaction-item ${isIncome ? 'income' : 'expense'}">
                            <span class="transaction-date">${utils.formatDate(txn.transaction_date)}</span>
                            <span class="transaction-category">${category?.name || '—'}</span>
                            <span class="transaction-description" title="${txn.description || ''}">
                                ${txn.description || 'Без описания'}
                            </span>
                            <span class="transaction-amount ${isIncome ? 'positive' : 'negative'}">
                                ${isIncome ? '+' : '−'} ${utils.formatCurrency(Math.abs(txn.amount))}
                            </span>
                        </div>
                    `;
                }).join('');
            }
        }
    } catch (err) {
        console.error('Ошибка загрузки транзакций:', err);
    }
}

// 📈 Обновление summary cards
function updateSummaryCards() {
    const { summaryIncome, summaryExpense, summaryBalance, summaryOperations } = getDOM();
    
    // Считаем за текущий месяц
    const now = new Date();
    const currentMonth = now.getMonth();
    const currentYear = now.getFullYear();
    
    const monthlyTxns = state.transactions.filter(txn => {
        const date = new Date(txn.transaction_date);
        return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
    });
    
    const income = monthlyTxns
        .filter(t => t.amount > 0)
        .reduce((sum, t) => sum + t.amount, 0);
    
    const expense = monthlyTxns
        .filter(t => t.amount < 0)
        .reduce((sum, t) => sum + Math.abs(t.amount), 0);
    
    if (summaryIncome) summaryIncome.textContent = utils.formatCurrency(income);
    if (summaryExpense) summaryExpense.textContent = utils.formatCurrency(expense);
    if (summaryBalance) {
        const balance = income - expense;
        summaryBalance.textContent = utils.formatCurrency(balance);
    }
    if (summaryOperations) {
        summaryOperations.textContent = monthlyTxns.length;
    }
}

// 📅 Настройка monthly snapshot
function setupMonthlySnapshot() {
    const { currentMonth: monthEl } = getDOM();
    const now = new Date();
    
    if (monthEl) {
        monthEl.textContent = utils.formatMonth(now.getFullYear(), now.getMonth() + 1);
    }
    
    // Устанавливаем текущий месяц в селектор отчёта
    const { reportMonth } = getDOM();
    if (reportMonth) {
        const month = String(now.getMonth() + 1).padStart(2, '0');
        reportMonth.value = `${now.getFullYear()}-${month}`;
    }
}

// =============================================================================
// 📈 АНАЛИТИКА И ОТЧЁТЫ
// =============================================================================
async function loadMonthlyReport(year, month) {
    const { monthlyAnalytics, categoriesBreakdown, leaderCategory, leaderAmount } = getDOM();
    
    try {
        // Загружаем отчёт
        const report = await utils.api(`/transactions/reports/monthly?year=${year}&month=${month}`);
        
        // Обновляем snapshot
        if (leaderCategory) {
            const top = report.categories?.[0];
            leaderCategory.textContent = top?.category_name || 'Нет данных';
        }
        if (leaderAmount) {
            const top = report.categories?.[0];
            leaderAmount.textContent = utils.formatCurrency(top?.total_amount || 0);
        }
        
        // Рендер аналитики
        if (monthlyAnalytics) {
            monthlyAnalytics.innerHTML = `
                <div class="summary-cards">
                    <div class="card summary-card income">
                        <h3>Доходы</h3>
                        <div class="value">${utils.formatCurrency(report.total_income)}</div>
                    </div>
                    <div class="card summary-card expense">
                        <h3>Расходы</h3>
                        <div class="value">${utils.formatCurrency(report.total_expense)}</div>
                    </div>
                    <div class="card summary-card balance">
                        <h3>Баланс</h3>
                        <div class="value ${report.balance >= 0 ? '' : 'negative'}">
                            ${utils.formatCurrency(report.balance)}
                        </div>
                    </div>
                </div>
            `;
        }
        
        // Рендер breakdown по категориям
        if (categoriesBreakdown) {
            if (!report.categories?.length) {
                categoriesBreakdown.innerHTML = '<div class="empty-state">Нет данных за этот период</div>';
            } else {
                const maxAmount = Math.max(...report.categories.map(c => c.total_amount));
                
                categoriesBreakdown.innerHTML = report.categories.map(cat => {
                    const percent = maxAmount > 0 ? (cat.total_amount / maxAmount) * 100 : 0;
                    return `
                        <div class="breakdown-item">
                            <div class="breakdown-info">
                                <span class="breakdown-name">${cat.category_name}</span>
                                <span class="breakdown-count">${cat.transaction_count} операций</span>
                                <div class="breakdown-bar">
                                    <div class="breakdown-bar-fill" style="width: ${percent}%"></div>
                                </div>
                            </div>
                            <span class="breakdown-amount">${utils.formatCurrency(cat.total_amount)}</span>
                        </div>
                    `;
                }).join('');
            }
        }
        
        utils.toast('✓ Отчёт загружен');
    } catch (err) {
        utils.toast(err.message, 'error');
    }
}

// =============================================================================
// 🛠️ МОДАЛЬНЫЕ ОКНА И CRUD
// =============================================================================
function setupModals() {
    const { 
        addCategoryBtn, addTransactionBtn,
        modalCategory, modalTransaction,
        formCategory, formTransaction,
        modalCategoryTitle, modalTransactionTitle,
        closeModals
    } = getDOM();
    
    // Открытие модалки категории
    addCategoryBtn?.addEventListener('click', () => {
        modalCategoryTitle.textContent = 'Добавить категорию';
        formCategory.reset();
        formCategory.dataset.mode = 'create';
        utils.show(modalCategory);
    });
    
    // Открытие модалки транзакции
    addTransactionBtn?.addEventListener('click', () => {
        modalTransactionTitle.textContent = 'Добавить транзакцию';
        formTransaction.reset();
        formTransaction.dataset.mode = 'create';
        
        // Устанавливаем текущую дату
        const now = new Date();
        const iso = now.toISOString().slice(0, 16);
        const dateInput = formTransaction.querySelector('[name="transaction_date"]');
        if (dateInput) dateInput.value = iso;
        
        utils.show(modalTransaction);
    });
    
    // Закрытие модалок
    closeModals.forEach(btn => {
        btn.addEventListener('click', () => {
            const modalId = btn.dataset.modal;
            const modal = document.getElementById(modalId);
            if (modal) utils.hide(modal);
        });
    });
    
    // Закрытие по клику вне модалки
    [modalCategory, modalTransaction].forEach(modal => {
        modal?.addEventListener('click', (e) => {
            if (e.target === modal) utils.hide(modal);
        });
    });
    
    // Отправка формы категории
    formCategory?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(formCategory);
        const data = {
            name: formData.get('name'),
            is_expense: formData.get('is_expense') === 'true'
        };
        
        try {
            await utils.api('/categories', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            utils.toast('✓ Категория создана');
            utils.hide(modalCategory);
            await loadCategories();
        } catch (err) {
            utils.toast(err.message, 'error');
        }
    });
    
    // Отправка формы транзакции
    formTransaction?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(formTransaction);
        const data = {
            amount: parseFloat(formData.get('amount')),
            category_id: parseInt(formData.get('category_id')),
            transaction_date: formData.get('transaction_date'),
            description: formData.get('description') || null
        };
        
        try {
            await utils.api('/transactions', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            utils.toast('✓ Транзакция создана');
            utils.hide(modalTransaction);
            await Promise.all([loadTransactions(), loadCategories()]);
            updateSummaryCards();
        } catch (err) {
            utils.toast(err.message, 'error');
        }
    });
    
    // Загрузка отчёта
    getDOM().loadReportBtn?.addEventListener('click', () => {
        const { reportMonth } = getDOM();
        const [year, month] = (reportMonth?.value || '').split('-').map(Number);
        
        if (!year || !month) {
            utils.toast('Выберите месяц', 'error');
            return;
        }
        
        loadMonthlyReport(year, month);
    });
}

// =============================================================================
// 🗑️ УДАЛЕНИЕ (глобальные функции)
// =============================================================================
window.deleteCategory = async (id) => {
    if (!confirm('Удалить эту категорию?')) return;
    
    try {
        await utils.api(`/categories/${id}`, { method: 'DELETE' });
        utils.toast('✓ Категория удалена');
        await loadCategories();
    } catch (err) {
        utils.toast(err.message, 'error');
    }
};

// =============================================================================
// 🚀 ИНИЦИАЛИЗАЦИЯ
// =============================================================================
async function init() {
    console.log('🚀 Finance Tracker: запуск...');
    
    // Инициализируем DOM
    getDOM();
    
    // Настраиваем обработчики
    setupAuth();
    setupModals();
    
    // Проверяем авторизацию
    if (state.token) {
        try {
            state.user = await utils.api('/auth/me');
            localStorage.setItem('ft_user', JSON.stringify(state.user));
        } catch {
            utils.logout();
        }
    }
    
    // Рендерим интерфейс
    utils.render();
    
    // Если авторизован — загружаем данные
    if (state.user) {
        await loadDashboard();
    }
    
    console.log('✅ Приложение готово');
}

// Запускаем после загрузки DOM
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}