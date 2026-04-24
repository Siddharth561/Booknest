
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Book, Category

print(f"Categories: {Category.objects.count()}")
print(f"Books: {Book.objects.count()}")
