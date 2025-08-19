import django_filters
from .models import Book

class BookFilter(django_filters.FilterSet):
    # price range
    price_min = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    price_max = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    # filter by author name (case-insensitive contains)
    author = django_filters.CharFilter(field_name='author__name', lookup_expr='icontains')
    # filter by category id or slug via query param 'category' (works for either)
    category = django_filters.CharFilter(method='filter_category')

    def filter_category(self, queryset, name, value):
        # try id, else slug
        if value.isdigit():
            return queryset.filter(categories__id=int(value))
        return queryset.filter(categories__slug=value)

    class Meta:
        model = Book
        fields = ['author', 'category', 'price_min', 'price_max']
