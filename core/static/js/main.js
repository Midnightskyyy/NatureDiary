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
if (quizForm && quizForm.querySelector('.nd-question-card')) {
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
            currentQ.querySelector('input').reportValidity();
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
            const closed = form.classList.toggle('nd-hidden');
            btn.setAttribute('aria-expanded', String(!closed));
            if (!closed) form.querySelector('textarea').focus();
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
// 11. Ареал в каталоге и в форме нового вида
const areas = document.querySelectorAll('.nd-area');
areas.forEach(area => {
    const input = area.querySelector('input[type="search"]');
    const options = [...area.querySelectorAll('label')];
    const clear = area.querySelector('[data-clear]');
    const counter = area.querySelector('[data-count]');

    function refresh() {
        const term = input.value.trim().toLocaleLowerCase('ru');
        let matches = 0;
        for (const label of options) {
            const visible = label.textContent.toLocaleLowerCase('ru').includes(term);
            label.hidden = !visible;
            if (visible) matches++;
        }
        const count = area.querySelectorAll('input:checked').length;
        counter.textContent = count ? String(count) : '';
        clear.disabled = !count;
        area.querySelector('p').hidden = matches !== 0;
    }

    input.addEventListener('input', refresh);
    input.addEventListener('keydown', event => {
        if (event.key === 'Enter') event.preventDefault();
        if (event.key === 'Escape') {
            area.open = false;
            area.querySelector('summary').focus();
        }
    });
    area.addEventListener('toggle', () => {
        if (!area.open) return;
        areas.forEach(other => { if (other !== area) other.open = false; });
        input.focus({preventScroll: true});
    });
    area.addEventListener('change', refresh);
    clear.addEventListener('click', () => {
        const checked = area.querySelectorAll('input:checked');
        checked.forEach(box => { box.checked = false; });
        input.value = '';
        checked[0]?.dispatchEvent(new Event('change', {bubbles:true}));
    });
    refresh();
});
document.addEventListener('click', event => {
    areas.forEach(area => { if (!area.contains(event.target)) area.open = false; });
});

// Обновляем только карточки, чтобы список оставался открытым при множественном выборе.
const catalog = document.querySelector('[data-catalog]');
if (catalog) {
    const grid = document.getElementById('catalog-grid');
    const count = document.querySelector('.nd-catalog-count');
    let pending;
    catalog.addEventListener('change', async event => {
        if (!event.target.matches('select, input[type=checkbox]')) return;
        pending?.abort();
        const controller = new AbortController();
        pending = controller;
        const url = new URL(location.href);
        url.search = new URLSearchParams(new FormData(catalog));
        grid.setAttribute('aria-busy', 'true');
        try {
            const response = await fetch(url, {signal: controller.signal});
            if (!response.ok) throw new Error('Ошибка загрузки каталога');
            const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
            if (controller.signal.aborted) return;
            grid.replaceChildren(...doc.getElementById('catalog-grid').children);
            count.textContent = doc.querySelector('.nd-catalog-count').textContent;
            // Menu actions and the collections link must use the current filters too.
            const links = '.nd-navbar a[href*="trail="], .nd-page-header a[href*="trail="]';
            const fresh = new Map(Array.from(doc.querySelectorAll(links), a => {
                const target = new URL(a.getAttribute('href'), url);
                return [target.pathname, target.href];
            }));
            document.querySelectorAll(links).forEach(a => {
                if (fresh.has(a.pathname)) a.href = fresh.get(a.pathname);
            });
            history.replaceState(null, '', url);
        } catch (error) {
            if (!controller.signal.aborted) catalog.requestSubmit();
        } finally {
            if (pending === controller) grid.removeAttribute('aria-busy');
        }
    });
}
document.querySelectorAll('.nd-filter-panel:not([data-catalog]) select[name]').forEach(select => {
    if (!select.hasAttribute('onchange')) select.addEventListener('change', () => select.form.requestSubmit());
});
window.addEventListener('pageshow', event => {
    if (event.persisted && document.querySelector('.nd-profile-btn')) location.reload();
});

function initPasswordStrength() {
    const passwordInput = document.getElementById('id_password1');
    const strengthContainer = document.querySelector('.nd-password-strength');
    const strengthText = strengthContainer?.querySelector('.nd-password-strength-text');
    
    if (!passwordInput || !strengthContainer) return;
    
    function calculateStrength(password) {
        let score = 0;
        const feedback = [];
        
        if (!password) {
            return { score: 0, text: '' };
        }
        
        // Длина пароля
        if (password.length >= 6) {
            score++;
            feedback.push('✓ Хорошая длина');
        } else {
            feedback.push('✗ Минимум 6 символов');
        }
        
        // Наличие цифр
        if (/\d/.test(password)) {
            score++;
            feedback.push('✓ Есть цифры');
        } else {
            feedback.push('✗ Добавьте цифры');
        }
        
        // Буквы разного регистра
        if (/[a-z]/.test(password) && /[A-Z]/.test(password)) {
            score++;
            feedback.push('✓ Верхний и нижний регистр');
        } else {
            feedback.push('✗ Используйте разные регистры');
        }
        
        // Спецсимволы
        if (/[^a-zA-Z0-9]/.test(password)) {
            score++;
            feedback.push('✓ Спецсимволы');
        } else {
            feedback.push('✗ Добавьте спецсимволы');
        }
        
        // Текст подсказки
        let text = '';
        if (score === 0) text = 'Очень слабый';
        else if (score === 1) text = 'Слабый';
        else if (score === 2) text = 'Средний';
        else if (score === 3) text = 'Хороший';
        else if (score === 4) text = 'Отличный';
        
        return { score, text, feedback };
    }
    
    function updateStrength() {
        const password = passwordInput.value;
        const { score, text } = calculateStrength(password);
        
        strengthContainer.setAttribute('data-strength', score);
        if (strengthText) {
            strengthText.textContent = text;
        }
    }
    
    passwordInput.addEventListener('input', updateStrength);
    
    // Инициализация при загрузке (если поле уже заполнено)
    updateStrength();
}

// ============================================================
// 13. ПЕРЕКЛЮЧАТЕЛЬ ВИДИМОСТИ ПАРОЛЯ
// ============================================================
function initPasswordToggle() {
    const toggleButtons = document.querySelectorAll('.nd-password-toggle');
    
    toggleButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const wrap = btn.closest('.nd-password-wrap');
            const input = wrap?.querySelector('input');
            if (!input) return;
            
            const icon = btn.querySelector('use');
            const isPassword = input.type === 'password';
            
            input.type = isPassword ? 'text' : 'password';
            btn.setAttribute('aria-label', isPassword ? 'Скрыть пароль' : 'Показать пароль');
            if (icon) icon.setAttribute('href', isPassword ? '#eye' : '#eye-slash');
        });
    });
}

