from rest_framework import serializers
from .models import PortalCarousel


class PortalCarouselSerializer(serializers.ModelSerializer):
    """轮播图序列化器"""
    class Meta:
        model = PortalCarousel
        fields = '__all__'
