
import os
import django
import requests
import random

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Book, Category

CATEGORIES = [
    'Adventure', 'Classics', 'Crime', 'Fairy tales', 'Fantasy', 
    'Historical fiction', 'Horror', 'Humour', 'Literary fiction', 'Mystery', 
    'Poetry', 'Plays', 'Romance', 'Science fiction', 'Short stories', 
    'Thrillers', 'War', 'Women’s fiction', 'Young adult', 
    'Autobiography', 'Biography', 'Essays', 'Non-fiction', 'Self-help'
]

from django.utils.text import slugify

def populate():
    print("Starting database population...")
    
    for cat_name in CATEGORIES:
        # Create Category
        slug = slugify(cat_name)
        category, created = Category.objects.get_or_create(slug=slug, defaults={'name': cat_name})
        if created:
            print(f"Created category: {cat_name}")
        else:
            # Update name if needed or just get the object
            category = Category.objects.get(slug=slug)
        
        # Fetch from Google Books
        print(f"Fetching books for {cat_name}...")
        url = f"https://www.googleapis.com/books/v1/volumes?q=subject:{cat_name}&maxResults=6&langRestrict=en"
        
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                for item in items:
                    info = item.get('volumeInfo', {})
                    title = info.get('title')
                    
                    # Avoid duplicates
                    if Book.objects.filter(title=title).exists():
                        continue
                        
                    authors = ", ".join(info.get('authors', ['Unknown']))
                    description = info.get('description', 'No description available.')
                    
                    image_links = info.get('imageLinks', {})
                    image = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                    
                    if image:
                        # Higher quality image URL hack
                        image = image.replace('&zoom=1', '&zoom=0').replace('http://', 'https://')
                    
                    price = round(random.uniform(299.00, 999.00), 2)
                    
                    Book.objects.create(
                        category=category,
                        title=title,
                        author=authors,
                        description=description,
                        price=price,
                        image=image
                    )
                    print(f"  - Added: {title}")
                    
        except Exception as e:
            print(f"Error fetching {cat_name}: {e}")

    print("Database population complete!")

if __name__ == '__main__':
    populate()
