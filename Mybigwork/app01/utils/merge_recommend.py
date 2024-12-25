import json

from django.http import JsonResponse

from app01.utils.product_recommendation import recommend_products
from app01.utils.recoment_baseon_comment import get_recommendations
from app01.utils.apriori_recommend_products import updated_recommendation
from app01.utils.recommended_products import user_based_collaborative_filtering


def combined_recommendations(request,product_id, number):
    # 调用各个推荐算法获取推荐商品ID列表
    recommendations_intro = recommend_products(request,product_id, number)
    print("recommendations_intro",recommendations_intro)
    recommendations_reviews = get_recommendations(request,product_id, number)
    print("recommendations_reviews",recommendations_reviews)
    user_id=request.session["info"]["account_number"]
    recommendations_user_behavior = updated_recommendation(request,user_id)
    print("recommendations_user_behavior",recommendations_user_behavior)
    recommendations_user_comments = user_based_collaborative_filtering(request,user_id, number)
    print("recommendations_user_comments",recommendations_user_comments)


    # recommendations_intro = json.loads(recommendations_intro)
    # recommendations_reviews = json.loads(recommendations_reviews)
    # recommendations_user_behavior = json.loads(recommendations_user_behavior)
    # recommendations_user_comments = json.loads(recommendations_user_comments)
    # 创建一个空列表，用于存储所有推荐商品ID
    all_recommendations = []

    # 交叉添加推荐商品ID到总列表
    max_length = max(len(recommendations_intro), len(recommendations_reviews),
                     len(recommendations_user_behavior), len(recommendations_user_comments))
    for i in range(max_length):
        if i < len(recommendations_intro):
            all_recommendations.append(recommendations_intro[i])
        if i < len(recommendations_reviews):
            all_recommendations.append(recommendations_reviews[i])
        if i < len(recommendations_user_behavior):
            all_recommendations.append(recommendations_user_behavior[i])
        if i < len(recommendations_user_comments):
            all_recommendations.append(recommendations_user_comments[i])

    # 去重
    unique_recommendations = list(dict.fromkeys(all_recommendations))

    # 根据需求返回指定数量的推荐
    limited_combined = unique_recommendations[:number]

    # 返回前num_recommendations个商品ID
    return JsonResponse(limited_combined, safe=False)


def combined_recommendations_byuser(request, number):
    # 调用各个推荐算法获取推荐商品ID列表
    user_id=request.session["info"]["account_number"]
    recommendations_user_behavior = updated_recommendation(request,user_id)
    recommendations_user_comments = user_based_collaborative_filtering(request,user_id, number)

    # 创建一个空列表，用于存储所有推荐商品ID
    all_recommendations = []

    # 交叉添加推荐商品ID到总列表
    max_length = max(len(recommendations_user_behavior), len(recommendations_user_comments))
    for i in range(max_length):
        if i < len(recommendations_user_behavior):
            all_recommendations.append(recommendations_user_behavior[i])
        if i < len(recommendations_user_comments):
            all_recommendations.append(recommendations_user_comments[i])

    # 去重
    unique_recommendations = list(dict.fromkeys(all_recommendations))

    # 根据需求返回指定数量的推荐
    limited_combined = unique_recommendations[:number]

    # 返回前num_recommendations个商品ID
    return JsonResponse(limited_combined, safe=False)