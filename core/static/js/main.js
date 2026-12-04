/**
Nature Diary — Main JavaScript
Dropdown, toast notifications, theme toggle, chat scroll, quiz navigation,
confetti, discussion replies, catalog view toggle, Lucide icons
*/
(function() {
'use strict';

// ============================================================
// 1. DROPDOWN МЕНЮ ПРОФИЛЯ
// ============================================================
const dropdowns = document.querySelectorAll('.nd-dropdown');
dropdowns.forEach(dropdown => {
    const btn = dropdown.querySelector('.nd-profile-btn');
    if (!btn) return;
    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const isOpen = dropdown.classList.contains('open');
        document.querySelectorAll('.nd-dropdown.open').forEach(d => {
            if (d !== dropdown) {
                d.classList.remove('open');
                d.querySelector('button').setAttribute('aria-expanded', 'false');
            }
        });
        if (isOpen) {
            dropdown.classList.remove('open');
            btn.setAttribute('aria-expanded', 'false');
        } else {
            dropdown.classList.add('open');
            btn.setAttribute('aria-expanded', 'true');
        }
    });
});

document.addEventListener('click', (e) => {
    if (!e.target.closest('.nd-dropdown')) {
        document.querySelectorAll('.nd-dropdown.open').forEach(d => {
            d.classList.remove('open');
            const btn = d.querySelector('button');
            if (btn) btn.setAttribute('aria-expanded', 'false');
        });
    }
});

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.nd-dropdown.open').forEach(d => {
            d.classList.remove('open');
            const btn = d.querySelector('button');
            if (btn) btn.setAttribute('aria-expanded', 'false');
        });
    }
});

// ============================================================
// 2. МОБИЛЬНОЕ МЕНЮ
// ============================================================
const menuToggle = document.querySelector('.nd-menu-toggle');
const mobileMenu = document.querySelector('.nd-mobile-menu');
if (menuToggle && mobileMenu) {
    menuToggle.addEventListener('click', () => {
        const isOpen = mobileMenu.classList.contains('open');
        if (isOpen) {
            mobileMenu.classList.remove('open');
            menuToggle.setAttribute('aria-expanded', 'false');
        } else {
            mobileMenu.classList.add('open');
            menuToggle.setAttribute('aria-expanded', 'true');
        }
    });

    document.addEventListener('click', (e) => {
        if (!mobileMenu.contains(e.target) && !menuToggle.contains(e.target)) {
            mobileMenu.classList.remove('open');
            menuToggle.setAttribute('aria-expanded', 'false');
        }
    });
}

// ============================================================
// 3. TOAST УВЕДОМЛЕНИЯ (автоскрытие)
// ============================================================
const toasts = document.querySelectorAll('.nd-toast');
toasts.forEach((toast, index) => {
    setTimeout(() => {
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }, index * 200);
});

// ============================================================
// 4. ПЕРЕКЛЮЧАТЕЛЬ ТЕМЫ
// ============================================================
const themeToggle = document.getElementById('theme-toggle');
const html = document.documentElement;

const savedTheme = localStorage.getItem('nd-theme');
if (savedTheme) {
    html.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        const currentTheme = html.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        html.setAttribute('data-theme', newTheme);
        localStorage.setItem('nd-theme', newTheme);
        updateThemeIcon(newTheme);
    });
}

function updateThemeIcon(theme) {
    if (!themeToggle) return;
    const lightIcon = themeToggle.querySelector('.theme-icon-light');
    const darkIcon = themeToggle.querySelector('.theme-icon-dark');
    if (theme === 'dark') {
        if (lightIcon) lightIcon.style.display = 'none';
        if (darkIcon) darkIcon.style.display = 'inline-flex';
    } else {
        if (lightIcon) lightIcon.style.display = 'inline-flex';
        if (darkIcon) darkIcon.style.display = 'none';
    }
}

// ============================================================
// 5. ТАБЫ НА СТРАНИЦЕ ВИДА
// ============================================================
const tabs = document.querySelectorAll('.nd-tab');
const tabPanels = document.querySelectorAll('.nd-tab-panel');

tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const targetId = tab.dataset.tab;
        tabs.forEach(t => {
            t.classList.remove('active');
            t.setAttribute('aria-selected', 'false');
        });
        tabPanels.forEach(p => p.classList.remove('active'));
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        document.getElementById(targetId).classList.add('active');
    });
});

// ============================================================
// 6. НАВИГАЦИЯ ПО ВОПРОСАМ КВИЗА
// ============================================================
const quizForm = document.getElementById('quiz-form');
if (quizForm) {
    const questions = quizForm.querySelectorAll('.nd-question-card');
    const totalQuestions = questions.length;
    let currentQuestion = 0;

    const prevBtn = document.getElementById('quiz-prev-btn');
    const nextBtn = document.getElementById('quiz-next-btn');
    const submitBtn = document.getElementById('quiz-submit-btn');
    const progressFill = document.getElementById('quiz-progress-fill');
    const progressText = document.getElementById('quiz-progress-text');

    function updateQuestion() {
        questions.forEach((q, idx) => {
            q.style.display = idx === currentQuestion ? 'block' : 'none';
        });

        prevBtn.disabled = currentQuestion === 0;

        if (currentQuestion === totalQuestions - 1) {
            nextBtn.style.display = 'none';
            submitBtn.style.display = 'inline-flex';
        } else {
            nextBtn.style.display = 'inline-flex';
            submitBtn.style.display = 'none';
        }

        const progress = ((currentQuestion + 1) / totalQuestions) * 100;
        progressFill.style.width = progress + '%';
        progressText.textContent = `Вопрос ${currentQuestion + 1} из ${totalQuestions}`;
    }

    prevBtn.addEventListener('click', () => {
        if (currentQuestion > 0) {
            currentQuestion--;
            updateQuestion();
        }
    });

    nextBtn.addEventListener('click', () => {
        const currentQ = questions[currentQuestion];
        const selected = currentQ.querySelector('input[type="radio"]:checked');
        if (!selected) {
            currentQ.style.animation = 'nd-shake 0.3s ease-in-out';
            setTimeout(() => currentQ.style.animation = '', 300);
            return;
        }
        if (currentQuestion < totalQuestions - 1) {
            currentQuestion++;
            updateQuestion();
        }
    });

    updateQuestion();
}

