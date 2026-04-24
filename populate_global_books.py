
import os
import django
import requests
import random
from django.core.files.base import ContentFile
from django.utils.text import slugify

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Book, Category

def populate_global_books():
    print("Starting Global & Educational Book Population...")

    # 1. Define Categories Structure
    class_categories = [f"Class {i}" for i in range(1, 13)]
    board_categories = ["CBSE Board", "ICSE Board", "State Board", "Maharashtra State Board"]
    global_categories = ["International Bestsellers", "World Classics", "Global History", "Science & Nature"]

    all_categories = class_categories + board_categories + global_categories

    # 2. Iterate and Populate
    for cat_name in all_categories:
        print(f"\nProcessing Category: {cat_name}...")
        
        # Create or Get Category
        slug = slugify(cat_name)
        category, created = Category.objects.get_or_create(slug=slug, defaults={'name': cat_name})
        if created:
            print(f"  Created new category: {cat_name}")
        
        # Define Search Query for Google Books
        # We try to make the search query specific to get relevant results
        search_query = ""
        if "Class" in cat_name:
            search_query = f"textbook+subject:{cat_name}+cbse+ncert" 
        elif "Board" in cat_name:
            search_query = f"textbook+board:{cat_name}"
        else:
            search_query = f"subject:{cat_name}"

        # Fetch from Google Books API
        api_url = f"https://www.googleapis.com/books/v1/volumes?q={search_query}&maxResults=10&langRestrict=en&orderBy=relevance"
        
        try:
            response = requests.get(api_url)
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                count = 0
                for item in items:
                    if count >= 6: break # Limit books per category
                    
                    info = item.get('volumeInfo', {})
                    title = info.get('title')
                    
                    # Basic Validation
                    if not title: continue
                    
                    # Avoid Duplicates within this category run (though Title check is global usually)
                    # We check if this specific book title already exists to avoid exact dupes
                    if Book.objects.filter(title__iexact=title).exists():
                        print(f"  Skipping duplicate: {title}")
                        continue

                    # Data Extraction
                    authors = ", ".join(info.get('authors', ['Unknown']))
                    description = info.get('description', 'No description available for this book.')
                    
                    # Image Handling
                    image_links = info.get('imageLinks', {})
                    image_url = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                    if image_url:
                        image_url = image_url.replace('&zoom=1', '&zoom=0').replace('http://', 'https://')
                    
                    # Price Simulation (Educational books often cheaper, International more expensive)
                    if "Class" in cat_name or "Board" in cat_name:
                         price = round(random.uniform(150.00, 650.00), 2)
                    else:
                         price = round(random.uniform(499.00, 1999.00), 2)

                    # Create Book Object
                    book = Book(
                        category=category,
                        title=title,
                        author=authors,
                        description=description,
                        price=price,
                        stock=random.randint(10, 100)
                    )

                    # Save Image if available
                    if image_url:
                        try:
                            img_resp = requests.get(image_url, timeout=5)
                            if img_resp.status_code == 200:
                                file_name = f"{slugify(title)[:50]}.jpg"
                                book.image.save(file_name, ContentFile(img_resp.content), save=False)
                        except Exception as e:
                            print(f"  Failed to download image for {title}: {e}")

                    book.save()
                    count += 1
                    print(f"  + Added: {title}")
            else:
                print(f"  Failed to fetch from Google API: {response.status_code}")
                
        except Exception as e:
            print(f"  Error processing category {cat_name}: {e}")

    print("\nGlobal & Educational Book Population Complete!")

if __name__ == '__main__':
    populate_global_books()