// Запуск после загрузки DOM
document.addEventListener('DOMContentLoaded', () => {
    initPasswordStrength();
    initPasswordToggle();
});

// ============================================================
// 14. ПРЕВЬЮ ЗАГРУЖАЕМЫХ ИЗОБРАЖЕНИЙ
// ============================================================
function initFilePreviews() {
    const previewContainers = document.querySelectorAll('.nd-file-preview');
    
    previewContainers.forEach(container => {
        const input = container.querySelector('input[type="file"]');
        const previewBox = container.querySelector('.nd-file-preview-container');
        const previewImage = container.querySelector('.nd-file-preview-image');
        const previewName = container.querySelector('.nd-file-preview-name');
        const previewSize = container.querySelector('.nd-file-preview-size');
        const removeBtn = container.querySelector('.nd-file-preview-remove');
        const errorBox = container.querySelector('.nd-file-preview-error');
        
        if (!input || !previewBox) return;
        
        // Максимальный размер файла (10 МБ)
        let objectURL;
        errorBox.setAttribute('role', 'alert');

        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Б';
            const k = 1024;
            const sizes = ['Б', 'КБ', 'МБ', 'ГБ'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
        }
        
        function resetPreview() {
            if (objectURL) URL.revokeObjectURL(objectURL);
            objectURL = null;
            previewImage.removeAttribute('src');
            previewBox.classList.remove('has-image');
            errorBox.classList.remove('show');
            errorBox.textContent = '';
        }

        function hidePreview() {
            resetPreview();
            input.value = '';
            input.focus();
        }

        input.addEventListener('change', () => {
            resetPreview();
            const file = input.files[0];
            if (!file) return;
            const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase();
            let error = '';
            if (!input.accept.split(',').includes(ext)) error = 'Выберите JPEG, PNG, WebP, HEIC или HEIF.';
            else if (!file.size) error = 'Выбран пустой файл.';
            else if (file.size > Number(input.dataset.imageLimit)) error = 'Размер изображения превышает 20 МБ.';
            if (error) {
                input.value = '';
                errorBox.textContent = error;
                errorBox.classList.add('show');
                return;
            }
            previewName.textContent = file.name;
            previewSize.textContent = formatFileSize(file.size);
            previewBox.classList.add('has-image');
            previewImage.hidden = false;
            objectURL = URL.createObjectURL(file);
            previewImage.onerror = () => {
                if (!objectURL) return;
                previewImage.hidden = true;
                previewSize.textContent += ' · Предпросмотр недоступен в этом браузере';
            };
            previewImage.src = objectURL;
        });

        if (removeBtn) {
            removeBtn.addEventListener('click', function(e) {
                e.preventDefault();
                hidePreview();
            });
        }
    });
}

