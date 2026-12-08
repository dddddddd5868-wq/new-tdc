from rest_framework import decorators, permissions, response, viewsets

from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author").all().order_by("id")
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ["author"]
    search_fields = ["title"]


class AuthorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Author.objects.all().order_by("id")
    serializer_class = AuthorSerializer

    @decorators.action(
        detail=True,
        methods=["get"],
        url_path="books",
        permission_classes=[permissions.AllowAny],
    )
    def books(self, request, pk=None):
        author = self.get_object()
        books = author.books.select_related("author").all().order_by("id")
        page = self.paginate_queryset(books)
        if page is not None:
            serializer = BookSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = BookSerializer(books, many=True)
        return response.Response(serializer.data)
