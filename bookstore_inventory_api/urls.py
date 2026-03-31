from django.urls import path

from .views import BookCalculatePriceAPIView, BookDetailAPIView, BookListCreateAPIView


urlpatterns = [
    path("books/", BookListCreateAPIView.as_view(), name="book-list-create"),
    path("books/<int:book_id>/", BookDetailAPIView.as_view(), name="book-detail"),
    path(
        "books/<int:book_id>/calculate-price/",
        BookCalculatePriceAPIView.as_view(),
        name="book-calculate-price",
    ),
]
