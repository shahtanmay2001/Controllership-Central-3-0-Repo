/**
 * Utility functions for Controllership Central
 * Enterprise Design System - Bootstrap-free
 */

/**
 * Show loading spinner
 */
function showLoader() {
    if (document.getElementById('cc-loader-overlay')) return;
    const overlay = document.createElement('div');
    overlay.className = 'cc-loader-overlay';
    overlay.id = 'cc-loader-overlay';
    overlay.innerHTML = '<div class="cc-spinner"></div>';
    document.body.appendChild(overlay);
}

/**
 * Hide loading spinner
 */
function hideLoader() {
    const overlay = document.getElementById('cc-loader-overlay');
    if (overlay) overlay.remove();
}

/**
 * Show toast notification (Bootstrap-free)
 */
function showToast(message, type = 'success') {
    const iconMap = {
        success: 'fas fa-check-circle',
        error: 'fas fa-exclamation-circle',
        info: 'fas fa-info-circle',
        warning: 'fas fa-exclamation-triangle'
    };
    const icon = iconMap[type] || iconMap.info;
    
    let container = document.getElementById('cc-toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'cc-toast-container';
        container.className = 'cc-toast-container';
        document.body.appendChild(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `cc-toast ${type}`;
    toast.innerHTML = `
        <span class="cc-toast-icon"><i class="${icon}"></i></span>
        <span>${message}</span>
        <button class="cc-toast-close" onclick="this.parentElement.classList.add('removing');setTimeout(()=>this.parentElement.remove(),300)">&times;</button>
    `;
    container.appendChild(toast);
    
    // Auto-dismiss after 4s
    setTimeout(() => {
        if (toast.parentElement) {
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        }
    }, 4000);
}

/**
 * Format date
 */
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}

/**
 * Format datetime
 */
function formatDateTime(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Get status badge HTML
 */
function getStatusBadge(status) {
    if (!status) return '<span class="cc-badge cc-badge-neutral">-</span>';
    const statusMap = {
        'Pending': 'cc-badge-warning',
        'In Progress': 'cc-badge-info',
        'Completed': 'cc-badge-success',
        'Approved': 'cc-badge-success',
        'Rejected': 'cc-badge-danger',
        'Not Started': 'cc-badge-neutral',
        'Submitted': 'cc-badge-warning',
        'Go-Live Ready': 'cc-badge-success'
    };
    const className = statusMap[status] || 'cc-badge-neutral';
    return `<span class="cc-badge ${className}">${status}</span>`;
}

/**
 * Get severity badge HTML
 */
function getSeverityBadge(severity) {
    if (!severity) return '<span class="cc-badge cc-badge-neutral">-</span>';
    const colorMap = {
        'High': 'cc-badge-danger',
        'Medium': 'cc-badge-warning',
        'Low': 'cc-badge-success'
    };
    const className = colorMap[severity] || 'cc-badge-neutral';
    return `<span class="cc-badge ${className}">${severity}</span>`;
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return !!localStorage.getItem('access_token');
}

/**
 * Redirect to login if not authenticated
 * In demo mode, skip auth requirement to allow browsing without login
 */
function requireAuth() {
    // Demo mode: allow browsing without auth token
    // The backend returns a demo admin user when no token is provided
    return;
}

/**
 * Get current user info
 */
function getCurrentUser() {
    return {
        email: localStorage.getItem('user_email'),
        name: localStorage.getItem('user_name')
    };
}

/**
 * Initialize user info in header and sidebar
 */
function initUserInfo() {
    const user = getCurrentUser();
    
    // Header user info
    const userNameEl = document.getElementById('user-name');
    const userEmailEl = document.getElementById('user-email');
    const userAvatarEl = document.getElementById('user-avatar');
    
    if (userNameEl) userNameEl.textContent = user.name || user.email;
    if (userEmailEl) userEmailEl.textContent = user.email;
    if (userAvatarEl) {
        userAvatarEl.textContent = (user.name || user.email).charAt(0).toUpperCase();
    }
    
    // Sidebar user info
    const sidebarNameEl = document.getElementById('sidebar-name');
    const sidebarEmailEl = document.getElementById('sidebar-email');
    const sidebarAvatarEl = document.getElementById('sidebar-avatar');
    
    if (sidebarNameEl) sidebarNameEl.textContent = user.name || user.email;
    if (sidebarEmailEl) sidebarEmailEl.textContent = user.email;
    if (sidebarAvatarEl) {
        sidebarAvatarEl.textContent = (user.name || user.email).charAt(0).toUpperCase();
    }
}

/**
 * Handle logout
 */
async function handleLogout() {
    try {
        showLoader();
        await api.logout();
        window.location.href = '/login.html';
    } catch (error) {
        console.error('Logout error:', error);
        api.clearTokens();
        window.location.href = '/login.html';
    } finally {
        hideLoader();
    }
}

/**
 * Initialize common DataTable config
 */
function getDataTableConfig(options = {}) {
    return {
        processing: true,
        serverSide: false,
        pageLength: 50,
        lengthMenu: [[10, 25, 50, 100, -1], [10, 25, 50, 100, "All"]],
        responsive: true,
        order: [[0, 'desc']],
        language: {
            search: "_INPUT_",
            searchPlaceholder: "Search records...",
            lengthMenu: "Show _MENU_ entries",
            info: "Showing _START_ to _END_ of _TOTAL_ entries",
            infoEmpty: "No entries found",
            infoFiltered: "(filtered from _MAX_ total entries)",
            emptyTable: "No data available",
            loadingRecords: "Loading...",
            processing: "Processing..."
        },
        dom: "<'row'<'col-sm-12 col-md-6'l><'col-sm-12 col-md-6'f>>" +
             "<'row'<'col-sm-12'tr>>" +
             "<'row'<'col-sm-12 col-md-5'i><'col-sm-12 col-md-7'p>>",
        ...options
    };
}

/**
 * Export table to Excel (current visible page only - legacy)
 */
function exportToExcel(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const workbook = XLSX.utils.table_to_book(table, { sheet: "Sheet1" });
    XLSX.writeFile(workbook, `${filename}_${new Date().toISOString().split('T')[0]}.xlsx`);
}

/**
 * Export raw JSON data array to Excel cleanly (no HTML tags, no pagination limits)
 */
function exportDataToExcel(data, columns, filename) {
    if (!data || data.length === 0) {
        showToast('No data to export', 'warning');
        return;
    }
    const headers = columns.map(c => c.label);
    const rows = data.map(item =>
        columns.map(c => {
            const val = c.key.split('.').reduce((obj, k) => obj?.[k], item);
            if (val === null || val === undefined) return '';
            if (c.formatter) return c.formatter(val, item);
            return val;
        })
    );
    const ws = XLSX.utils.aoa_to_sheet([headers, ...rows]);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Data');
    XLSX.writeFile(wb, `${filename}_${new Date().toISOString().split('T')[0]}.xlsx`);
}

/**
 * Export ALL data from a server-side DataTables endpoint (respects current filters)
 * Fetches up to 99,999 records regardless of current page size.
 */
async function exportFromDTEndpoint(apiUrl, authHeaders, filterParams, columns, filename) {
    try {
        showLoader();
        const qs = new URLSearchParams({ draw: 1, start: 0, length: 99999 });
        Object.entries(filterParams).forEach(([k, v]) => {
            if (v !== '' && v !== null && v !== undefined) qs.set(k, v);
        });
        const resp = await fetch(`${apiUrl}?${qs}`, { headers: authHeaders });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const json = await resp.json();
        const data = json.data || [];
        exportDataToExcel(data, columns, filename);
        if (data.length) showToast(`Exported ${data.length} records`, 'success');
    } catch (e) {
        showToast('Export failed: ' + e.message, 'error');
    } finally {
        hideLoader();
    }
}

/**
 * Debounce function
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Truncate text
 */
function truncateText(text, maxLength = 50) {
    if (!text) return '-';
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

/**
 * Set active menu item (new sidebar structure)
 */
function setActiveMenuItem() {
    const currentPage = window.location.pathname.split('/').pop() || 'dashboard.html';
    document.querySelectorAll('.cc-sidebar-nav a').forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === currentPage) {
            link.classList.add('active');
        }
    });
}

/**
 * Initialize common page elements
 */
function initPage() {
    requireAuth();
    initUserInfo();
    setActiveMenuItem();
    
    // Setup logout button
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    if (!window.location.pathname.includes('login.html')) {
        initPage();
    }
});
