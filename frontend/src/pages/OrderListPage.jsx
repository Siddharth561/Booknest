import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import API from '../api/axios';
import './OrdersPages.css';

export default function OrderListPage() {
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        API.get('/store/api/my-orders/')
            .then((r) => setOrders(r.data))
            .catch(() => setOrders([]))
            .finally(() => setLoading(false));
    }, []);

    if (loading) return <div className="loading-spinner">Loading your orders…</div>;

    return (
        <div className="orders-page">
            <h2>My Orders 📦</h2>
            {orders.length === 0 ? (
                <div className="empty-orders">
                    <p>No orders yet.</p>
                    <Link to="/" className="btn-primary">Start Shopping</Link>
                </div>
            ) : (
                <div className="orders-list">
                    {orders.map((order) => (
                        <div key={order.id} className="order-card">
                            <div className="order-card-header">
                                <div>
                                    <span className="order-id">Order #{order.id}</span>
                                    <span className="order-date">{new Date(order.created_at).toLocaleDateString()}</span>
                                </div>
                                <span className={`order-status ${order.is_paid ? 'paid' : 'pending'}`}>
                                    {order.is_paid ? '✅ Paid' : '⏳ Pending'}
                                </span>
                            </div>
                            <div className="order-items-preview">
                                {order.items?.slice(0, 3).map((item) => (
                                    <span key={item.id} className="order-item-chip">{item.book_title}</span>
                                ))}
                                {order.items?.length > 3 && <span className="order-item-chip">+{order.items.length - 3} more</span>}
                            </div>
                            <div className="order-card-footer">
                                <span className="order-total">₹{parseFloat(order.total_amount || 0).toFixed(2)}</span>
                                <Link to={`/orders/${order.id}`} className="btn-outline view-btn">View Details →</Link>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
