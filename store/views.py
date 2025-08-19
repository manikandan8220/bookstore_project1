from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView
from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import Author, Category, Book
from .serializers import AuthorSerializer, CategorySerializer, BookSerializer
from .filters import BookFilter

# -------- API VIEWSETS (DRF) --------
class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all().order_by('name')
    serializer_class = AuthorSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['name']
    search_fields = ['name']

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    filterset_fields = ['name', 'slug']
    search_fields = ['name', 'slug']

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all().select_related('author').prefetch_related('categories')
    serializer_class = BookSerializer
    permission_classes = [AllowAny]
    filterset_class = BookFilter
    search_fields = ['title', 'author__name']          # SearchFilter
    ordering_fields = ['rating', 'published_date']     # OrderingFilter
    ordering = ['-published_date']                     # default

# -------- HTML VIEWS (server-rendered templates) --------
class BookListPage(ListView):
    template_name = 'store/book_list.html'
    model = Book
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        qs = Book.objects.all().select_related('author').prefetch_related('categories')
        # same GET params as API for familiarity
        q = self.request.GET.get('q')  # search on title/author
        author = self.request.GET.get('author')
        category = self.request.GET.get('category')
        price_min = self.request.GET.get('price_min')
        price_max = self.request.GET.get('price_max')
        order = self.request.GET.get('order')  # 'rating' or 'published_date' (+ optional '-' prefix)

        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(author__name__icontains=q))
        if author:
            qs = qs.filter(author__name__icontains=author)
        if category:
            if category.isdigit():
                qs = qs.filter(categories__id=int(category))
            else:
                qs = qs.filter(categories__slug=category)
        if price_min:
            qs = qs.filter(price__gte=price_min)
        if price_max:
            qs = qs.filter(price__lte=price_max)

        if order in ['rating', 'published_date', '-rating', '-published_date']:
            qs = qs.order_by(order)

        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = Category.objects.all()
        ctx['authors'] = Author.objects.all()
        ctx['params'] = self.request.GET
        return ctx

class BookDetailPage(DetailView):
    template_name = 'store/book_detail.html'
    model = Book
    context_object_name = 'book'

def home(request):
    return render(request, 'store/home.html', {})
