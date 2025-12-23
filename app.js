// VIN Check Application - Frontend JavaScript

const API_BASE_URL = 'http://localhost:5000/api';

// DOM Elements
const vinForm = document.getElementById('vinForm');
const vinInput = document.getElementById('vinInput');
const searchBtn = document.getElementById('searchBtn');
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const results = document.getElementById('results');
const vehicleSpecs = document.getElementById('vehicleSpecs');
const historySummary = document.getElementById('historySummary');
const vehicleHistory = document.getElementById('vehicleHistory');
const historyTimeline = document.getElementById('historyTimeline');
const historyListContainer = document.getElementById('historyListContainer');
const historyTypeFilter = document.getElementById('historyTypeFilter');
const countryFilter = document.getElementById('countryFilter');
const additionalInfo = document.getElementById('additionalInfo');
const exportBtn = document.getElementById('exportBtn');
const searchHistory = document.getElementById('searchHistory');
const historyList = document.getElementById('historyList');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');

// Global state
let allHistory = [];
let filteredHistory = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadSearchHistory();
    vinForm.addEventListener('submit', handleSearch);
    exportBtn.addEventListener('click', exportResults);
    clearHistoryBtn.addEventListener('click', clearHistory);
    historyTypeFilter.addEventListener('change', applyFilters);
    countryFilter.addEventListener('change', applyFilters);
});

// Handle VIN search
async function handleSearch(e) {
    e.preventDefault();
    
    const vin = vinInput.value.trim().toUpperCase();
    
    if (!vin || vin.length < 17) {
        showError('Please enter a valid 17-character VIN number');
        return;
    }

    // Hide previous results
    hideAllSections();
    showLoading();

    try {
        const response = await fetch(`${API_BASE_URL}/lookup/${vin}`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to lookup VIN');
        }

        hideLoading();
        displayResults(data);
        saveToHistory(vin);
        
    } catch (err) {
        hideLoading();
        showError(`Error: ${err.message}. Make sure the backend server is running.`);
    }
}

// Display search results
function displayResults(data) {
    results.classList.remove('hidden');
    
    // Display vehicle specifications
    if (data.specs) {
        displaySpecs(data.specs);
    }
    
    // Display history summary
    if (data.history_summary) {
        displayHistorySummary(data.history_summary, data.sources || []);
    }
    
    // Display history timeline
    if (data.history && data.history.length > 0) {
        allHistory = data.history;
        populateCountryFilter(data.history);
        applyFilters();
    } else {
        historyTimeline.innerHTML = '<p style="text-align: center; color: #666; padding: 20px;">No history records found.</p>';
    }
    
    // Display additional information
    if (data.additional) {
        displayAdditionalInfo(data.additional);
    }

    // Store current results for export
    window.currentResults = data;
}

// Display vehicle specifications
function displaySpecs(specs) {
    vehicleSpecs.innerHTML = '<h3>Vehicle Specifications</h3><div class="spec-grid"></div>';
    const grid = vehicleSpecs.querySelector('.spec-grid');
    
    const specFields = [
        { key: 'make', label: 'Make' },
        { key: 'model', label: 'Model' },
        { key: 'year', label: 'Year' },
        { key: 'manufacturer', label: 'Manufacturer' },
        { key: 'plant', label: 'Plant Country' },
        { key: 'bodyClass', label: 'Body Class' },
        { key: 'engine', label: 'Engine' },
        { key: 'displacement', label: 'Displacement' },
        { key: 'fuelType', label: 'Fuel Type' },
        { key: 'driveType', label: 'Drive Type' },
        { key: 'transmission', label: 'Transmission' },
        { key: 'color', label: 'Color' },
        { key: 'vin', label: 'VIN' }
    ];

    specFields.forEach(field => {
        if (specs[field.key]) {
            const item = document.createElement('div');
            item.className = 'spec-item';
            item.innerHTML = `
                <div class="spec-label">${field.label}</div>
                <div class="spec-value">${specs[field.key]}</div>
            `;
            grid.appendChild(item);
        }
    });
}

