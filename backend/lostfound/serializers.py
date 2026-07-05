from decimal import Decimal, ROUND_HALF_UP

from rest_framework import serializers

from accounts.serializers import UserSerializer
from .models import LostFoundPost


def _round_coordinate(value):
    """坐标四舍五入到6位小数（约10米精度）"""
    if value is None or value == '':
        return None
    return Decimal(str(value)).quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)


class CoordinateField(serializers.DecimalField):
    """自定义坐标字段 — 接收前端坐标时自动四舍五入"""
    def __init__(self, **kwargs):
        kwargs.setdefault('max_digits', 9)
        kwargs.setdefault('decimal_places', 6)
        kwargs.setdefault('required', False)
        kwargs.setdefault('allow_null', True)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        if data in (None, ''):
            return None
        return super().to_internal_value(_round_coordinate(data))


class LostFoundPostSerializer(serializers.ModelSerializer):
    """
    报失/寻主序列化器 — 额外提供发布者详情、脱敏电话、坐标自动四舍五入
    """
    publisher = UserSerializer(read_only=True)
    latitude = CoordinateField()
    longitude = CoordinateField()
    contact_phone_display = serializers.SerializerMethodField()

    class Meta:
        model = LostFoundPost
        fields = '__all__'
        read_only_fields = ['publisher', 'created_at', 'updated_at', 'contact_phone_display']

    def get_contact_phone_display(self, obj):
        """电话号码脱敏 — 本人/管理员可见完整号码，其他人中间四位隐藏"""
        request = self.context.get('request')
        phone = obj.contact_phone
        if not phone:
            return None
        if request and request.user.is_authenticated:
            if request.user == obj.publisher:
                return phone
            if getattr(request.user.profile, 'role', None) == 'admin':
                return phone
        phone_str = str(phone).strip()
        if len(phone_str) >= 7:
            return phone_str[:3] + '****' + phone_str[-4:]
        return phone_str[:3] + '****'

    def validate_photo_urls(self, value):
        """校验至少上传1张照片"""
        if not value or not isinstance(value, list) or len(value) < 1:
            raise serializers.ValidationError('请至少上传 1 张宠物照片')
        return value

    def validate_address_text(self, value):
        text = (value or '').strip()
        if not text:
            return ''
        return text
