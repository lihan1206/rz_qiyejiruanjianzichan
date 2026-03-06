import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE,
    timeout: 10000,
});

api.interceptors.request.use((config) => {
    if (typeof window !== 'undefined') {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
    }
    return config;
});

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401 && typeof window !== 'undefined') {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

export default api;

// Auth
export const authAPI = {
    login: (username: string, password: string) =>
        api.post('/api/auth/login', { username, password }),
    getMe: () => api.get('/api/auth/me'),
    getDashboardStats: () => api.get('/api/auth/dashboard-stats'),
};

// Software
export const softwareAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/software', { params }),
    getById: (id: number) => api.get(`/api/software/${id}`),
    getStats: () => api.get('/api/software/stats'),
    create: (data: any) => api.post('/api/software', data),
    update: (id: number, data: any) => api.put(`/api/software/${id}`, data),
    delete: (id: number) => api.delete(`/api/software/${id}`),
    importCsv: (file: File) => {
        const fd = new FormData(); fd.append('file', file);
        return api.post('/api/software/import/csv', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
    },
};

// Licenses
export const licenseAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/licenses', { params }),
    getById: (id: number) => api.get(`/api/licenses/${id}`),
    getStats: () => api.get('/api/licenses/stats'),
    getExpiring: (days?: number) => api.get('/api/licenses/expiring', { params: { days } }),
    create: (data: any) => api.post('/api/licenses', data),
    update: (id: number, data: any) => api.put(`/api/licenses/${id}`, data),
    delete: (id: number) => api.delete(`/api/licenses/${id}`),
};

// Compliance
export const complianceAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/compliance', { params }),
    getStats: () => api.get('/api/compliance/stats'),
    scan: () => api.post('/api/compliance/scan'),
    resolve: (id: number) => api.put(`/api/compliance/${id}/resolve`),
};

// Users
export const userAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/users', { params }),
    getById: (id: number) => api.get(`/api/users/${id}`),
    create: (data: any) => api.post('/api/users', data),
    update: (id: number, data: any) => api.put(`/api/users/${id}`, data),
    delete: (id: number) => api.delete(`/api/users/${id}`),
};

// Devices
export const deviceAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/devices', { params }),
    getById: (id: number) => api.get(`/api/devices/${id}`),
    getStats: () => api.get('/api/devices/stats'),
    create: (data: any) => api.post('/api/devices', data),
    update: (id: number, data: any) => api.put(`/api/devices/${id}`, data),
    delete: (id: number) => api.delete(`/api/devices/${id}`),
};

// Contracts
export const contractAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/contracts', { params }),
    getById: (id: number) => api.get(`/api/contracts/${id}`),
    getStats: () => api.get('/api/contracts/stats'),
    create: (data: any) => api.post('/api/contracts', data),
    update: (id: number, data: any) => api.put(`/api/contracts/${id}`, data),
    delete: (id: number) => api.delete(`/api/contracts/${id}`),
};

// Audits
export const auditAPI = {
    getList: (params?: Record<string, any>) => api.get('/api/audits', { params }),
    getReport: () => api.get('/api/audits/report'),
};

// Alerts
export const alertAPI = {
    getRules: () => api.get('/api/alerts/rules'),
    createRule: (data: any) => api.post('/api/alerts/rules', data),
    updateRule: (id: number, data: any) => api.put(`/api/alerts/rules/${id}`, data),
    deleteRule: (id: number) => api.delete(`/api/alerts/rules/${id}`),
    getNotifications: (params?: Record<string, any>) => api.get('/api/notifications', { params }),
    createNotification: (data: any) => api.post('/api/notifications', data),
    markRead: (id: number) => api.put(`/api/notifications/${id}/read`),
    markAllRead: () => api.put('/api/notifications/mark-all-read'),
    getUnreadCount: () => api.get('/api/notifications/unread-count'),
};
