from django.http import HttpResponse
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from app01.models import *
from django.shortcuts import render, redirect
from django.contrib.staticfiles import finders
import base64
from io import BytesIO
from django.contrib.staticfiles import finders
from wordcloud import WordCloud
import matplotlib.pyplot as plt


def generate_wordcloud(product_id):
    # 获取指定商品的评论
    comments = Comment.objects.filter(product_id=product_id)
    if not comments:
        return None  # 如果没有评论，则返回None

    text = ' '.join(comment.content for comment in comments)

    # 读取停用词文件
    stopwords_path = finders.find('停用词.txt')
    with open(stopwords_path, 'r', encoding='utf-8') as file:
        stopwords = set(file.read().splitlines())

    # 字体
    font_file = '经典标宋简.ttf'

    # 生成词云
    wordcloud = WordCloud(width=1200, height=900, background_color='white', stopwords=stopwords,
                          font_path=font_file,margin=0).generate(text)

    # 将词云转换为图片
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    img = BytesIO()
    plt.savefig(img, format='png', dpi=300)  # 设置dpi参数
    img.seek(0)
    plt.close()

    # 将图片转换为base64编码
    image_base64 = base64.b64encode(img.getvalue()).decode()

    return image_base64

# def product_comments_wordcloud(request, product_id):
#     image_base64 = generate_wordcloud(product_id)
#     return render(request, 'wordcloud.html', {'wordcloud_image': image_base64})
