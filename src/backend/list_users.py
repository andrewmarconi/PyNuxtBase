import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.django_app.settings')
django.setup()

from app.django_app.apps.users.models import User

users = User.objects.all()
for user in users:
    print(f"Username: {user.username}, Email: {user.email}")
