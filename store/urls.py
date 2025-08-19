from django.urls import path
from .views import home, BookListPage, BookDetailPage

urlpatterns = [
    path('', home, name='home'),
    path('books/', BookListPage.as_view(), name='book_list'),
    path('books/<int:pk>/', BookDetailPage.as_view(), name='book_detail'),
]
