import axios from 'axios';

const API = axios.create({
    baseURL: '/',  // Vite proxies /store/* to Django
});

// Attach JWT token to every request automatically
API.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
        config.headers.Authorization = `JWT ${token}`;
    }
    return config;
});

// Auto-refresh token on 401 (optional enhancement)
API.interceptors.response.use(
    (response) => response,
    async (error) => {
        const original = error.config;
        if (error.response?.status === 401 && !original._retry) {
            original._retry = true;
            const refresh = localStorage.getItem('refresh_token');
            if (refresh) {
                try {
                    const res = await axios.post('/store/auth/jwt/refresh/', { refresh });
                    const newAccess = res.data.access;
                    localStorage.setItem('access_token', newAccess);
                    original.headers.Authorization = `JWT ${newAccess}`;
                    return API(original);
                } catch {
                    localStorage.clear();
                    window.location.href = '/login';
                }
            }
        }
        return Promise.reject(error);
    }
);

export default API;
