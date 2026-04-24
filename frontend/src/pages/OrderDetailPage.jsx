import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import API from '../api/axios';
import './OrdersPages.css';

export default function OrderDetailPage() {
    const { id } = useParams();
    const [order, setOrder] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        API.get(`/store/api/my-orders/${id}/`)
            .then((r) => setOrder(r.data))
            .catch(() => setOrder(null))
            .finally(() => setLoading(false));
    }, [id]);

    if (loading) return <div className="loading-spinner">Loading order…</div>;
    if (!order) return <div className="empty-msg">Order not found. <Link to="/orders">Back to orders</Link></div>;

    return (
        <div className="orders-page">
            <Link to="/orders" className="back-link">← Back to Orders</Link>
            <div className="order-detail-card">
                <div className="order-detail-header">
                    <div>
                        <h2>Order #{order.id}</h2>
                        <p className="order-date">{new Date(order.created_at).toLocaleString()}</p>
                    </div>
                    <span className={`order-status ${order.is_paid ? 'paid' : 'pending'}`}>
                        {order.is_paid ? '✅ Paid' : '⏳ Pending'}
                    </span>
                </div>

                <div className="order-address-section">
                    <h4>Delivery To</h4>
                    <p>{order.full_name}</p>
                    <p>{order.phone_number}</p>
                    <p>{order.address_line_1}{order.address_line_2 ? `, ${order.address_line_2}` : ''}</p>
                    <p>{order.city}, {order.state} — {order.pincode}</p>
                </div>

                <div className="order-items-section">
                    <h4>Items Ordered</h4>
                    {order.items?.map((item) => (
                        <div key={item.id} className="order-detail-item">
                            {item.book_image && <img src={item.book_image} alt={item.book_title} className="order-item-img" />}
                            <div className="order-item-info">
                                <h5>{item.book_title}</h5>
                                <p>by {item.book_author}</p>
                                <p>× {item.quantity}</p>
                            </div>
                            <div className="order-item-price">₹{parseFloat(item.price * item.quantity).toFixed(2)}</div>
                        </div>
                    ))}
                </div>

                <div className="order-total-row">
                    <span>Order Total</span>
                    <strong>₹{parseFloat(order.total_amount || 0).toFixed(2)}</strong>
                </div>
            </div>
        </div>
    );
}
