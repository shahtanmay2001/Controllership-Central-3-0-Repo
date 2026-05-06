/**
 * API Client for Controllership Central
 * Handles all API calls with authentication
 */

const API_BASE_URL = '/api/v1';

/**
 * Helper to clean params - removes undefined, null, and empty string values
 * This prevents URLSearchParams from converting undefined to the string "undefined"
 */
function cleanParams(params) {
    const cleaned = {};
    for (const [key, value] of Object.entries(params)) {
        if (value !== undefined && value !== null && value !== '') {
            cleaned[key] = value;
        }
    }
    return cleaned;
}

class APIClient {
    constructor() {
        this.accessToken = localStorage.getItem('access_token');
        this.refreshToken = localStorage.getItem('refresh_token');
    }

    /**
     * Set authentication tokens
     */
    setTokens(accessToken, refreshToken) {
        this.accessToken = accessToken;
        this.refreshToken = refreshToken;
        localStorage.setItem('access_token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
    }

    /**
     * Clear authentication tokens
     */
    clearTokens() {
        this.accessToken = null;
        this.refreshToken = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user_email');
        localStorage.removeItem('user_name');
    }

    /**
     * Get authorization headers
     */
    getAuthHeaders() {
        const headers = {
            'Content-Type': 'application/json'
        };
        if (this.accessToken) {
            headers['Authorization'] = `Bearer ${this.accessToken}`;
        }
        return headers;
    }

    /**
     * Make API request with error handling
     */
    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const config = {
            ...options,
            headers: {
                ...this.getAuthHeaders(),
                ...options.headers
            }
        };

        try {
            const response = await fetch(url, config);
            
            // Handle 401 - try to refresh token
            if (response.status === 401 && this.refreshToken) {
                const refreshed = await this.refreshAccessToken();
                if (refreshed) {
                    // Retry original request
                    config.headers['Authorization'] = `Bearer ${this.accessToken}`;
                    const retryResponse = await fetch(url, config);
                    return await this.handleResponse(retryResponse);
                } else {
                    // Refresh failed, redirect to login
                    this.clearTokens();
                    window.location.href = '/login.html';
                    throw new Error('Session expired');
                }
            }

            return await this.handleResponse(response);
        } catch (error) {
            console.error('API request error:', error);
            throw error;
        }
    }

    /**
     * Handle API response
     */
    async handleResponse(response) {
        if (!response.ok) {
            let errorData;
            try {
                errorData = await response.json();
            } catch (e) {
                throw new Error(`HTTP ${response.status}: ${response.statusText || 'Request failed'}`);
            }
            let message = errorData.detail || errorData.error || errorData.message || 'Request failed';
            // Handle object errors (e.g., FastAPI validation errors)
            if (typeof message === 'object') {
                if (Array.isArray(message)) {
                    message = message.map(m => m.msg || JSON.stringify(m)).join('; ');
                } else {
                    message = message.msg || JSON.stringify(message);
                }
            }
            throw new Error(String(message));
        }
        return await response.json();
    }