// ============================================================
// 7. АВТОПРОКРУТКА ЧАТА
// ============================================================
const chatMessages = document.getElementById('chat-messages');
if (chatMessages) {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ============================================================
// 8. CONFETTI ДЛЯ РЕЗУЛЬТАТОВ КВИЗА
// ============================================================
const resultPage = document.querySelector('.nd-result');
if (resultPage) {
    const scoreEl = resultPage.querySelector('.nd-result-score');
    const totalEl = resultPage.querySelector('.nd-result-total');
    if (scoreEl && totalEl) {
        const score = parseInt(scoreEl.textContent);
        const totalMatch = totalEl.textContent.match(/\d+/);
        const total = totalMatch ? parseInt(totalMatch[0]) : 0;
        const percentage = total > 0 ? (score / total) * 100 : 0;
        if (percentage >= 80) {
            createConfetti();
        }
    }
}

function createConfetti() {
    const colors = ['#22c55e', '#f59e0b', '#0ea5e9', '#ef4444', '#8b5cf6', '#ec4899'];
    const confettiCount = 70;
    const duration = 2.2;
    const maxDelay = 0.8;

    for (let i = 0; i < confettiCount; i++) {
        const confetti = document.createElement('div');
        confetti.className = 'nd-confetti';
        confetti.style.left = Math.random() * 100 + 'vw';
        confetti.style.background = colors[Math.floor(Math.random() * colors.length)];

        const delay = Math.random() * maxDelay;
        confetti.style.animationDelay = delay + 's';

        const size = 6 + Math.random() * 8;
        confetti.style.width = size + 'px';
        confetti.style.height = size + 'px';

        if (Math.random() > 0.5) {
            confetti.style.borderRadius = '50%';
        }

        document.body.appendChild(confetti);
        setTimeout(() => confetti.remove(), (delay + duration + 0.3) * 1000);
    }
}

// ============================================================
// 9. КНОПКИ "ОТВЕТИТЬ" В ОБСУЖДЕНИИ
// ============================================================
const replyBtns = document.querySelectorAll('.nd-discussion-reply-btn');
replyBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const postId = btn.dataset.postId;
        const form = document.querySelector(`[data-reply-form="${postId}"]`);
        if (form) {
            form.classList.toggle('nd-hidden');
        }
    });
});

// ============================================================
// 10. ПЕРЕКЛЮЧАТЕЛЬ ВИДА В КАТАЛОГЕ (Сетка / Список)
// ============================================================
function initCatalogViewToggle() {
    const grid = document.getElementById('catalog-grid');
    const toggleBtns = document.querySelectorAll('.nd-view-btn');
    if (!grid || toggleBtns.length === 0) return;

    const savedView = localStorage.getItem('nd-catalog-view') || 'grid';
    applyCatalogView(savedView);

    toggleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const view = btn.dataset.view;
            applyCatalogView(view);
        });
    });

    function applyCatalogView(view) {
        if (view === 'list') {
            grid.classList.add('nd-view-list');
        } else {
            grid.classList.remove('nd-view-list');
        }
        toggleBtns.forEach(b => {
            if (b.dataset.view === view) {
                b.classList.add('active');
                b.setAttribute('aria-pressed', 'true');
            } else {
                b.classList.remove('active');
                b.setAttribute('aria-pressed', 'false');
            }
        });
        localStorage.setItem('nd-catalog-view', view);
    }
}

initCatalogViewToggle();

// ============================================================
// 11. ИНИЦИАЛИЗАЦИЯ LUCIDE ICONS
// ============================================================
function initLucideIcons() {
    if (typeof lucide !== 'undefined' && lucide && typeof lucide.createIcons === 'function') {
        lucide.createIcons();
        console.log('[Lucide] Icons initialized successfully');
        return true;
    }
    return false;
}

// Ждём загрузки DOM, затем пробуем инициализировать иконки
// С повторными попытками, если lucide ещё не загрузился
function waitForLucide(attempts = 0) {
    const maxAttempts = 20;
    const delay = 100;

    if (initLucideIcons()) return;

    if (attempts < maxAttempts) {
        setTimeout(() => waitForLucide(attempts + 1), delay);
    } else {
        console.error('[Lucide] Failed to load after', maxAttempts * delay, 'ms');
        console.error('Check: typeof lucide =', typeof lucide);
    }
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', waitForLucide);
} else {
    waitForLucide();
}

// Экспортируем для использования в других скриптах
window.initLucideIcons = initLucideIcons;

})();