// Display history summary
function displayHistorySummary(summary, sources) {
    historySummary.classList.remove('hidden');
    historySummary.innerHTML = `
        <h3>History Summary</h3>
        <div class="summary-stats">
            <div class="summary-stat">
                <div class="summary-stat-value">${summary.total_events || 0}</div>
                <div class="summary-stat-label">Total Events</div>
            </div>
            <div class="summary-stat">
                <div class="summary-stat-value">${summary.countries.length || 0}</div>
                <div class="summary-stat-label">Countries</div>
            </div>
            <div class="summary-stat">
                <div class="summary-stat-value">${sources.length || 0}</div>
                <div class="summary-stat-label">Data Sources</div>
            </div>
            ${summary.date_range ? `
            <div class="summary-stat">
                <div class="summary-stat-value" style="font-size: 1.2em;">${summary.date_range.earliest.split('-')[0]} - ${summary.date_range.latest.split('-')[0]}</div>
                <div class="summary-stat-label">Date Range</div>
            </div>
            ` : ''}
        </div>
        ${summary.countries.length > 0 ? `
        <div style="margin-top: 15px; font-size: 0.9em; opacity: 0.9;">
            <strong>Countries:</strong> ${summary.countries.join(', ')}
        </div>
        ` : ''}
    `;
}

// Display history timeline
function displayHistoryTimeline(history) {
    if (!history || history.length === 0) {
        historyTimeline.innerHTML = '<p style="text-align: center; color: #666; padding: 20px;">No history records match the selected filters.</p>';
        return;
    }
    
    historyTimeline.innerHTML = '<div class="timeline"></div>';
    const timeline = historyTimeline.querySelector('.timeline');
    
    history.forEach(record => {
        const item = document.createElement('div');
        item.className = `timeline-item ${record.type || 'other'}`;
        
        const date = record.normalized_date || record.date || 'Unknown';
        const typeLabel = record.type_label || record.type || 'Event';
        const description = record.description || 'No description';
        const location = record.location || '';
        const country = record.country || '';
        const source = record.source || '';
        
        let locationText = '';
        if (location && country) {
            locationText = `${location}, ${country}`;
        } else if (location) {
            locationText = location;
        } else if (country) {
            locationText = country;
        }
        
        item.innerHTML = `
            <div class="timeline-content">
                <div class="timeline-date">${date}</div>
                <span class="timeline-type">${typeLabel}</span>
                <div class="timeline-description">${description}</div>
                ${locationText ? `<div class="timeline-location">${locationText}</div>` : ''}
                ${source ? `<div class="timeline-source">Source: ${source}</div>` : ''}
            </div>
        `;
        timeline.appendChild(item);
    });
}

// Populate country filter
function populateCountryFilter(history) {
    const countries = new Set();
    history.forEach(record => {
        if (record.country) {
            countries.add(record.country);
        }
    });
    
    countryFilter.innerHTML = '<option value="">All Countries</option>';
    Array.from(countries).sort().forEach(country => {
        const option = document.createElement('option');
        option.value = country;
        option.textContent = country;
        countryFilter.appendChild(option);
    });
}

// Apply filters
function applyFilters() {
    const typeFilter = historyTypeFilter.value;
    const countryFilterValue = countryFilter.value;
    
    filteredHistory = allHistory.filter(record => {
        const typeMatch = !typeFilter || typeFilter === 'all' || record.type === typeFilter;
        const countryMatch = !countryFilterValue || record.country === countryFilterValue;
        return typeMatch && countryMatch;
    });
    
    displayHistoryTimeline(filteredHistory);
}

// Display additional information
function displayAdditionalInfo(info) {
    additionalInfo.innerHTML = '<h3>Additional Information</h3><ul></ul>';
    const ul = additionalInfo.querySelector('ul');
    
    Object.entries(info).forEach(([key, value]) => {
        if (value) {
            const li = document.createElement('li');
            li.innerHTML = `<strong>${formatKey(key)}:</strong> ${value}`;
            ul.appendChild(li);
        }
    });
}

// Format key for display
function formatKey(key) {
    return key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase());
}

