from rest_framework import serializers
from accounts.serializers import UserSerializer
from .models import ArticleFavorite, CmsArticle, CmsCategory


class CmsCategorySerializer(serializers.ModelSerializer):
    """文章分类序列化器"""
    class Meta:
        model = CmsCategory
        fields = '__all__'


class CmsArticleSerializer(serializers.ModelSerializer):
    """
    文章序列化器 — 额外提供作者详情、分类名称、收藏状态
    """
    author = UserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = CmsArticle
        fields = '__all__'

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return ArticleFavorite.objects.filter(article=obj, user=request.user).exists()
        return False


class ArticleFavoriteItemSerializer(serializers.ModelSerializer):
    """收藏项序列化器 — 包含被收藏文章的完整信息"""
    article = CmsArticleSerializer(read_only=True)

    class Meta:
        model = ArticleFavorite
        fields = ['id', 'created_at', 'article']
