import base64
from io import BytesIO
from app01.models import *
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties


def get_sales_ranking_percentage(product):
    total_products = Product.objects.count()
    type_products = Product.objects.filter(type=product.type).count()
    products_sold_more_than_current = Product.objects.filter(sale_volume__gt=product.sale_volume).count()
    type_products_sold_more_than_current = Product.objects.filter(type=product.type,
                                                                  sale_volume__gt=product.sale_volume).count()
    return {
        'total_ranking_percentage': round(
            (products_sold_more_than_current / total_products * 100) if total_products else 0, 2),
        'type_ranking_percentage': round(
            (type_products_sold_more_than_current / type_products * 100) if type_products else 0, 2)
    }


# 字体文件路径
font_file = '经典标宋简.ttf'
# 创建字体属性对象
custom_font = FontProperties(fname=font_file)


def generate_type_pie_chart(product):
    # 创建饼图：商品占同类型销量
    type_sales = product.get_type_sales(product.type)
    other_type_sales = type_sales - product.sale_volume if type_sales else 0

    labels = '当前商品销量', '同类型其他商品销量'
    sizes = [product.sale_volume, other_type_sales]
    colors = ['#ff9999', '#66b3ff']
    explode = (0.1, 0)  # 突出当前商品销量

    # 设置自定义字体
    plt.rcParams['font.family'] = custom_font.get_name()

    # 绘制饼图
    fig1, ax1 = plt.subplots()
    ax1.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
            shadow=True, startangle=90, textprops={'fontproperties': custom_font})
    ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax1.set_title('商品占同类型销量比例', fontproperties=custom_font, pad=20)
    # 调整子图周围的空间，以便在饼图下方添加标题
    plt.subplots_adjust(bottom=0.15)  # 根据需要调整bottom值以增加空隙

    # 转换为base64
    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')  # 使用bbox_inches='tight'确保标题和图例都被保存
    img.seek(0)
    plt.close()
    pie_chart_base64 = base64.b64encode(img.getvalue()).decode()

    return pie_chart_base64


def generate_total_pie_chart(product):
    # 创建饼图：商品占总商品销量
    total_sales = product.get_total_sales()
    other_sales = total_sales - product.sale_volume if total_sales else 0

    labels = '当前商品销量', '总商品其他销量'
    sizes = [product.sale_volume, other_sales]
    colors = ['#99ff99', '#ffcc99']
    explode = (0.1, 0)  # 突出当前商品销量

    # 设置自定义字体
    plt.rcParams['font.family'] = custom_font.get_name()

    # 绘制饼图
    fig1, ax1 = plt.subplots()
    ax1.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
            shadow=True, startangle=90, textprops={'fontproperties': custom_font})
    ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax1.set_title('商品占总商品销量比例', fontproperties=custom_font, pad=20)
    # 调整子图周围的空间，以便在饼图下方添加标题
    plt.subplots_adjust(bottom=0.15)  # 根据需要调整bottom值以增加空隙

    # 转换为base64
    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')  # 使用bbox_inches='tight'确保标题和图例都被保存
    img.seek(0)
    plt.close()
    pie_chart_base64 = base64.b64encode(img.getvalue()).decode()

    return pie_chart_base64


from django.db.models import Sum, Count, F, Window, ExpressionWrapper
from django.db.models.functions import Rank
from django.db import models
from io import BytesIO
import base64
import matplotlib.pyplot as plt

def truncate_label(label, max_length=8):
    """截断过长的标签并添加省略号"""
    return (label[:max_length - 1] + '...') if len(label) > max_length else label


def get_surrounding_products(product):
    total_products = Product.objects.filter(type=product.type).count()
    products = Product.objects.filter(type=product.type).annotate(
        rank=Window(
            expression=Rank(),
            order_by=F('sale_volume').desc(),
            partition_by=models.F('type')  # 如果需要按类型分区，请添加此行
        )
    ).order_by('rank')

    current_rank = products.get(id=product.id).rank
    surrounding_products = products.filter(
        rank__range=(max(current_rank - 5, 1), min(current_rank + 5, total_products))
    )

    surrounding_sales = [{'name': p.introduce, 'sales': p.sale_volume} for p in surrounding_products]
    return surrounding_sales

def generate_sales_bar_chart(product):
    try:
        surrounding_products = get_surrounding_products(product)
    except Exception as e:
        print(f"Error getting surrounding products: {e}")
        return None

    if not any(p['name'] == product.introduce for p in surrounding_products):
        surrounding_products.append({'name': product.introduce, 'sales': product.sale_volume})

    fig, ax = plt.subplots(figsize=(10, 6))
    names = [truncate_label(p['name']) for p in surrounding_products]
    sales = [p['sales'] for p in surrounding_products]
    ax.bar(names, sales, color='skyblue')
    ax.set_ylabel('销量', fontproperties=custom_font)
    ax.set_title('本商品及其同类型商品的销量对比', fontproperties=custom_font)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha="right", fontproperties=custom_font)

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight', dpi=300)
    img.seek(0)
    plt.close()
    return base64.b64encode(img.getvalue()).decode('utf-8')