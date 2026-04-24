import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Category

categories_to_add = ['Exams', 'Tech']

for cat_name in categories_to_add:
    category, created = Category.objects.get_or_create(name=cat_name, defaults={'slug': cat_name.lower()})
    if created:
        print(f"Created category: {cat_name}")
    else:
        print(f"Category already exists: {cat_name}")

print("Current Categories:")
for cat in Category.objects.all():
    print(f"- {cat.name}")
