import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import './CartPage.css';

export default function CartPage() {
    const [cart, setCart] = useState([]);
    const navigate = useNavigate();

    const readCart = () => {
        try { return JSON.parse(localStorage.getItem('cart')) || []; } catch { return []; }
    };

    useEffect(() => {
        setCart(readCart());
    }, []);

    const updateQty = (id, delta) => {
        const updated = cart.map((item) =>
            item.id === id ? { ...item, quantity: Math.max(1, item.quantity + delta) } : item
        );
        localStorage.setItem('cart', JSON.stringify(updated));
        setCart(updated);
        window.dispatchEvent(new Event('cart-updated'));
    };

    const remove = (id) => {
        const updated = cart.filter((item) => item.id !== id);
        localStorage.setItem('cart', JSON.stringify(updated));
        setCart(updated);
        window.dispatchEvent(new Event('cart-updated'));
    };

    const total = cart.reduce((acc, item) => acc + item.price * item.quantity, 0);

    return (
        <div className="cart-page">
            <h2>Shopping Cart 🛒</h2>
            {cart.length === 0 ? (
                <div className="empty-cart">
                    <p>Your cart is empty.</p>
                    <Link to="/" className="btn-primary">Browse Books</Link>
                </div>
            ) : (
                <div className="cart-layout">
                    <div className="cart-items">
                        {cart.map((item) => (
                            <div key={item.id} className="cart-item">
                                {item.image && (
                                    <img
                                        src={item.image.startsWith('http') ? item.image : `/media/${item.image}`}
                                        alt={item.title}
                                        className="cart-item-img"
                                    />
                                )}
                                <div className="cart-item-info">
                                    <h4>{item.title}</h4>
                                    <p>₹{parseFloat(item.price).toFixed(2)} each</p>
                                </div>
                                <div className="cart-item-qty">
                                    <button onClick={() => updateQty(item.id, -1)}>−</button>
                                    <span>{item.quantity}</span>
                                    <button onClick={() => updateQty(item.id, +1)}>+</button>
                                </div>
                                <div className="cart-item-subtotal">₹{(item.price * item.quantity).toFixed(2)}</div>
                                <button className="remove-btn" onClick={() => remove(item.id)}>✕</button>
                            </div>
                        ))}
                    </div>

                    <div className="cart-summary">
                        <h3>Order Summary</h3>
                        <div className="summary-row"><span>Subtotal</span><span>₹{total.toFixed(2)}</span></div>
                        <div className="summary-row"><span>Shipping</span><span>Free</span></div>
                        <div className="summary-total"><span>Total</span><span>₹{total.toFixed(2)}</span></div>
                        <button className="btn-primary checkout-btn" onClick={() => navigate('/checkout')}>
                            Proceed to Checkout →
                        </button>
                        <Link to="/" className="back-shopping">← Continue Shopping</Link>
                    </div>
                </div>
            )}
        </div>
    );
}
