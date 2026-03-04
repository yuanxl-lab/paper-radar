// Paper Radar - Frontend JavaScript

let allPapers = [];
let filteredPapers = [];
let currentFilter = {
    search: '',
    journal: 'all',
    keyword: 'all',
    time: 'all'
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadPapers();

    // Set up event listeners
    document.getElementById('journal-filter').addEventListener('change', function() {
        currentFilter.journal = this.value;
        applyFilters();
    });

    document.getElementById('time-filter').addEventListener('change', function() {
        currentFilter.time = this.value;
        applyFilters();
    });

    document.getElementById('keyword-filter').addEventListener('change', function() {
        currentFilter.keyword = this.value;
        applyFilters();
    });

    // Auto-refresh every 5 minutes
    setInterval(loadPapers, 5 * 60 * 1000);
});

// Load papers from API
async function loadPapers() {
    try {
        const response = await fetch('/api/papers');
        const data = await response.json();

        allPapers = data.papers || [];
        updateLastUpdate(data.last_update);
        populateFilters();
        applyFilters();

        // Hide loading
        document.getElementById('loading').style.display = 'none';
    } catch (error) {
        console.error('Error loading papers:', error);
        showError('Failed to load papers. Please try again.');
    }
}

// Populate filter dropdowns
function populateFilters() {
    const journals = new Set();
    const keywords = new Set();

    allPapers.forEach(paper => {
        if (paper.journal) journals.add(paper.journal);
        if (paper.matched_keywords) {
            paper.matched_keywords.forEach(kw => keywords.add(kw));
        }
    });

    // Define all configured journals (even if no papers currently)
    const allConfiguredJournals = {
        'Nature Series': [
            'Nature', 'Nature Immunology', 'Nature Medicine', 'Nature Cancer',
            'Nature Neuroscience', 'Nature Cell Biology', 'Nature Biotechnology',
            'Nature Metabolism', 'Nature Protocols', 'Nature Communications',
            'Nature Chemical Biology'
        ],
        'Cell Series': [
            'Cell', 'Cancer Cell', 'Immunity', 'Cell Metabolism', 'Cell Stem Cell',
            'Cell Reports Medicine', 'Neuron', 'Molecular Cell', 'Cell Reports'
        ],
        'Science Series': [
            'Science', 'Science Translational Medicine', 'Science Immunology',
            'Science Advances'
        ],
        'Review Series': [
            'Nature Reviews Cancer', 'Nature Reviews Clinical Oncology',
            'Nature Reviews Drug Discovery', 'Nature Reviews Immunology',
            'Nature Reviews Neuroscience', 'Nature Reviews Disease Primers',
            'Trends in Cancer', 'Trends in Immunology', 'Trends in Neurosciences',
            'Annual Review of Cancer Biology', 'Annual Review of Medicine',
            'Annual Review of Neuroscience', 'Annual Review of Immunology'
        ],
        'Clinical Journals': [
            'New England Journal of Medicine', 'The Lancet', 'The Lancet Oncology',
            'JAMA', 'JAMA Oncology', 'Journal of Clinical Oncology'
        ],
        'Other Journals': [
            'Cancer Discovery', 'Cancer Research', 'Cancer Immunology Research',
            'Clinical Cancer Research', 'Journal of Experimental Medicine',
            'Journal of Clinical Investigation', 'PNAS',
            'Journal for ImmunoTherapy of Cancer'
        ]
    };

    // Populate journal filter - show ALL configured journals
    const journalFilter = document.getElementById('journal-filter');
    let html = '<option value="all">All Journals</option>';

    for (const [category, journalList] of Object.entries(allConfiguredJournals)) {
        html += `<optgroup label="${category}">`;
        journalList.forEach(journal => {
            // Mark journals with papers
            const hasPapers = journals.has(journal);
            const displayName = hasPapers ? journal : `${journal} (no papers)`;
            html += `<option value="${journal}">${displayName}</option>`;
        });
        html += '</optgroup>';
    }

    journalFilter.innerHTML = html;

    // Populate keyword filter
    const keywordFilter = document.getElementById('keyword-filter');
    keywordFilter.innerHTML = '<option value="all">All Keywords</option>';
    Array.from(keywords).sort().forEach(keyword => {
        const option = document.createElement('option');
        option.value = keyword;
        option.textContent = keyword;
        keywordFilter.appendChild(option);
    });
}

// Filter papers based on search and filters
function filterPapers() {
    const searchBox = document.getElementById('search-box');
    currentFilter.search = searchBox.value.toLowerCase();
    applyFilters();
}

// Apply all filters
function applyFilters() {
    filteredPapers = allPapers.filter(paper => {
        // Search filter
        if (currentFilter.search) {
            const searchText = `${paper.title} ${paper.authors} ${paper.journal}`.toLowerCase();
            if (!searchText.includes(currentFilter.search)) {
                return false;
            }
        }

        // Journal filter
        if (currentFilter.journal !== 'all' && paper.journal !== currentFilter.journal) {
            return false;
        }

        // Time filter
        if (currentFilter.time !== 'all') {
            const daysAgo = parseInt(currentFilter.time);
            const cutoffDate = new Date();
            cutoffDate.setDate(cutoffDate.getDate() - daysAgo);

            if (paper.date) {
                const paperDate = new Date(paper.date);
                if (paperDate < cutoffDate) {
                    return false;
                }
            }
        }

        // Keyword filter
        if (currentFilter.keyword !== 'all') {
            if (!paper.matched_keywords || !paper.matched_keywords.includes(currentFilter.keyword)) {
                return false;
            }
        }

        return true;
    });

    displayPapers();
    updateStatistics();
}

