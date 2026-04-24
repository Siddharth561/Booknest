import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import API from '../api/axios';
import './BookDetail.css';

export default function BookDetailPage() {
    const { id } = useParams();
    const [book, setBook] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchBook = async () => {
            setLoading(true);
            try {
                // Could be local (numeric) or Google Books (gb_xxx)
                const res = await API.get(`/store/api/books/${id}/`);
                setBook(res.data);
            } catch {
                setBook(null);
            } finally {
                setLoading(false);
            }
        };
        fetchBook();
    }, [id]);

    const addToCart = () => {
        const cart = JSON.parse(localStorage.getItem('cart')) || [];
        const existing = cart.find((i) => String(i.id) === String(book.id));
        if (existing) existing.quantity += 1;
        else cart.push({ id: book.id, title: book.title, price: parseFloat(book.price), image: book.image, quantity: 1 });
        localStorage.setItem('cart', JSON.stringify(cart));
        window.dispatchEvent(new Event('cart-updated'));
        alert('Added to cart!');
    };

    if (loading) return <div className="loading-spinner">Loading…</div>;
    if (!book) return <div className="empty-msg">Book not found. <Link to="/">Go back</Link></div>;

    const imgSrc = book.image
        ? (book.image.startsWith('http') ? book.image : `/media/${book.image}`)
        : null;

    return (
        <div className="book-detail-page">
            <Link to="/" className="back-link">← Back to Books</Link>
            <div className="book-detail-content">
                <div className="book-detail-image">
                    {imgSrc
                        ? <img src={imgSrc} alt={book.title} />
                        : <div className="placeholder-img">📚</div>
                    }
                </div>
                <div className="book-detail-info">
                    <div className="book-detail-category">{book.category_name}</div>
                    <h1>{book.title}</h1>
                    <p className="book-detail-author">by {book.author}</p>
                    <div className="stars-row">★★★★☆ <span>(4.0)</span></div>
                    <p className="book-detail-desc">{book.description || 'No description available.'}</p>
                    <div className="book-detail-footer">
                        <span className="book-detail-price">₹{parseFloat(book.price).toFixed(2)}</span>
                        {book.stock !== undefined && (
                            <span className="stock-pill">{book.stock > 0 ? `${book.stock} in stock` : 'Out of stock'}</span>
                        )}
                    </div>
                    <div className="detail-actions">
                        <button className="btn-primary" onClick={addToCart} disabled={book.stock === 0}>
                            🛒 Add to Cart
                        </button>
                        <Link to="/cart" className="btn-outline">View Cart</Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
