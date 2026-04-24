import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from store.models import Category

education_categories = [
    # Kindergarten & School
    "Kindergarten", "Class 1", "Class 2", "Class 3", "Class 4", "Class 5",
    "Class 6", "Class 7", "Class 8", "Class 9", "Class 10",
    "Class 11 Science", "Class 11 Commerce", "Class 11 Arts",
    "Class 12 Science", "Class 12 Commerce", "Class 12 Arts",
    
    # Engineering Degrees
    "B.Tech Computer Science", "B.Tech Mechanical", "B.Tech Electrical", "B.Tech Civil",
    "M.Tech", "BCA", "MCA", "Diploma Engineering",
    
    # Medical & Pharmacy
    "MBBS", "BDS", "B.Pharma", "Nursing", "BHMS", "BAMS",
    
    # Commerce & Management
    "B.Com", "M.Com", "BBA", "MBA", "CA Foundation", "CA Intermediate", "CA Final", "CS", "CMA",
    
    # Arts & Law
    "BA History", "BA Political Science", "BA English", "MA", "LLB", "LLM", "CLAT",
    
    # Competitive Exams
    "JEE Main", "JEE Advanced", "NEET", "UPSC", "SSC", "Banking Exams", "GATE", "CAT", "GRE", "GMAT", "IELTS",
]

print("Starting to populate educational categories...")

count = 0
for cat_name in education_categories:
    slug = cat_name.lower().replace(" ", "-").replace(".", "")
    category, created = Category.objects.get_or_create(name=cat_name, defaults={'slug': slug})
    if created:
        print(f"Created: {cat_name}")
        count += 1
    else:
        print(f"Exists: {cat_name}")

print(f"\nFinished! Added {count} new categories.")
print(f"Total categories: {Category.objects.count()}")
