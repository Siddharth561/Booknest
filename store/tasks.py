
from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import time

@shared_task
def process_order(order_data):
    # Simulate processing time (e.g., payment gateway, email sending)
    time.sleep(5)
    
    # Notify via Websockets
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'order_updates',
        {
            'type': 'order_message',
            'message': f"Order processed successfully for {order_data.get('items_count')} items! Amount: ₹{order_data.get('total')}"
        }
    )
    
    return "Order Processed"