// Show/hide sections
function showLoading() {
    loading.classList.remove('hidden');
    searchBtn.disabled = true;
}

function hideLoading() {
    loading.classList.add('hidden');
    searchBtn.disabled = false;
}

function showError(message) {
    error.textContent = message;
    error.classList.remove('hidden');
}

function hideAllSections() {
    error.classList.add('hidden');
    results.classList.add('hidden');
    loading.classList.add('hidden');
}

// Export results
function exportResults() {
    if (!window.currentResults) {
        showError('No results to export');
        return;
    }

    const data = window.currentResults;
    const vin = vinInput.value.trim().toUpperCase();
    const timestamp = new Date().toISOString().split('T')[0];
    
    let content = `VIN CHECK REPORT\n`;
    content += `================\n\n`;
    content += `VIN: ${vin}\n`;
    content += `Date: ${new Date().toLocaleString()}\n\n`;
    
    if (data.specs) {
        content += `VEHICLE SPECIFICATIONS\n`;
        content += `----------------------\n`;
        Object.entries(data.specs).forEach(([key, value]) => {
            if (value) {
                content += `${formatKey(key)}: ${value}\n`;
            }
        });
        content += `\n`;
    }
    
    if (data.history && data.history.length > 0) {
        content += `VEHICLE HISTORY TIMELINE\n`;
        content += `----------------------\n\n`;
        
        // Sort by date for export
        const sortedHistory = [...data.history].sort((a, b) => {
            const dateA = a.normalized_date || a.date || '';
            const dateB = b.normalized_date || b.date || '';
            return dateB.localeCompare(dateA);
        });
        
        sortedHistory.forEach(record => {
            const date = record.normalized_date || record.date || 'Unknown';
            const type = record.type_label || record.type || 'Event';
            const description = record.description || 'No description';
            const location = record.location || '';
            const country = record.country || '';
            const source = record.source || '';
            
            content += `Date: ${date}\n`;
            content += `Type: ${type}\n`;
            content += `Description: ${description}\n`;
            if (location || country) {
                content += `Location: ${location ? location + (country ? ', ' + country : '') : country}\n`;
            }
            if (source) {
                content += `Source: ${source}\n`;
            }
            content += `\n`;
        });
        
        if (data.history_summary) {
            content += `\nHISTORY SUMMARY\n`;
            content += `---------------\n`;
            content += `Total Events: ${data.history_summary.total_events || 0}\n`;
            content += `Countries: ${(data.history_summary.countries || []).join(', ')}\n`;
            if (data.history_summary.date_range) {
                content += `Date Range: ${data.history_summary.date_range.earliest} to ${data.history_summary.date_range.latest}\n`;
            }
            content += `\n`;
        }
    }
    
    if (data.additional) {
        content += `ADDITIONAL INFORMATION\n`;
        content += `----------------------\n`;
        Object.entries(data.additional).forEach(([key, value]) => {
            if (value) {
                content += `${formatKey(key)}: ${value}\n`;
            }
        });
    }
    
    // Create and download file
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vin-check-${vin}-${timestamp}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Search history management
function saveToHistory(vin) {
    let history = JSON.parse(localStorage.getItem('vinSearchHistory') || '[]');
    if (!history.includes(vin)) {
        history.unshift(vin);
        if (history.length > 10) {
            history = history.slice(0, 10);
        }
        localStorage.setItem('vinSearchHistory', JSON.stringify(history));
        loadSearchHistory();
    }
}

function loadSearchHistory() {
    const history = JSON.parse(localStorage.getItem('vinSearchHistory') || '[]');
    if (history.length > 0) {
        searchHistory.classList.remove('hidden');
        historyList.innerHTML = '';
        history.forEach(vin => {
            const li = document.createElement('li');
            li.textContent = vin;
            li.addEventListener('click', () => {
                vinInput.value = vin;
                handleSearch(new Event('submit'));
            });
            historyList.appendChild(li);
        });
    } else {
        searchHistory.classList.add('hidden');
    }
}

function clearHistory() {
    localStorage.removeItem('vinSearchHistory');
    searchHistory.classList.add('hidden');
}