// Запуск после загрузки DOM
document.addEventListener('DOMContentLoaded', () => {
    initFilePreviews();
});

// ============================================================
// 15. КНОПКА "ВНИЗ" В ЧАТЕ
// ============================================================
function initChatScrollDown() {
    const chatMessages = document.getElementById('chat-messages');
    const scrollDownBtn = document.getElementById('chat-scroll-down');
    const unreadBadge = document.getElementById('chat-unread-badge');
    
    if (!chatMessages || !scrollDownBtn) return;
    
    const SCROLL_THRESHOLD = 150; // Расстояние от низа, при котором кнопка скрывается
    let unreadCount = 0;
    
    // Проверяем, находится ли пользователь внизу чата
    function isAtBottom() {
        const threshold = SCROLL_THRESHOLD;
        return chatMessages.scrollHeight - chatMessages.scrollTop - chatMessages.clientHeight < threshold;
    }
    
    // Обновление видимости кнопки
    function updateButtonVisibility() {
        if (isAtBottom()) {
            scrollDownBtn.setAttribute('hidden', '');
            unreadCount = 0;
            if (unreadBadge) {
                unreadBadge.setAttribute('hidden', '');
                unreadBadge.textContent = '0';
            }
        } else {
            scrollDownBtn.removeAttribute('hidden');
        }
    }
    
    // Плавная прокрутка вниз
    function scrollToBottom(smooth = true) {
        chatMessages.scrollTo({
            top: chatMessages.scrollHeight,
            behavior: smooth ? 'smooth' : 'auto'
        });
    }
    
    // Обработчик скролла
    let scrollTimeout;
    chatMessages.addEventListener('scroll', () => {
        clearTimeout(scrollTimeout);
        scrollTimeout = setTimeout(() => {
            updateButtonVisibility();
        }, 50);
    });
    
    // Обработчик клика по кнопке
    scrollDownBtn.addEventListener('click', () => {
        scrollToBottom(true);
        // Сбрасываем счётчик непрочитанных
        unreadCount = 0;
        if (unreadBadge) {
            unreadBadge.setAttribute('hidden', '');
        }
    });
    
    // Наблюдатель за новыми сообщениями (MutationObserver)
    const observer = new MutationObserver((mutations) => {
        let hasNewMessages = false;
        
        for (const mutation of mutations) {
            if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                hasNewMessages = true;
                break;
            }
        }
        
        if (hasNewMessages) {
            if (isAtBottom()) {
                // Если пользователь внизу — автопрокрутка
                scrollToBottom(false);
            } else {
                // Если пользователь не внизу — увеличиваем счётчик
                unreadCount++;
                if (unreadBadge) {
                    unreadBadge.removeAttribute('hidden');
                    unreadBadge.textContent = unreadCount > 99 ? '99+' : unreadCount;
                }
            }
        }
    });
    
    observer.observe(chatMessages, {
        childList: true,
        subtree: false
    });
    
    // Инициализация: если чат не внизу, показываем кнопку
    setTimeout(() => {
        updateButtonVisibility();
    }, 100);
}

// Запуск после загрузки DOM
document.addEventListener('DOMContentLoaded', () => {
    initChatScrollDown();
});

})();
