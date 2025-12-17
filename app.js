// DOM Elements
const searchInput = document.getElementById('searchInput');
const resultsGrid = document.getElementById('resultsGrid');
const statsBar = document.getElementById('stats');
const modal = document.getElementById('commandModal');
const modalBody = document.getElementById('modalBody');
const closeBtn = document.querySelector('.close-btn');

let allCommands = [];

// Fetch Data
async function init() {
    try {
        const response = await fetch('commands.json');
        if (!response.ok) throw new Error('Failed to load data');
        allCommands = await response.json();
        
        statsBar.textContent = `Type to search across ${allCommands.length} Linux commands...`;
        
        // Initial Render (limit to first 20 for performance)
        renderCommands(allCommands.slice(0, 20));
        
    } catch (error) {
        statsBar.textContent = `Error loading database: ${error.message}`;
        statsBar.style.color = '#ef4444';
    }
}

// Render Cards
function renderCommands(commands) {
    resultsGrid.innerHTML = '';
    
    if (commands.length === 0) {
        resultsGrid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 40px;">No matching commands found.</div>`;
        return;
    }
    
    commands.forEach(cmd => {
        const card = document.createElement('div');
        card.className = 'card';
        // Highlight logic could go here
        
        card.innerHTML = `
            <h2>${escapeHtml(cmd.title)}</h2>
            <p>${escapeHtml(cmd.description)}</p>
        `;
        
        card.addEventListener('click', () => openModal(cmd));
        resultsGrid.appendChild(card);
    });
}

// Search Logic
searchInput.addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase().trim();
    
    if (!query) {
        renderCommands(allCommands.slice(0, 20));
        return;
    }
    
    // Simple filter
    const sentinal = 100; // Limit results
    const filtered = allCommands.filter(cmd => {
        return cmd.title.toLowerCase().includes(query) || 
               cmd.description.toLowerCase().includes(query);
    });
    
    statsBar.textContent = `Found ${filtered.length} matches`;
    renderCommands(filtered.slice(0, sentinal));
});

// Modal Logic
function openModal(cmd) {
    // Parse Markdown
    // Clean up content: sometimes the title is repeated or there's extra whitespace
    const content = cmd.content;
    
    modalBody.innerHTML = marked.parse(content);
    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden'; // Prevent background scrolling
}

function closeModal() {
    modal.classList.add('hidden');
    document.body.style.overflow = '';
}

closeBtn.addEventListener('click', closeModal);
modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
});

// Keyboard Shortcuts
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !modal.classList.contains('hidden')) {
        closeModal();
    }
    if (e.key === '/' && document.activeElement !== searchInput) {
        e.preventDefault();
        searchInput.focus();
    }
});

// Utility
function escapeHtml(text) {
    if (!text) return '';
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

init();
