// Visiki - Main JavaScript

// API client helper
class VisikiAPI {
    constructor(baseURL = '/api/v1') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('visiki_token');
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const response = await fetch(url, {
            ...options,
            headers
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.message || 'API request failed');
        }

        return response.json();
    }

    // Auth methods
    async register(email, username, password, language_preference = 'en') {
        return this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ email, username, password, language_preference })
        });
    }

    async login(email, password) {
        const data = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        if (data.access_token) {
            this.token = data.access_token;
            localStorage.setItem('visiki_token', data.access_token);
        }

        return data;
    }

    async logout() {
        await this.request('/auth/logout', { method: 'POST' });
        this.token = null;
        localStorage.removeItem('visiki_token');
    }

    // Simulation methods
    async listSimulations(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/simulations/list?${query}`);
    }

    async computeSimulation(slug, params, language = 'en') {
        return this.request(`/simulations/${slug}/compute`, {
            method: 'POST',
            body: JSON.stringify({ params, language })
        });
    }

    async getFrames(slug, jobId) {
        return this.request(`/simulations/${slug}/frames/${jobId}`);
    }

    // Content methods
    async searchContent(query, language = 'en') {
        return this.request(`/content/search?q=${encodeURIComponent(query)}&lang=${language}`);
    }

    // Community methods
    async submitContribution(data) {
        return this.request('/community/contributions', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async voteContribution(contributionId, voteType) {
        return this.request(`/community/contributions/${contributionId}/vote`, {
            method: 'POST',
            body: JSON.stringify({ vote_type: voteType })
        });
    }
}

// Global API instance
window.visikiAPI = new VisikiAPI();

// Utility functions
window.visikiUtils = {
    // Format numbers
    formatNumber(num, decimals = 2) {
        return num.toFixed(decimals);
    },

    // Format time
    formatTime(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    },

    // Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Show notification
    showNotification(message, type = 'info') {
        // Simple notification (can be enhanced with a library)
        console.log(`[${type.toUpperCase()}] ${message}`);
        // TODO: Implement proper notification UI
    }
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('Visiki initialized');
});
