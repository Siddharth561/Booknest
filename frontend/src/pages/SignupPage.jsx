import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import API from '../api/axios';
import './AuthPages.css';

export default function SignupPage() {
    const [form, setForm] = useState({ username: '', email: '', password: '', re_password: '' });
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        if (form.password !== form.re_password) {
            setError('Passwords do not match.');
            return;
        }
        setLoading(true);
        try {
            await API.post('/store/auth/users/', form);
            navigate('/login');
        } catch (err) {
            const data = err.response?.data;
            setError(Object.values(data || {}).flat().join(' ') || 'Registration failed.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-card">
                <div className="auth-icon">✨</div>
                <h2>Create Account</h2>
                <p className="auth-subtitle">Join the BookStore community</p>

                {error && <div className="auth-error">{error}</div>}

                <form onSubmit={handleSubmit}>
                    {[
                        { name: 'username', label: 'Username', type: 'text', placeholder: 'john_doe' },
                        { name: 'email', label: 'Email', type: 'email', placeholder: 'you@example.com' },
                        { name: 'password', label: 'Password', type: 'password', placeholder: '••••••••' },
                        { name: 're_password', label: 'Confirm Password', type: 'password', placeholder: '••••••••' },
                    ].map(({ name, label, type, placeholder }) => (
                        <div className="form-group" key={name}>
                            <label>{label}</label>
                            <input name={name} type={type} value={form[name]} onChange={handleChange} placeholder={placeholder} required />
                        </div>
                    ))}
                    <button type="submit" className="auth-btn" disabled={loading}>
                        {loading ? 'Creating account…' : 'Create Account'}
                    </button>
                </form>

                <p className="auth-footer">Already have an account? <Link to="/login">Sign in</Link></p>
            </div>
        </div>
    );
}
