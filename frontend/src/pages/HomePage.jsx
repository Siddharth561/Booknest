import { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import API from '../api/axios';
import './HomePage.css';

const CATEGORY_ICONS = ['🚀', '🧠', '🌿', '💻', '🎓', '👶', '📖', '🌍', '🎭', '🔬'];

export default function HomePage({ searchQuery }) {
    const [books, setBooks] = useState([]);
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeFilter, setActiveFilter] = useState('all');
    const [sectionTitle, setSectionTitle] = useState('Trending Books 🔥');

    const loadBooks = useCallback(async (url) => {
        setLoading(true);
        try {
            const res = await API.get(url);
            setBooks(res.data);
        } catch {
            setBooks([]);
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        API.get('/store/api/categories/').then((r) => setCategories(r.data)).catch(() => { });
        loadBooks('/store/api/books/');
    }, [loadBooks]);

    useEffect(() => {
        if (searchQuery) {
            setSectionTitle('Search Results 🔍');
            loadBooks(`/store/api/books/search/?q=${encodeURIComponent(searchQuery)}`);
        }
    }, [searchQuery, loadBooks]);

    const handleFilter = (type) => {
        setActiveFilter(type);
        if (type === 'all') {
            setSectionTitle('Trending Books 🔥');
            loadBooks('/store/api/books/');
        } else if (type === 'bestseller') {
            setSectionTitle('Best Sellers 🏆');
            loadBooks('/store/api/books/search/?q=best+seller');
        } else if (type === 'new') {
            setSectionTitle('New Arrivals 🆕');
            loadBooks('/store/api/books/search/?q=new');
        }
    };

    const handleCategory = (name) => {
        setSectionTitle(`${name} Books`);
        loadBooks(`/store/api/books/search/?category=${encodeURIComponent(name)}`);
        document.getElementById('book-section')?.scrollIntoView({ behavior: 'smooth' });
    };

    const addToCart = (book) => {
        const cart = JSON.parse(localStorage.getItem('cart')) || [];
        const existing = cart.find((i) => i.id === book.id);
        if (existing) existing.quantity += 1;
        else cart.push({ id: book.id, title: book.title, price: parseFloat(book.price), image: book.image, quantity: 1 });
        localStorage.setItem('cart', JSON.stringify(cart));
        window.dispatchEvent(new Event('cart-updated'));
    };

    return (
        <div className="home">
            {/* Hero */}
            <div className="hero">
                <div className="hero-text">
                    <span className="hero-badge">#1 Online Bookstore</span>
                    <h1>Find Your Next<br /><span className="gradient-text">Favorite Book 📚</span></h1>
                    <p>Explore our curated collection of bestsellers, classics, and new releases.</p>
                    <div className="hero-btns">
                        <button onClick={() => document.getElementById('book-section')?.scrollIntoView({ behavior: 'smooth' })} className="btn-primary">Browse Books</button>
                        <button onClick={() => handleFilter('new')} className="btn-outline">New Arrivals</button>
                    </div>
                </div>
                <div className="hero-image">
                    <img src="https://images.unsplash.com/photo-1544947950-fa07a98d237f?auto=format&fit=crop&q=80&w=800" alt="Books" className="hero-img-main" />
                    <img src="https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&q=80&w=800" alt="Books" className="hero-img-secondary" />
                </div>
            </div>

            {/* Categories */}
            <div className="section">
                <div className="section-header">
                    <h2>Explore Categories</h2>
                    <button className="link-btn" onClick={() => handleFilter('all')}>View All →</button>
                </div>
                <div className="categories-scroll">
                    {categories.map((cat, i) => (
                        <div key={cat.id} className="category-card" onClick={() => handleCategory(cat.name)}>
                            <span className="cat-icon">{CATEGORY_ICONS[i % CATEGORY_ICONS.length]}</span>
                            <span className="cat-name">{cat.name}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* Books */}
            <div id="book-section" className="section">
                <div className="section-header">
                    <h2>{sectionTitle}</h2>
                    <div className="filter-btns">
                        {['all', 'bestseller', 'new'].map((f) => (
                            <button key={f} className={`filter-btn ${activeFilter === f ? 'active' : ''}`} onClick={() => handleFilter(f)}>
                                {f === 'all' ? 'All' : f === 'bestseller' ? 'Best Sellers' : 'New'}
                            </button>
                        ))}
                    </div>
                </div>

                {loading ? (
                    <div className="spinner-container"><div className="spinner" /></div>
                ) : books.length === 0 ? (
                    <p className="empty-msg">No books found.</p>
                ) : (
                    <div className="books-grid">
                        {books.map((book) => (
                            <div key={book.id} className="book-card">
                                <Link to={`/book/${book.id}`}>
                                    {book.image ? (
                                        <img src={book.image.startsWith('http') ? book.image : `/media/${book.image}`} alt={book.title} className="book-img" />
                                    ) : (
                                        <div className="book-img-placeholder">📚</div>
                                    )}
                                </Link>
                                <div className="book-info">
                                    <div className="stars">★★★★☆ <span>(4.0)</span></div>
                                    <Link to={`/book/${book.id}`}><h4>{book.title}</h4></Link>
                                    <p className="author">{book.author}</p>
                                    <div className="book-footer">
                                        <span className="price">₹{parseFloat(book.price).toFixed(2)}</span>
                                        <button className="add-cart-btn" onClick={() => addToCart(book)}>🛒</button>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
