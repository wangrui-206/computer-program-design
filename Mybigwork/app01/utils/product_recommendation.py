## 实现商品的推荐

# 导入包
from django.http import JsonResponse
from app01.models import Product
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def recommend_products(request, id,number=8):
    """
    实现商品推荐，计算商品之间的相似度并返回前number个相似商品
    """
    # 获取所有商品描述
    products = Product.objects.all()
    descriptions = [product.introduce for product in products]

    # 文本预处理和特征提取
    tfidf_vectorizer = TfidfVectorizer(max_features=5000)
    tfidf_matrix = tfidf_vectorizer.fit_transform(descriptions)

    # 计算相似度
    cosine_sim = cosine_similarity(tfidf_matrix)

    # 获取当前商品索引
    current_product_index = list(products.values_list('id', flat=True)).index(id)

    # 获取相似度分数
    sim_scores = list(enumerate(cosine_sim[current_product_index]))

    # 根据相似度分数排序
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # 获取前number个最相似的商品
    sim_scores = sim_scores[1:number+1]  # 排除自身,返回前number个

    # 获取商品ID
    recommended_product_ids = [products[index].id for index, _ in sim_scores]

    # 返回推荐商品ID
    return JsonResponse({'recommended_products': recommended_product_ids})





