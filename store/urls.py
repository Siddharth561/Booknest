from django.urls import path, include
from django.shortcuts import render
from rest_framework.routers import DefaultRouter
from . import views
from .views import BookViewSet, CategoryViewSet, OrderViewSet, index, cart, checkout

router = DefaultRouter()
router.register(r'books', BookViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'my-orders', views.OrderListView, basename='my-orders')

urlpatterns = [
    path('', index, name='index'),
    path('cart/', cart, name='cart'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', views.order_list_page, name='order_list'),
    path('orders/<int:pk>/', views.order_detail_page, name='order_detail'),
    path('api/process-order/', views.process_order_view, name='process_order'),
    path('api/login/', views.process_login_view, name='api_login'),
    path('api/books/search/', views.search_books, name='search_books'),
    path('book/<str:pk>/', views.book_detail, name='book_detail'),
    path('login/', lambda r: render(r, 'store/login.html'), name='login'),
    path('signup/', lambda r: render(r, 'store/signup.html'), name='signup'),
    path('api/', include(router.urls)),
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.jwt')),
]
