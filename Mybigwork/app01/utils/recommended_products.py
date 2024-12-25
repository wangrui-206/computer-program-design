from django.db.models import Count, Sum, Avg, F
from django.db.models.functions import Coalesce
from django.http import JsonResponse

from app01.models import *
from decimal import Decimal


def calculate_pearson_correlation(user1_ratings, user2_ratings):
    # 将用户的评分转换为字典格式
    user1_ratings_dict = {r['product_id']: r['rating'] for r in user1_ratings}
    user2_ratings_dict = {r['product_id']: r['rating'] for r in user2_ratings}

    # 找出两个用户共同评分的商品
    common_ratings = {product_id: (user1_ratings_dict[product_id], user2_ratings_dict[product_id])
                      for product_id in user1_ratings_dict if product_id in user2_ratings_dict}

    if len(common_ratings) == 0:
        return 0

    # 计算皮尔逊相关系数
    n = len(common_ratings)

    sum1 = sum(user1_ratings_dict.values())
    sum2 = sum(user2_ratings_dict.values())

    sum1_sq = sum([rating ** 2 for rating in user1_ratings_dict.values()])
    sum2_sq = sum([rating ** 2 for rating in user2_ratings_dict.values()])

    p_sum = sum([user1_ratings_dict[product_id] * user2_ratings_dict[product_id] for product_id in common_ratings])

    num = p_sum - (sum1 * sum2 / n)
    den = ((sum1_sq - (sum1 ** 2) / n) * (sum2_sq - (sum2 ** 2) / n)) ** 0.5

    if den == 0:
        return 0

    r = num / den
    return r


def user_based_collaborative_filtering(request,target_user_id, num_recommendations=8):
    print("111111")
    # 获取目标用户评分过的商品及其评分
    target_user_ratings = Comment.objects.filter(user_id=target_user_id).values('product_id', 'rating')

    if not target_user_ratings:
        recommended_products = Product.objects.order_by('-sale_volume')[:num_recommendations]
        # 确保所有元素都是字典类型
        recommended_products = [rp for rp in recommended_products if isinstance(rp, dict)]
        product_ids = [rp['product_id'] for rp in recommended_products[:num_recommendations]]
        return product_ids

    # 获取所有用户的评分，并使用prefetch_related减少查询次数
    all_user_ratings = Comment.objects.all().values('user_id', 'product_id', 'rating')

    # 使用字典缓存用户的评分数据，减少数据库查询
    user_ratings_cache = {}

    # 计算与其他用户的相似度
    user_similarities = {}
    for user_rating in all_user_ratings:
        if user_rating['user_id'] != target_user_id:
            other_user_id = user_rating['user_id']
            if other_user_id not in user_ratings_cache:
                user_ratings_cache[other_user_id] = list(
                    Comment.objects.filter(user_id=other_user_id).values('product_id', 'rating')
                )
            other_user_ratings = user_ratings_cache[other_user_id]
            similarity = calculate_pearson_correlation(target_user_ratings, other_user_ratings)
            user_similarities[other_user_id] = similarity

    # 检查是否有正相似度或是否有共同评分的商品
    if not any(similarity > 0 for similarity in user_similarities.values()):
        recommended_products = Product.objects.order_by('-sale_volume')[:num_recommendations]
        # 确保所有元素都是字典类型
        recommended_products = [rp for rp in recommended_products if isinstance(rp, dict)]
        product_ids = [rp['product_id'] for rp in recommended_products[:num_recommendations]]
        return product_ids

    # 对相似度进行排序，获取最相似的几个用户
    sorted_user_similarities = sorted(user_similarities.items(), key=lambda x: x[1], reverse=True)[:num_recommendations]

    # 获取最相似用户喜欢的商品，并排除目标用户已经评分过的商品
    recommended_products = []
    target_user_product_ids = {ur['product_id'] for ur in target_user_ratings}
    for user_id, _ in sorted_user_similarities:
        for ur in user_ratings_cache[user_id]:
            if ur['product_id'] not in target_user_product_ids:
                recommended_products.append(ur)

    # 如果推荐列表为空，则按销量推荐
    if not recommended_products:
        recommended_products = Product.objects.order_by('-sale_volume')[:num_recommendations]
        # 确保所有元素都是字典类型
        recommended_products = [rp for rp in recommended_products if isinstance(rp, dict)]
        product_ids = [rp['product_id'] for rp in recommended_products[:num_recommendations]]
        return product_ids

    # 根据评分和相似度对推荐商品进行排序，这里只根据评分排序，因为相似度已经在选择用户时考虑了
    recommended_products.sort(key=lambda x: x['rating'], reverse=True)

    # 确保所有元素都是字典类型
    recommended_products = [rp for rp in recommended_products if isinstance(rp, dict)]
    # 获取商品对象列表，使用列表推导式和一次查询来获取商品对象
    product_ids = [rp['product_id'] for rp in recommended_products[:num_recommendations]]
    print("product_ids:", product_ids)
    # product_objects = Product.objects.filter(id__in=product_ids)
    # 返回json格式的ID就行
    return product_ids
