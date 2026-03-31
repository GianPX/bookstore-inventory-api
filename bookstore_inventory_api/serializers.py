import re

from rest_framework import serializers

from .models import Book


class BookSerializer(serializers.ModelSerializer):
    cost_usd = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        coerce_to_string=False,
    )

    def validate_cost_usd(self, value):
        if value <= 0:
            raise serializers.ValidationError("cost_usd must be greater than 0.")
        return value

    def validate_stock_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("stock_quantity must not be negative.")
        return value

    def validate_isbn(self, value):
        digits_only = re.sub(r"[-\s]", "", value)
        if not digits_only.isdigit() or len(digits_only) not in (10, 13):
            raise serializers.ValidationError(
                "isbn must be a valid 10 or 13 digit format."
            )
        return value

    class Meta:
        model = Book
        fields = "__all__"
        extra_kwargs = {
            "isbn": {"validators": []},
        }
