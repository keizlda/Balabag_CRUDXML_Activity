from django.urls import path
from .views import books, book_detail

urlpatterns = [
    path('books/', books, name='books'),
    path('books/<int:book_id>/', book_detail, name='book_detail'),
]