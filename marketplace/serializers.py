from rest_framework import serializers
from .models import Listing, Bid, Transaction


class BidSerializer(serializers.Serializer):
    bidder = serializers.CharField(read_only=True)
    amount = serializers.FloatField(min_value=0)
    timestamp = serializers.DateTimeField(read_only=True)


class ListingSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    artwork = serializers.CharField(read_only=True)
    seller = serializers.CharField(read_only=True)
    starting_bid = serializers.FloatField(min_value=0)
    current_bid = serializers.FloatField(read_only=True)
    highest_bidder = serializers.CharField(read_only=True)
    bids = BidSerializer(many=True, read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_sold = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    sold_at = serializers.DateTimeField(read_only=True)

    def create(self, validated_data):
        return Listing(**validated_data).save()


class TransactionSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    listing = serializers.CharField(read_only=True)
    artwork = serializers.CharField(read_only=True)
    seller = serializers.CharField(read_only=True)
    buyer = serializers.CharField(read_only=True)
    amount = serializers.FloatField(read_only=True)
    transaction_date = serializers.DateTimeField(read_only=True)
