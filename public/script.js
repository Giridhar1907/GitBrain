// DOM Elements
const repoUrlInput = document.getElementById('repoUrl');
const indexBtn = document.getElementById('indexBtn');
const indexStatus = document.getElementById('indexStatus');
const chatDisplay = document.getElementById('chatDisplay');
const questionInput = document.getElementById('questionInput');
const askBtn = document.getElementById('askBtn');

// Marked.js Configuration for Markdown Parsing
marked.setOptions({
    breaks: true,
    gfm: true
});

// Auto-resize textarea
questionInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
    if(this.value.trim().length > 0) {
        askBtn.removeAttribute('disabled');
    } else {
        askBtn.setAttribute('disabled', 'true');
    }
});

// Enter key to submit question
questionInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if(!askBtn.disabled) {
            askQuestion();
        }
    }
});

// Enable chat inputs after successful indexing
function enableChat() {
    questionInput.removeAttribute('disabled');
    questionInput.focus();
}

// Index Repository
indexBtn.addEventListener('click', async () => {
    const url = repoUrlInput.value.trim();
    if (!url) {
        showStatus('error', 'Please enter a valid GitHub repository URL.');
        return;
    }

    // UI Updates
    indexBtn.setAttribute('disabled', 'true');
    repoUrlInput.setAttribute('disabled', 'true');
    showStatus('loading', 'Cloning & Parsing Codebase...');

    try {
        const response = await fetch('/api/index', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ repo_url: url })
        });

        const data = await response.json();

        if (response.ok) {
            showStatus('success', data.message || 'Repository successfully indexed!');
            enableChat();
            addMessage('system', `Repository **${url.split('/').pop()}** has been successfully indexed. I've analyzed the codebase and am ready to answer your questions.`);
        } else {
            showStatus('error', data.detail || 'Failed to index repository.');
            indexBtn.removeAttribute('disabled');
            repoUrlInput.removeAttribute('disabled');
        }
    } catch (error) {
        showStatus('error', 'Network error occurred while indexing.');
        indexBtn.removeAttribute('disabled');
        repoUrlInput.removeAttribute('disabled');
        console.error(error);
    }
});

// Show Status Helper
function showStatus(type, message) {
    indexStatus.className = `status-message ${type}`;
    indexStatus.classList.remove('hidden');
    
    if (type === 'loading') {
        indexStatus.innerHTML = `<div class="spinner"></div><span>${message}</span>`;
    } else if (type === 'success') {
        indexStatus.innerHTML = `<i data-lucide="check-circle"></i><span>${message}</span>`;
    } else if (type === 'error') {
        indexStatus.innerHTML = `<i data-lucide="alert-circle"></i><span>${message}</span>`;
    }
    lucide.createIcons();
}

// Add Message to Chat
function addMessage(role, text) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role}-msg`;

    const iconStr = role === 'user' ? '<i data-lucide="user"></i>' : '<i data-lucide="bot"></i>';
    
    // Parse Markdown for system messages, pure text for user
    const content = role === 'system' ? marked.parse(text) : escapeHtml(text);

    msgDiv.innerHTML = `
        ${iconStr}
        <div class="msg-bubble">${content}</div>
    `;

    chatDisplay.appendChild(msgDiv);
    lucide.createIcons();
    scrollToBottom();
}

// Show Typing Indicator
function showTypingIndicator() {
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message system-msg typing';
    msgDiv.id = 'typingIndicator';
    msgDiv.innerHTML = `
        <i data-lucide="bot"></i>
        <div class="msg-bubble">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    chatDisplay.appendChild(msgDiv);
    lucide.createIcons();
    scrollToBottom();
}

// Remove Typing Indicator
function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

// Ask Question
async function askQuestion() {
    const question = questionInput.value.trim();
    if (!question) return;

    // UI Updates
    addMessage('user', question);
    questionInput.value = '';
    questionInput.style.height = 'auto';
    askBtn.setAttribute('disabled', 'true');
    questionInput.setAttribute('disabled', 'true');
    showTypingIndicator();

    try {
        const response = await fetch('/api/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();
        removeTypingIndicator();

        if (response.ok) {
            addMessage('system', data.answer);
        } else {
            addMessage('system', `**Error:** ${data.detail || 'Failed to get answer.'}`);
        }
    } catch (error) {
        removeTypingIndicator();
        addMessage('system', '**Error:** Network error occurred while asking question.');
        console.error(error);
    } finally {
        questionInput.removeAttribute('disabled');
        questionInput.focus();
    }
}

askBtn.addEventListener('click', askQuestion);

// Utility
function scrollToBottom() {
    chatDisplay.scrollTop = chatDisplay.scrollHeight;
}

function escapeHtml(unsafe) {
    return unsafe
         .replace(/&/g, "&amp;")
         .replace(/</g, "&lt;")
         .replace(/>/g, "&gt;")
         .replace(/"/g, "&quot;")
         .replace(/'/g, "&#039;");
}
