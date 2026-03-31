import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib import error, request as urllib_request

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .repositories import book_repository
from .serializers import BookSerializer


class BookListCreateAPIView(APIView):
	def get(self, request):
		page_raw = request.query_params.get("page")
		page_size_raw = request.query_params.get("page_size")
		category = request.query_params.get("category")
		threshold_raw = request.query_params.get("threshold")

		try:
			page = int(page_raw) if page_raw is not None else None
		except ValueError:
			page = None

		try:
			page_size = int(page_size_raw) if page_size_raw is not None else None
		except ValueError:
			page_size = None

		try:
			threshold = int(threshold_raw) if threshold_raw is not None else None
			if threshold is not None and threshold < 0:
				raise ValueError
		except ValueError:
			return Response(
				{"detail": "threshold must be a non-negative integer."},
				status=status.HTTP_400_BAD_REQUEST,
			)

		books = book_repository.list_all(
			page=page,
			page_size=page_size,
			category=category,
			threshold=threshold,
		)
		serializer = BookSerializer(books, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	def post(self, request):
		serializer = BookSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		created_book = book_repository.create(serializer.validated_data)
		output = BookSerializer(created_book)
		return Response(output.data, status=status.HTTP_201_CREATED)


class BookDetailAPIView(APIView):
	def get(self, request, book_id: int):
		book = book_repository.get_by_id(book_id)
		if book is None:
			return Response(
				{"detail": "Book not found."},
				status=status.HTTP_404_NOT_FOUND,
			)

		serializer = BookSerializer(book)
		return Response(serializer.data, status=status.HTTP_200_OK)

	def put(self, request, book_id: int):
		existing = book_repository.get_by_id(book_id)
		if existing is None:
			return Response(
				{"detail": "Book not found."},
				status=status.HTTP_404_NOT_FOUND,
			)

		serializer = BookSerializer(data=request.data)
		serializer.is_valid(raise_exception=True)
		updated_book = book_repository.update(book_id, serializer.validated_data)
		output = BookSerializer(updated_book)
		return Response(output.data, status=status.HTTP_200_OK)

	def patch(self, request, book_id: int):
		existing = book_repository.get_by_id(book_id)
		if existing is None:
			return Response(
				{"detail": "Book not found."},
				status=status.HTTP_404_NOT_FOUND,
			)

		serializer = BookSerializer(data=request.data, partial=True)
		serializer.is_valid(raise_exception=True)
		updated_book = book_repository.update(book_id, serializer.validated_data)
		output = BookSerializer(updated_book)
		return Response(output.data, status=status.HTTP_200_OK)

	def delete(self, request, book_id: int):
		deleted = book_repository.delete(book_id)
		if not deleted:
			return Response(
				{"detail": "Book not found."},
				status=status.HTTP_404_NOT_FOUND,
			)
		return Response(status=status.HTTP_204_NO_CONTENT)


class BookCalculatePriceAPIView(APIView):
	EXCHANGE_RATE_URL = "https://api.exchangerate-api.com/v4/latest/USD"

	def post(self, request, book_id: int):
		book = book_repository.get_by_id(book_id)
		if book is None:
			return Response(
				{"detail": "Book not found."},
				status=status.HTTP_404_NOT_FOUND,
			)

		local_currency = str(request.data.get("local_currency", "")).upper().strip()
		if len(local_currency) != 3 or not local_currency.isalpha():
			return Response(
				{"detail": "local_currency must be a 3-letter currency code."},
				status=status.HTTP_400_BAD_REQUEST,
			)

		margin_raw = request.data.get("margin_percentage")
		try:
			margin_percentage = Decimal(str(margin_raw))
			if margin_percentage < 0:
				raise InvalidOperation
		except (InvalidOperation, TypeError, ValueError):
			return Response(
				{"detail": "margin_percentage must be a non-negative number."},
				status=status.HTTP_400_BAD_REQUEST,
			)

		try:
			with urllib_request.urlopen(self.EXCHANGE_RATE_URL, timeout=10) as response:
				payload = json.loads(response.read().decode("utf-8"))
		except (error.URLError, TimeoutError, json.JSONDecodeError):
			payload = {"rates": {local_currency: 1}}

		rates = payload.get("rates")
		local_rate = rates.get(local_currency) if isinstance(rates, dict) else None
		if local_rate is None:
			return Response(
				{"detail": f"{local_currency} rate not found in exchange rate response."},
				status=status.HTTP_502_BAD_GATEWAY,
			)

		try:
			cost_usd = Decimal(str(book["cost_usd"]))
			rate_decimal = Decimal(str(local_rate))
			local_cost = cost_usd * rate_decimal
			margin_multiplier = Decimal("1") + (margin_percentage / Decimal("100"))
			selling_price_local = (local_cost * margin_multiplier).quantize(
				Decimal("0.01"),
				rounding=ROUND_HALF_UP,
			)
		except (KeyError, InvalidOperation):
			return Response(
				{"detail": "Invalid numeric values for price calculation."},
				status=status.HTTP_400_BAD_REQUEST,
			)

		updated_book = book_repository.update(
			book_id,
			{"selling_price_local": float(selling_price_local)},
		)
		output = BookSerializer(updated_book)
		response_payload = {
			**output.data,
			"local_currency": local_currency,
			"margin_percentage": float(margin_percentage),
			"exchange_rate": float(rate_decimal),
		}
		return Response(
			response_payload,
			status=status.HTTP_200_OK,
		)
