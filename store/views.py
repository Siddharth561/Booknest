from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from rest_framework import viewsets
from .models import Book, Category, Order
from .serializers import BookSerializer, CategorySerializer, OrderSerializer

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from .tasks import process_order
import requests

@api_view(['POST'])
@permission_classes([AllowAny])
def process_order_view(request):
    process_order.delay(request.data)
    return Response({"status": "Processing Payment", "task_id": "simulated"})

@api_view(['POST'])
@permission_classes([AllowAny])
def process_login_view(request):
    from django.contrib.auth import authenticate, login
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return Response({"status": "Login Successful", "user": user.username})
    else:
        return Response({"status": "Invalid Credentials"}, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def search_books(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')

    if not query and not category_filter:
        return Response([])

    # 1. Search Local Database
    local_books = Book.objects.all()
    if query:
        local_books = local_books.filter(
            Q(title__icontains=query) | Q(author__icontains=query)
        )
    if category_filter:
        local_books = local_books.filter(category__name__icontains=category_filter)
        
    serializer = BookSerializer(local_books, many=True)
    results = serializer.data

    # 2. Search Google Books API (Global Search)
    # Construct query: if user typed "Harry" and selected "Fiction", q="Harry+subject:Fiction"
    api_query = query
    api_query = query
    if category_filter:
        # For educational categories (e.g., "Class 10", "MBBS"), strictly searching subject often fails.
        # So we include the category name in the search query directly.
        if api_query:
            api_query += f" {category_filter}"
        else:
            api_query = f"{category_filter}"
            
        # Optional: Add subject if it's a standard genre, but for broad query enhancement, just appending helps.
        # Google Books 'subject:' works best for 'Fiction', 'History', etc. Not 'Class 10'.
            
    google_books_url = f"https://www.googleapis.com/books/v1/volumes?q={api_query}&maxResults=10"
    try:
        response = requests.get(google_books_url)
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            for item in items:
                info = item.get('volumeInfo', {})
                # Normalize Google Book data to match our schema
                image_links = info.get('imageLinks', {})
                image = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                if image:
                    image = image.replace('&zoom=1', '&zoom=0').replace('http://', 'https://')
                
                # Check if we already have this book locally (by title) to avoid duplicates
                if not any(b['title'] == info.get('title') for b in results):
                    results.append({
                        'id': f"gb_{item['id']}", # Custom ID for external books
                        'title': info.get('title'),
                        'author': ", ".join(info.get('authors', ['Unknown'])),
                        'description': info.get('description', 'No description available.')[:200] + '...',
                        'price': '19.99', # Default price for external books
                        'image': image,
                        'category_name': category_filter if category_filter else 'Global Search',
                        'is_external': True
                    })
    except Exception as e:
        print(f"Error fetching from Google Books: {e}")

    return Response(results)

def index(request):
    return render(request, 'store/index.html')

def cart(request):
    return render(request, 'store/cart.html')


@login_required(login_url='login')
def checkout(request):
    return render(request, 'store/checkout.html')

def book_detail(request, pk):
    if pk.startswith('gb_'):
        # Google Books ID
        google_id = pk[3:]
        url = f"https://www.googleapis.com/books/v1/volumes/{google_id}"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                info = data.get('volumeInfo', {})
                
                # Image handling
                image_links = info.get('imageLinks', {})
                image = image_links.get('thumbnail') or image_links.get('smallThumbnail') or image_links.get('large')
                if image:
                    image = image.replace('&zoom=1', '&zoom=0').replace('http://', 'https://')
                
                # Price handling
                sale_info = data.get('saleInfo', {})
                price = '19.99' # Default
                if 'listPrice' in sale_info:
                    price = sale_info['listPrice'].get('amount', '19.99')
                
                book = {
                    'id': pk,
                    'title': info.get('title'),
                    'author': ", ".join(info.get('authors', ['Unknown'])),
                    'description': info.get('description', 'No description available.'),
                    'price': price,
                    'image': image,
                    'is_external': True,
                    'category_name': 'Global Search'
                }
                return render(request, 'store/book_detail.html', {'book': book})
        except Exception as e:
            print(f"Error fetching Google Book details: {e}")
            pass

    # Local DB lookup - Verify it's a number to avoid ValueError on non-numeric PKs
    if not pk.isdigit():
         # If not a Google Book ID and not a number, it's invalid for our local numeric IDs
        from django.http import Http404
        raise Http404("Book not found")

    book = get_object_or_404(Book, pk=pk)
    return render(request, 'store/book_detail.html', {'book': book})

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    # Optimization: Select related category to reduce DB queries (Scalability)
    queryset = Book.objects.select_related('category').all()
    serializer_class = BookSerializer

class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    
    def create(self, request, *args, **kwargs):
        # Make data mutable to modify book IDs
        data = request.data
        if hasattr(data, 'copy'):
             data = data.copy()
             
        items = data.get('items', [])
        
        modified = False
        for item in items:
            book_id = str(item.get('book'))
            if book_id.startswith('gb_'):
                modified = True
                google_id = book_id[3:]
                
                # Fetch details from Google Books
                url = f"https://www.googleapis.com/books/v1/volumes/{google_id}"
                try:
                    res = requests.get(url, timeout=5)
                    if res.status_code == 200:
                        book_data = res.json().get('volumeInfo', {})
                        title = book_data.get('title', 'Unknown Title')
                        authors = ", ".join(book_data.get('authors', ['Unknown']))
                        desc = book_data.get('description', '')
                        
                        # Price
                        sale_info = res.json().get('saleInfo', {})
                        price = 19.99
                        if 'listPrice' in sale_info:
                             price = sale_info['listPrice'].get('amount', 19.99)
                        
                        # Image
                        image_links = book_data.get('imageLinks', {})
                        image_url = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                        
                        # Check existence first to distinguish
                        book_obj = Book.objects.filter(title__iexact=title).first()
                        
                        if not book_obj:
                            # Default Category
                            category, _ = Category.objects.get_or_create(name='Global Search', defaults={'slug': 'global-search'})
                            
                            book_obj = Book(
                                title=title,
                                author=authors,
                                description=desc,
                                price=price,
                                category=category,
                                stock=100
                            )
                            
                            # Try to download image
                            if image_url:
                                try:
                                    img_resp = requests.get(image_url, timeout=5)
                                    if img_resp.status_code == 200:
                                        from django.core.files.base import ContentFile
                                        file_name = f"{google_id}.jpg"
                                        book_obj.image.save(file_name, ContentFile(img_resp.content), save=False)
                                except Exception as img_err:
                                    print(f"Image download failed: {img_err}")
                            
                            book_obj.save()
                        
                        # Update item to use new local ID
                        item['book'] = book_obj.id
                    else:
                        print(f"Google Books API failed with status {res.status_code}")

                except Exception as e:
                    print(f"Failed to create local book: {e}")
                    # If we fail to get the book, we cannot proceed with this item
                    return Response(
                        {"error": f"Failed to retrieve details for external book ID {google_id}. Please try again later."},
                        status=400
                    )
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=201, headers=headers)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class OrderListView(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items__book').order_by('-created_at')

def order_list_page(request):
    if not request.user.is_authenticated:
        from django.shortcuts import redirect
        return redirect('login')
    return render(request, 'store/order_list.html')

@login_required(login_url='login')
def order_detail_page(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order})