// Display papers in the list
function displayPapers() {
    const container = document.getElementById('papers-container');
    const noResults = document.getElementById('no-results');

    if (filteredPapers.length === 0) {
        container.innerHTML = '';
        noResults.style.display = 'block';
        return;
    }

    noResults.style.display = 'none';

    // Group papers by journal series
    const papersByCategory = {
        'Nature Series': [],
        'Cell Series': [],
        'Science Series': [],
        'Review Series': [],
        'Clinical Journals': [],
        'Other Journals': []
    };

    filteredPapers.forEach(paper => {
        const journal = paper.journal || '';
        if (journal.startsWith('Nature') && !journal.includes('Review')) {
            papersByCategory['Nature Series'].push(paper);
        } else if (journal.includes('Cell') || journal === 'Immunity' || journal === 'Neuron' || journal === 'Molecular Cell') {
            papersByCategory['Cell Series'].push(paper);
        } else if (journal.startsWith('Science')) {
            papersByCategory['Science Series'].push(paper);
        } else if (journal.includes('Review') || journal.includes('Reviews') || journal.includes('Trends') || journal.includes('Annual Review')) {
            papersByCategory['Review Series'].push(paper);
        } else if (journal.includes('New England') || journal.includes('Lancet') || journal.includes('JAMA') || journal.includes('Journal of Clinical Oncology')) {
            papersByCategory['Clinical Journals'].push(paper);
        } else {
            papersByCategory['Other Journals'].push(paper);
        }
    });

    // Build HTML with category headers
    let html = '';
    for (const [category, papers] of Object.entries(papersByCategory)) {
        if (papers.length > 0) {
            // Sort papers by date (newest first) within each category
            papers.sort((a, b) => {
                const dateA = a.date || '';
                const dateB = b.date || '';
                // Sort in descending order (newest first)
                return dateB.localeCompare(dateA);
            });

            html += `<div class="category-section">
                        <h2 class="category-header">${category} <span class="category-count">(${papers.length})</span></h2>
                        <div class="category-papers">`;
            papers.forEach(paper => {
                html += createPaperHTML(paper);
            });
            html += `</div></div>`;
        }
    }

    container.innerHTML = html;
}

// Create HTML for a single paper
function createPaperHTML(paper) {
    // Format authors: show first 2 and last 2, hide middle with ...
    let authorsDisplay = paper.authors || 'Authors not available';
    if (paper.authors && paper.authors !== 'Authors not available') {
        const authorList = paper.authors.split(', ').map(a => a.trim()).filter(a => a);
        if (authorList.length > 4) {
            const first2 = authorList.slice(0, 2);
            const last2 = authorList.slice(-2);
            authorsDisplay = first2.join(', ') + ', ... , ' + last2.join(', ');
        }
    }

    return `
        <article class="paper-item">
            <div class="paper-meta">
                <span class="journal-name">${paper.journal || 'Unknown Journal'}</span>
                <span class="paper-date">${paper.date || 'Date unknown'}</span>
            </div>

            <h2 class="paper-title">
                <a href="${paper.url}" target="_blank" rel="noopener noreferrer">
                    ${paper.title}
                </a>
            </h2>

            <div class="paper-authors">${authorsDisplay}</div>

            ${paper.abstract ? `<div class="paper-abstract">${paper.abstract}</div>` : ''}
        </article>
    `;
}

// Update statistics
function updateStatistics() {
    const totalElement = document.getElementById('total-papers');
    const todayElement = document.getElementById('today-papers');

    totalElement.textContent = filteredPapers.length;

    const today = new Date().toISOString().split('T')[0];
    const todayPapers = filteredPapers.filter(p => p.date && p.date.startsWith(today));
    todayElement.textContent = todayPapers.length;
}

// Update last update timestamp
function updateLastUpdate(timestamp) {
    const element = document.getElementById('last-update');
    if (timestamp) {
        const date = new Date(timestamp);
        element.textContent = `Last updated: ${date.toLocaleString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        })}`;
    }
}

// Manual refresh
async function refreshPapers() {
    const button = document.getElementById('refresh-btn');
    button.textContent = 'Refreshing...';
    button.disabled = true;

    try {
        await fetch('/api/update');
        setTimeout(async () => {
            await loadPapers();
            button.textContent = 'Refresh';
            button.disabled = false;
        }, 2000);
    } catch (error) {
        console.error('Error refreshing:', error);
        button.textContent = 'Refresh';
        button.disabled = false;
    }
}

// Show error message
function showError(message) {
    const container = document.getElementById('papers-container');
    container.innerHTML = `<div class="error-message">${message}</div>`;
    document.getElementById('loading').style.display = 'none';
}
