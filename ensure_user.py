
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore_project.settings')
django.setup()

from django.contrib.auth.models import User

username = "siddharth"
password = "Pass@123"
email = "kalesiddharth423@gmail.com"

try:
    user = User.objects.get(username=username)
    print(f"User '{username}' already exists.")
    user.set_password(password)
    user.email = email
    user.save()
    print(f"Updated password for '{username}' to '{password}' and email to '{email}'.")
except User.DoesNotExist:
    user = User.objects.create_user(username=username, password=password, email=email)
    print(f"Created new user '{username}' with password '{password}' and email '{email}'.")

print("User setup complete.")