    /**
     * Refresh access token
     */
    async refreshAccessToken() {
        try {
            const response = await fetch(`${API_BASE_URL}/refresh`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    refresh_token: this.refreshToken
                })
            });

            if (response.ok) {
                const data = await response.json();
                this.setTokens(data.access_token, this.refreshToken);
                return true;
            }
            return false;
        } catch (error) {
            return false;
        }
    }

    // ========== Authentication ==========

    async login(email, password) {
        const data = await this.request('/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
        if (data.success && data.data) {
            this.setTokens(data.data.tokens.access_token, data.data.tokens.refresh_token);
            localStorage.setItem('user_email', data.data.user.employee_email);
            localStorage.setItem('user_name', data.data.user.employee_name || '');
        }
        return data;
    }

    async logout() {
        try { await this.request('/logout', { method: 'POST' }); } catch(e) {}
        this.clearTokens();
    }

    async changePassword(oldPassword, newPassword) {
        return await this.request('/change-password', {
            method: 'POST',
            body: JSON.stringify({
                old_password: oldPassword,
                new_password: newPassword
            })
        });
    }

    // ========== Activities ==========

    async getActivities(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/activities?${queryString}`);
    }

    async getActivity(id) {
        return await this.request(`/activities/${id}`);
    }

    async createActivity(data) {
        return await this.request('/activities', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async updateActivity(id, data) {
        return await this.request(`/activities/${id}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    async deleteActivity(id) {
        return await this.request(`/activities/${id}`, {
            method: 'DELETE'
        });
    }

    // ========== Work Transitions ==========

    async getWorkTransitions(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/work-transitions?${queryString}`);
    }

    async getWorkTransition(id) {
        return await this.request(`/work-transitions/${id}`);
    }

    async createWorkTransition(data) {
        return await this.request('/work-transitions', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async updateWorkTransition(id, data) {
        return await this.request(`/work-transitions/${id}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    async deleteWorkTransition(id) {
        return await this.request(`/work-transitions/${id}`, {
            method: 'DELETE'
        });
    }

    // ========== Issues ==========

    async getIssues(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/issues?${queryString}`);
    }

    async getIssue(id) {
        return await this.request(`/issues/${id}`);
    }

    async createIssue(data) {
        return await this.request('/issues', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async updateIssue(id, data) {
        return await this.request(`/issues/${id}`, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    // ========== Employees ==========

    async getEmployees(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/employees?${queryString}`);
    }

    // ========== Sites ==========

    async getSites(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/sites?${queryString}`);
    }

    // ========== Projects ==========

    async getProjects(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/admin/projects?${queryString}`);
    }

    // ========== Dashboard ==========

    async getDashboardStats() {
        return await this.request('/dashboard/stats');
    }

    // ========== Update Requests ==========

    async getUpdateRequests(category, params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/update-requests/${category}?${queryString}`);
    }

    async getUpdateRequest(category, requestId) {
        return await this.request(`/update-requests/${category}/${requestId}`);
    }

    async processUpdateRequest(category, requestId, formData) {
        // Process actions for any update request category (wt, employee, site, project, control)
        const headers = {};
        if (this.accessToken) headers['Authorization'] = `Bearer ${this.accessToken}`;
        const response = await fetch(`${API_BASE_URL}/update-requests/${category}/${requestId}/action`, {
            method: 'PUT',
            body: formData,
            headers: headers
        });
        if (!response.ok) {
            const errorData = await response.json().catch(() => null);
            throw new Error(errorData?.detail || `HTTP error ${response.status}`);
        }
        return await response.json();
    }

    // ========== Activity Issues ==========

    async reportActivityIssue(formData) {
        // Special handling for FormData (file uploads)
        const response = await fetch(`${API_BASE_URL}/activity-issues/report`, {
            method: 'POST',
            body: formData
        });
        if (!response.ok) {
            const errorData = await response.json().catch(() => null);
            throw new Error(errorData?.detail || `HTTP error ${response.status}`);
        }
        return await response.json();
    }

    async getActivityIssues(params = {}) {
        const queryString = new URLSearchParams(cleanParams(params)).toString();
        return await this.request(`/activity-issues?${queryString}`);
    }

    async getActivityIssue(requestId) {
        return await this.request(`/activity-issues/${requestId}`);
    }

    async processActivityIssue(requestId, formData) {
        const response = await fetch(`${API_BASE_URL}/activity-issues/${requestId}/action`, {
            method: 'PUT',
            body: formData
        });
        if (!response.ok) {
            const errorData = await response.json().catch(() => null);
            throw new Error(errorData?.detail || `HTTP error ${response.status}`);
        }
        return await response.json();
    }

    async getActivityIssueStats() {
        return await this.request('/activity-issues/stats/summary');
    }

    // ========== Activity Summary ==========

    async getActivitySummary() {
        return await this.request('/activities/summary/statistics');
    }

    // ========== Issue Summary ==========

    async getIssueSummary() {
        return await this.request('/issues/summary');
    }
}

// Create global API client instance
const api = new APIClient();
