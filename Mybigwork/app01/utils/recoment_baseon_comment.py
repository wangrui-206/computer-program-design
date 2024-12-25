import django
import os


# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Mybigwork.settings')
django.setup()


from app01.models import Comment,Product
import re
import jieba

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json
from django.conf import settings
import pickle
from scipy.sparse import csr_matrix

## 实现基于评论的商品推荐



def load_stopwords(stopwords_file):
    """
    实现加载停用词
    """
    stopwords = set()
    with open(stopwords_file, 'r', encoding='utf-8') as f:
        for line in f:
            stopwords.add(line.strip())
    return stopwords

# 定义文本预处理函数
def preprocess_text_chinese(text):
    """
    实现评论文本预处理
    """
    # 移除标点符号
    text = re.sub(r'[^\u4e00-\u9fa5]+', '', text)
    # 分词
    words = jieba.lcut(text)
    # 移除停用词
    words = [word for word in words if word not in stopwords]
    return ' '.join(words)

def load_cosine_sim():
    # 从文件加载 cosine_sim 矩阵
    with open('cosine_sim_matrix_comment.npy', 'rb') as f:
        cosine_sim = np.load(f)
    return cosine_sim


def load_product_id_to_index(filepath):
    """
    从文件加载商品ID到索引的映射。
    :param filepath: 映射文件所在的路径。
    :return: 商品ID到索引的字典。
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        product_id_to_index = json.load(f)
    return product_id_to_index


def get_recommendations(request,product_id, number):
    """
    实现根据商品相似度矩阵进行推荐
    :param product_id: 当前商品的ID
    :param cosine_sim: 商品之间的余弦相似度矩阵
    :param product_id_to_index: 商品ID到矩阵索引的映射字典
    :param number: 要推荐的商品数量
    :return: 推荐的商品ID列表
    """
    cosine_sim=load_cosine_sim()
    product_id_to_index = load_product_id_to_index('product_id_to_index_comment.json')

    # print(product_id_to_index.keys())  # 查看所有键
    # print('product_id_to_index5',product_id_to_index[5])
    print('product_id_to_index;5',product_id_to_index['5'])

    # 获取产品在相似度矩阵中的索引
    idx = product_id_to_index[str(product_id)]

    # 获取相似度分数
    print("cosine_sim shape:", cosine_sim.shape)

    sim_scores = list(enumerate(cosine_sim[idx]))

    # 根据相似度分数排序
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # 获取除了自己之外的前number个最相似的商品
    sim_scores = sim_scores[1:number + 1]

    # 获取商品ID
    recommended_product_ids = [index_to_product_id[i[0]] for i in sim_scores]

    return recommended_product_ids

# 第一步，评论的获取
comments=Comment.objects.all()
stopwords_file = os.path.join(settings.BASE_DIR, 'app01', 'static', '停用词.txt')
stopwords = load_stopwords(stopwords_file)

# 预处理所有评论
processed_comments = [preprocess_text_chinese(comment.content) for comment in comments]

# 使用TF-IDF进行特征提取
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(processed_comments)

from scipy.sparse import issparse

# 获取每个商品的评论TF-IDF向量的平均值
# tfidf_sum = tfidf_matrix.sum(axis=0)
# tfidf_avg = tfidf_sum / tfidf_matrix.shape[0]






# 获取每个商品的评论TF-IDF向量的总和
tfidf_sum = tfidf_matrix.sum(axis=0).A1  # 转换为1维数组

# 获取每个商品的评论数量
comment_counts = np.diff(tfidf_matrix.indptr)

# 处理除以零的情况，确保tfidf_sum是二维数组
tfidf_avg = tfidf_sum / np.where(comment_counts[:, None] == 0, 1, comment_counts[:, None]).reshape(-1, 1)

# 计算商品之间的相似度
cosine_sim = cosine_similarity(tfidf_avg)

print("cosine_sim shape after fix:", cosine_sim.shape)




# # 检查tfidf_avg是否为稀疏矩阵，如果是，则转换为稠密数组
# if issparse(tfidf_avg):
#     tfidf_avg = tfidf_avg.toarray()
#
# # 如果tfidf_avg是np.matrix类型，转换为numpy数组
# if isinstance(tfidf_avg, np.matrix):
#     tfidf_avg = np.asarray(tfidf_avg)
#
# # 计算商品之间的相似度
# cosine_sim = cosine_similarity(tfidf_avg)
print("cosine_sim shape111:", cosine_sim.shape)

# 创建一个从商品ID到索引的映射字典
product_id_to_index = {product.id: index for index, product in enumerate(Product.objects.all())}

# print(product_id_to_index.keys())  # 查看所有键


# 从索引到商品ID的反向映射
index_to_product_id = {v: k for k, v in product_id_to_index.items()}

# 保存相似度矩阵
np.save('cosine_sim_matrix_comment.npy', cosine_sim)

# 保存商品ID到索引的映射
with open('product_id_to_index_comment.json', 'w') as f:
    json.dump(product_id_to_index, f)