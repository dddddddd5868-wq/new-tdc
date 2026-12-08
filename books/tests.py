from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Author, Book
from .serializers import AuthorSerializer


class BookApiTests(APITestCase):
    def setUp(self):
        self.author = Author.objects.create(name="Лев Толстой")
        self.book = Book.objects.create(
            title="Война и мир",
            author=self.author,
            published_year=1869,
        )

    def test_book_list_is_public_and_paginated(self):
        for index in range(5):
            Book.objects.create(
                title=f"Книга {index}",
                author=self.author,
                published_year=1900 + index,
            )

        response = self.client.get("/api/books/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 6)
        self.assertEqual(len(response.data["results"]), 5)
        self.assertIsNotNone(response.data["next"])

    def test_book_creation_requires_authentication(self):
        response = self.client.post(
            "/api/books/",
            {
                "title": "Анна Каренина",
                "author": self.author.id,
                "description": "",
                "published_year": 1878,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_create_book(self):
        self.client.force_authenticate(user=self._create_user())
        response = self.client.post(
            "/api/books/",
            {
                "title": "Анна Каренина",
                "author": self.author.id,
                "description": "",
                "published_year": 1878,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_token_endpoint_returns_authentication_token(self):
        self._create_user()
        response = self.client.post(
            "/api/token/",
            {"username": "api-user", "password": "secure-test-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_validation_rejects_empty_title_short_author_and_future_year(self):
        self.client.force_authenticate(user=self._create_user())
        future_year = timezone.localdate().year + 1
        invalid_book = self.client.post(
            "/api/books/",
            {
                "title": "   ",
                "author": self.author.id,
                "published_year": future_year,
            },
            format="json",
        )
        invalid_author = AuthorSerializer(data={"name": "A", "bio": ""})

        self.assertEqual(invalid_book.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", invalid_book.data)
        self.assertIn("published_year", invalid_book.data)
        self.assertFalse(invalid_author.is_valid())
        self.assertIn("name", invalid_author.errors)

    def test_search_filter_and_author_books_route(self):
        search_response = self.client.get("/api/books/?search=Война")
        author_response = self.client.get(f"/api/books/?author={self.author.id}")
        nested_response = self.client.get(f"/api/authors/{self.author.id}/books/")

        self.assertEqual(search_response.data["count"], 1)
        self.assertEqual(author_response.data["count"], 1)
        self.assertEqual(nested_response.data["count"], 1)

    def test_authenticated_user_can_update_and_delete_book(self):
        self.client.force_authenticate(user=self._create_user())
        update_response = self.client.patch(
            f"/api/books/{self.book.id}/",
            {"title": "Новое название"},
            format="json",
        )
        delete_response = self.client.delete(f"/api/books/{self.book.id}/")

        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Book.objects.filter(id=self.book.id).exists())

    def _create_user(self):
        from django.contrib.auth import get_user_model

        return get_user_model().objects.create_user(
            username="api-user",
            password="secure-test-password",
        )
