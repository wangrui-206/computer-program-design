from django.db import models
from apyori import apriori
from itertools import groupby
from django.http import HttpRequest
from app01.models import *
from django.db.models import Count

# 数据准备
def prepare_transactions(user):
    """
    准备事务数据，综合用户点击、购物车和订单数据。
    """
    transactions = []
    # 获取用户点击记录，并创建事务数据
    user_clicks = ProductClick.objects.filter(user=user).values('goodsid').annotate(clicks=Count('goodsid')).order_by('-clicks')
    for click in user_clicks:
        transactions.append([click['goodsid']])
    # 获取用户购物车中的商品，并创建事务数据
    cart_items = CartItem.objects.filter(user=user).values_list('goodsid', flat=True)
    transactions.append(list(cart_items))
    # 获取用户订单中的商品，并创建事务数据
    order_items = OrderItem.objects.filter(order__user=user).values('goodsid').annotate(count=Count('goodsid')).order_by('-count')
    for order_item in order_items:
        transactions.append([order_item['goodsid']])
    return transactions

# 频繁项集挖掘
def find_frequent_itemsets(transactions, min_support=0.01, min_confidence=0.5, min_lift=1.2, min_length=2):
    try:
        results = list(apriori(transactions, min_support=min_support, min_confidence=min_confidence, min_lift=min_lift, min_length=min_length))
        return results
    except Exception as e:
        # 异常处理，例如打印错误日志或返回空结果
        print(f"Error during Apriori algorithm execution: {e}")
        return []

# 规则筛选
def filter_rules(results, min_confidence=0.7):
    filtered_rules = []
    for result in results:
        for rule in result.ordered_statistics:
            confidence = rule.confidence
            if confidence > min_confidence:
                filtered_rules.append(rule)
    return filtered_rules

# 推荐生成函数
def recommend_items(items, rules):
    recommended = []
    item_ids = {str(item) for item in items}
    for rule in rules:
        antecedents = {str(ant) for ant in rule.items_base}
        if antecedents.issubset(item_ids):
            consequents = {str(con) for con in rule.items_add}
            recommended.extend(consequents - item_ids)
    return recommended

# 获取推荐商品
def get_recommended_products(recommendation_ids, request):
    recommended_products = Product.objects.filter(id__in=recommendation_ids)
    return recommended_products

def updated_recommendation(user, request):
    # 获取当前用户的商品点击记录
    user_clicks = ProductClick.objects.filter(user=user).values_list('goodsid', flat=True)
    # 获取当前用户的购物车商品
    user_cart_items = CartItem.objects.filter(user=user, isdelete=False).values_list('goodsid', flat=True)
    # 获取当前用户的订单商品
    user_order_items = OrderItem.objects.filter(order__user=user).values_list('goodsid', flat=True).distinct()

    # 准备事务数据
    transactions = prepare_transactions(user)
    # 挖掘频繁项集
    frequent_itemsets = find_frequent_itemsets(transactions)
    # 筛选规则
    rules = filter_rules(frequent_itemsets)

    # 根据点击记录推荐商品
    click_recommendations = recommend_items(user_clicks, rules)
    # 根据购物车商品推荐商品
    cart_recommendations = recommend_items(user_cart_items, rules)
    # 根据订单商品推荐商品
    order_recommendations = recommend_items(user_order_items, rules)

    # 合并推荐结果，并去重
    all_recommendations = list(set(click_recommendations + cart_recommendations + order_recommendations))
    # 获取推荐商品对象
    recommended_products = get_recommended_products(all_recommendations, request)
    return recommended_products