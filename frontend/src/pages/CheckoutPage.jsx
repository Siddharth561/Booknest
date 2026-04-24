import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import API from '../api/axios';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-toastify';
import './CheckoutPage.css';

const INITIAL = {
    full_name: '', phone_number: '', address_line_1: '',
    address_line_2: '', city: '', state: '', pincode: '',
};

export default function CheckoutPage() {
    const [form, setForm] = useState(INITIAL);
    const [cart, setCart] = useState([]);
    const [loading, setLoading] = useState(false);
    const { user } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        const stored = JSON.parse(localStorage.getItem('cart')) || [];
        setCart(stored);
        if (!stored.length) navigate('/cart');
    }, [navigate]);

    const total = cart.reduce((acc, i) => acc + i.price * i.quantity, 0);

    const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        const items = cart.map((i) => ({ book: i.id, quantity: i.quantity }));
        try {
            await API.post('/store/api/orders/', { ...form, items });
            localStorage.removeItem('cart');
            window.dispatchEvent(new Event('cart-updated'));
            toast.success('🎉 Order placed successfully!');
            navigate('/orders');
        } catch (err) {
            toast.error(err.response?.data?.error || 'Order failed. Try again.');
        } finally {
            setLoading(false);
        }
    };

    const fields = [
        { name: 'full_name', label: 'Full Name', col: 'full' },
        { name: 'phone_number', label: 'Phone Number', col: 'half' },
        { name: 'address_line_1', label: 'Address Line 1', col: 'full' },
        { name: 'address_line_2', label: 'Address Line 2 (optional)', col: 'full', required: false },
        { name: 'city', label: 'City', col: 'third' },
        { name: 'state', label: 'State', col: 'third' },
        { name: 'pincode', label: 'PIN Code', col: 'third' },
    ];

    return (
        <div className="checkout-page">
            <h2>Checkout</h2>
            <div className="checkout-layout">
                <form className="checkout-form" onSubmit={handleSubmit}>
                    <h3>Delivery Details</h3>
                    <div className="form-grid">
                        {fields.map(({ name, label, required = true }) => (
                            <div className="form-group" key={name}>
                                <label>{label}</label>
                                <input
                                    name={name}
                                    value={form[name]}
                                    onChange={handleChange}
                                    placeholder={label}
                                    required={required}
                                />
                            </div>
                        ))}
                    </div>

                    <div className="payment-section">
                        <h3>Payment Method</h3>
                        <label className="payment-option selected">
                            <input type="radio" checked readOnly /> Cash on Delivery (COD)
                        </label>
                    </div>

                    <button className="btn-primary place-order-btn" type="submit" disabled={loading}>
                        {loading ? 'Placing Order…' : `🛍 Place Order — ₹${total.toFixed(2)}`}
                    </button>
                </form>

                <div className="order-summary-panel">
                    <h3>Order Summary ({cart.length} item{cart.length !== 1 ? 's' : ''})</h3>
                    {cart.map((item) => (
                        <div key={item.id} className="summary-item">
                            <span>{item.title} × {item.quantity}</span>
                            <span>₹{(item.price * item.quantity).toFixed(2)}</span>
                        </div>
                    ))}
                    <div className="summary-divider" />
                    <div className="summary-total"><strong>Total</strong><strong>₹{total.toFixed(2)}</strong></div>
                </div>
            </div>
        </div>
    );
}
