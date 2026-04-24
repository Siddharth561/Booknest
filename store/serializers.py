from rest_framework import serializers
from .models import Category, Book, Order, OrderItem

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class BookSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'description', 'price', 'stock', 'image', 'category', 'category_name']

class OrderItemSerializer(serializers.ModelSerializer):
    book_title = serializers.ReadOnlyField(source='book.title')
    book_author = serializers.ReadOnlyField(source='book.author')
    book_image = serializers.SerializerMethodField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True) 

    class Meta:
        model = OrderItem
        fields = ['id', 'book', 'book_title', 'book_author', 'book_image', 'quantity', 'price']

    def get_book_image(self, obj):
        if obj.book.image:
            return obj.book.image.url
        return None

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    user_email = serializers.ReadOnlyField(source='user.email')
    total_price = serializers.ReadOnlyField(source='total_amount')
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'full_name', 'phone_number', 'user_email',
            'address_line_1', 'address_line_2', 'city', 'state', 'pincode',
            'total_amount', 'total_price', 'is_paid', 'created_at', 'items'
        ]
        read_only_fields = ['user', 'created_at', 'total_amount', 'total_price', 'is_paid', 'user_email']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        # User is injected in perform_create in view, but here we can get it from context or passed arguments if we override create completely.
        # However, ViewSet calls save(user=request.user). 
        # Standard way: validated_data will not have user if it's read_only.
        # We need to get user from validated_data (if passed by save()) or context.
        # The ViewSet's perform_create does: serializer.save(user=self.request.user)
        # So 'user' will be in validated_data when create() is called.
        
        order = Order.objects.create(**validated_data)
        
        total = 0
        for item_data in items_data:
            book = item_data['book']
            quantity = item_data['quantity']
            price = book.price
            OrderItem.objects.create(order=order, book=book, quantity=quantity, price=price)
            total += price * quantity
        
        order.total_amount = total
        order.save()
        return order


class userOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'created_at', 'is_paid', 'items', 'phone_number']
