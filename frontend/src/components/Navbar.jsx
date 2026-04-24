import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useState } from 'react';
import './Navbar.css';

export default function Navbar({ onSearch }) {
    const { user, logout } = useAuth();
    const navigate = useNavigate();
    const [query, setQuery] = useState('');

    const cartCount = () => {
        try {
            const cart = JSON.parse(localStorage.getItem('cart')) || [];
            return cart.reduce((acc, item) => acc + item.quantity, 0);
        } catch {
            return 0;
        }
    };

    const handleSearch = (e) => {
        e.preventDefault();
        if (query.trim()) onSearch?.(query.trim());
    };

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <Link to="/">📚 BookStore</Link>
            </div>

            <form className="navbar-search" onSubmit={handleSearch}>
                <input
                    type="text"
                    placeholder="Search books, authors..."
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                />
                <button type="submit">🔍</button>
            </form>

            <div className="navbar-actions">
                <Link to="/cart" className="cart-btn">
                    🛒 <span className="cart-badge">{cartCount()}</span>
                </Link>

                {user ? (
                    <>
                        <Link to="/orders" className="nav-link">My Orders</Link>
                        <span className="nav-user">Hi, {user.username || user.email}</span>
                        <button className="btn-logout" onClick={handleLogout}>Logout</button>
                    </>
                ) : (
                    <>
                        <Link to="/login" className="btn-login">Login</Link>
                        <Link to="/signup" className="btn-signup">Sign Up</Link>
                    </>
                )}
            </div>
        </nav>
    );
}
