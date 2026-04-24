
import os
import django
import requests
from django.core.files.base import ContentFile
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Book, Category

def populate():
    # clear existing data
    Book.objects.all().delete()
    Category.objects.all().delete()
    
    print("Existing data cleared.")

    # Categories
    fiction = Category.objects.create(name='Fiction', slug='fiction')
    tech = Category.objects.create(name='Technology', slug='technology')
    science = Category.objects.create(name='Science', slug='science')
    
    print("Categories created.")

    books_data = [
        {
            'title': 'The Great Gatsby',
            'author': 'F. Scott Fitzgerald',
            'description': 'A novel set in the Jazz Age that explores themes of wealth and love.',
            'price': 15.99,
            'category': fiction,
            'image_url': 'https://covers.openlibrary.org/b/id/12556502-L.jpg'
        },
        {
            'title': 'Python Crash Course',
            'author': 'Eric Matthes',
            'description': 'A hands-on, project-based introduction to programming.',
            'price': 29.99,
            'category': tech,
            'image_url': 'https://covers.openlibrary.org/b/id/12632386-L.jpg'
        },
        {
            'title': 'Clean Code',
            'author': 'Robert C. Martin',
            'description': 'A Handbook of Agile Software Craftsmanship.',
            'price': 35.50,
            'category': tech,
            'image_url': 'https://covers.openlibrary.org/b/id/12574921-L.jpg'
        },
        {
            'title': 'The Martian',
            'author': 'Andy Weir',
            'description': 'Six days ago, astronaut Mark Watney became one of the first people to walk on Mars.',
            'price': 12.99,
            'category': science,
            'image_url': 'https://covers.openlibrary.org/b/id/10565089-L.jpg'
        },
        {
            'title': '1984',
            'author': 'George Orwell',
            'description': 'A dystopian social science fiction novel.',
            'price': 14.99,
            'category': fiction,
            'image_url': 'https://covers.openlibrary.org/b/id/12644218-L.jpg'
        },
        {
            'title': 'A Brief History of Time',
            'author': 'Stephen Hawking',
            'description': 'A popular-science book on cosmology.',
            'price': 18.99,
            'category': science,
            'image_url': 'https://covers.openlibrary.org/b/id/10563403-L.jpg'
        }
    ]

    for book_data in books_data:
        try:
            print(f"Creating book: {book_data['title']}")
            book = Book(
                title=book_data['title'],
                author=book_data['author'],
                description=book_data['description'],
                price=book_data['price'],
                category=book_data['category'],
                stock=10
            )
            
            # Download image
            response = requests.get(book_data['image_url'])
            if response.status_code == 200:
                file_name = f"{book_data['title'].replace(' ', '_').lower()}.jpg"
                book.image.save(file_name, ContentFile(response.content), save=False)
            
            book.save()
            print(f"Saved {book.title}")
            
        except Exception as e:
            print(f"Error creating {book_data['title']}: {e}")

    print("Database successfully populated!")

if __name__ == '__main__':
    populate()
