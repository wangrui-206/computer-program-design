from django.db import models
from apyori import apriori
from itertools import groupby
from django.http import HttpRequest
from app01.models import *

# 数据准备
def prepare_transactions():
    transactions = OrderItem.objects.values_list('order__id', 'goodsid__id')
    transactions = list(transactions)
    transactions.sort(key=lambda x: x[0])  # 确保订单按ID排序
    transactions_grouped = groupby(transactions, key=lambda x: x[0])
    transactions = [[str(goodsid) for goodsid in trans] for orderid, trans in transactions_grouped]
    return transactions

# 频繁项集挖掘
def find_frequent_itemsets(transactions):
    results = list(apriori(transactions, min_support=0.01, min_confidence=0.5, min_lift=1.2, min_length=2))
    return results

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
def recommend_items(cart_items, rules):
    recommended = []
    cart_item_ids = {str(item.goodsid_id) for item in cart_items}
    for rule in rules:
        antecedents = {str(ant) for ant in rule.items_base}
        if antecedents.issubset(cart_item_ids):
            consequents = {str(con) for con in rule.items_add}
            recommended.extend(consequents - cart_item_ids)
    return recommended

# 获取推荐商品
def get_recommended_products(recommendation_ids, request):
    recommended_products = Product.objects.filter(id__in=recommendation_ids)
    return recommended_products