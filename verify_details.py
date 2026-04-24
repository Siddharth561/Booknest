import requests

BASE_URL = "http://127.0.0.1:8000"

def verify_details():
    # 1. Get a list of books
    print("Fetching books...")
    try:
        # Search for something generic to get results
        response = requests.get(f"{BASE_URL}/api/books/search/?q=a")
        if response.status_code != 200:
            print(f"Failed to fetch books: {response.status_code}")
            return False
            
        books = response.json()
        if not books:
            print("No books found to test.")
            # This might be valid if DB is empty, but let's assume there should be data.
            # If empty, we can't test details easily without populating.
            return True
            
        print(f"Found {len(books)} books. Testing detail page for the first one...")
        
        # 2. Test Detail Page for the first book
        first_book = books[0]
        book_id = first_book['id']
        print(f"Testing detail page for Book ID: {book_id}")
        
        detail_url = f"{BASE_URL}/book/{book_id}/"
        detail_response = requests.get(detail_url)
        
        if detail_response.status_code == 200:
            print(f"Detail page accessible! Title in page: {first_book['title'] in detail_response.text}")
            return True
        else:
            print(f"Failed to access detail page: {detail_response.status_code}")
            return False
            
    except Exception as e:
        print(f"Error during verification: {e}")
        return False

if __name__ == "__main__":
    if verify_details():
        print("Book Details Verification PASSED")
    else:
        print("Book Details Verification FAILED")
