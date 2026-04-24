import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from django.test import Client
from store.models import Category, Book

def verify_setup():
    print("Verifying setup...")
    client = Client()

    # 1. Test Homepage
    response = client.get('/')
    if response.status_code == 200:
        print("[PASS] Homepage loaded successfully.")
    else:
        print(f"[FAIL] Homepage returned {response.status_code}")

    # 2. Test API
    response = client.get('/api/books/')
    if response.status_code == 200:
        print("[PASS] API /api/books/ is accessible.")
    else:
        print(f"[FAIL] API returned {response.status_code}")
        print(response.content.decode('utf-8')[:200])

    # 3. Check Database
    try:
        count = Book.objects.count()
        print(f"[PASS] Database connected. Book count: {count}")
    except Exception as e:
        print(f"[FAIL] Database error: {e}")

if __name__ == '__main__':
    verify_setup()
