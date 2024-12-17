import os
import django

# 设置环境变量，指向您的Django项目设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Mybigwork.settings')

# 初始化Django
django.setup()



import pandas as pd
from app01.models import Product,Comment,User


# 读取Excel文件
# file_path = "E:\\Desktop\\爬取的数据.csv"
# df = pd.read_csv(file_path)

# # 假设销售件数数据在名为'Sales'的列中
# type="type"
# price="price"
# sale_volume="sale_volume"
# introduce="introduce"
# image="image"

# # 遍历DataFrame中的每一行
# for index, row in df.iterrows():
#     # 根据您的模型字段创建一个新实例
#     my_model_instance = Product(
#         type=row['type'],  # 替换为Excel中的列名和模型字段名
#         price=row['price'],  # 替换为Excel中的列名和模型字段名
#         sale_volume=row['sale_volume'],  # 替换为Excel中的列名和模型字段名
#         introduce=row['introduce'],  # 替换为Excel中的列名和模型字段名
#         image=row['image'],  # 替换为Excel中的列名和模型字段名
#         # ... 添加更多字段
#     )
#     # 保存实例到数据库
#     my_model_instance.save()
#
# user=User.objects.get(account_number="18663775326")
# product=Product.objects.get(id="4")
# for index, row in df.iterrows():
#     # 根据您的模型字段创建一个新实例
#     my_model_instance = Comment(
#         user=user,  # 替换为Excel中的列名和模型字段名
#         product=product,  # 替换为Excel中的列名和模型字段名
#         content=row['内容'],  # 替换为Excel中的列名和模型字段名
#         rating=row['评分'],  # 替换为Excel中的列名和模型字段名
#         # ... 添加更多字段
#     )
#     # 保存实例到数据库
#     my_model_instance.save()
#
#
# print("数据上传完成。")


def my_shangchuan(my_product_id):
    # 读取Excel文件
    file_path = "E:\\Desktop\\爬取的数据.csv"
    df = pd.read_csv(file_path)

    user = User.objects.get(account_number="18663775326")
    product = Product.objects.get(id=my_product_id)
    for index, row in df.iterrows():
        # 根据您的模型字段创建一个新实例
        my_model_instance = Comment(
            user=user,  # 替换为Excel中的列名和模型字段名
            product=product,  # 替换为Excel中的列名和模型字段名
            content=row['内容'],  # 替换为Excel中的列名和模型字段名
            rating=row['评分'],  # 替换为Excel中的列名和模型字段名
            # ... 添加更多字段
        )
        # 保存实例到数据库
        my_model_instance.save()

    print("数据上传完成。")


from app01.utils.pachong_comment import my_pachong

if __name__ == '__main__':

    # 读取Excel文件
    df = pd.read_excel(r"E:\专业课程设计评论爬取的id搜寻.xlsx",dtype={'jd_id': str,"id":str})

    # 遍历DataFrame的每一行
    for index, row in df.iterrows():
        try:
            # 对jd_id应用第一个函数
            df.loc[index, 'jd_id'] = my_pachong(row['jd_id'])
            print(row['jd_id'])
            # 对id应用第二个函数
            df.loc[index, 'id'] = my_shangchuan(row['id'])
        except Exception as e:
            print(f"Error processing row {index}: {e}")
