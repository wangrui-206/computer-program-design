## 实现商品的推荐
import re
import django
import os
# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Mybigwork.settings')
django.setup()
# 导入包
from django.http import JsonResponse
from app01.models import Product
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json

def load_product_id_to_index():
    with open('product_id_to_index_comment.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def load_similarity_data():
    with open('product_similarity.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def recommend_products(request, id,number=8):
    """
    实现商品推荐，计算商品之间的相似度并返回前number个相似商品
    """
    # # 获取所有商品描述
    # products = Product.objects.filter(is_delete=False)
    # descriptions = [product.introduce for product in products]
    #
    # # 文本预处理和特征提取
    # tfidf_vectorizer = TfidfVectorizer(max_features=5000)
    # tfidf_matrix = tfidf_vectorizer.fit_transform(descriptions)
    #
    # # 计算相似度
    # cosine_sim = cosine_similarity(tfidf_matrix)
    # 加载相似度数据
    similarity_data = load_similarity_data()

    # 转换 similarity_data 中的列表为元组
    for product_id, scores in similarity_data.items():
        similarity_data[product_id] = [(int(product_id_str), score) for product_id_str, score in scores]
    # 获取当前商品的相似度分数列表
    sim_scores = similarity_data.get(str(id), [])
    print(f"sim_scores for product {id}: {sim_scores}")
    # 确保sim_scores是一个列表，其中每个元素都是一个元组(商品ID, 相似度分数)
    if not all(isinstance(item, tuple) and len(item) == 2 for item in sim_scores):
        raise ValueError("sim_scores should be a list of tuples (product_id, score)")
    # 根据相似度分数对商品进行排序并获取推荐商品ID
    recommended_product_ids = [product_id for product_id, _ in sorted(sim_scores, key=lambda x: x[1], reverse=True)[:number]]

    return JsonResponse({'recommended_products': recommended_product_ids})

    # # 加载商品ID到索引的映射
    # product_id_to_index = load_product_id_to_index()
    # # 获取商品列表
    # products = Product.objects.filter(is_delete=False)
    #
    # # 从文件中加载相似度矩阵
    # with open('product_similarity.json', 'r', encoding='utf-8') as file:
    #     sim_dict = json.load(file)    # 获取当前商品索引
    # # 获取当前商品的相似度列表
    # sim_scores = sim_dict[str(id)]
    #
    # # current_product_index = list(products.values_list('id', flat=True)).index(id)
    #
    # # 获取相似度分数
    # # sim_scores = list(enumerate(cosine_sim[current_product_index]))
    #
    # # 根据相似度分数排序
    # sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    #
    # # 获取前number个最相似的商品
    # sim_scores = sim_scores[1:number+1]  # 排除自身,返回前number个
    #
    # # 获取商品ID
    # recommended_product_ids = [products[index].id for index, _ in sim_scores]
    #
    # # 返回推荐商品ID
    # return JsonResponse({'recommended_products': recommended_product_ids})



from sklearn.metrics.pairwise import cosine_similarity
from app01.models import Product, Comment
from nltk.tokenize import word_tokenize

# 读取停用词列表
def load_stopwords(filepath):
    with open(filepath, 'r', encoding='utf-8') as file:
        stopwords = file.read().splitlines()
    return set(stopwords)

# 预处理评论文本
def preprocess_text(text, stopwords):
    # 转换为小写
    text = text.lower()
    # 使用正则表达式去除非字母字符
    text = re.sub(r'\W+', ' ', text)
    # 分词
    words = word_tokenize(text)
    # 去除停用词
    filtered_words = [word for word in words if word not in stopwords]
    # 重新组合成字符串
    return ' '.join(filtered_words)

# 获取所有商品描述
products = Product.objects.filter(is_delete=False)
descriptions = [product.introduce for product in products]

# 文本预处理和特征提取
tfidf_vectorizer = TfidfVectorizer(max_features=5000)
tfidf_matrix = tfidf_vectorizer.fit_transform(descriptions)

# 计算相似度
cosine_sim = cosine_similarity(tfidf_matrix)

# 将相似度矩阵转换为字典并存储到文件中
sim_dict = {}
for i in range(len(products)):
    product_id = str(products[i].id)
    sim_scores = [(str(products[j].id), score) for j, score in enumerate(cosine_sim[i])]
    sim_dict[product_id] = sim_scores

# 将字典转换为JSON格式并保存到文件
with open('product_similarity.json', 'w', encoding='utf-8') as file:
    json.dump(sim_dict, file)



