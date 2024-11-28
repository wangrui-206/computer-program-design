import os
import django

# 设置环境变量，指向您的Django项目设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Mybigwork.settings')

# 初始化Django
django.setup()



import pandas as pd
from app01.models import Product


# 读取Excel文件
file_path = r"E:\coat2.xlsx" # 请替换为您的Excel文件路径
df = pd.read_excel(file_path)

# 假设销售件数数据在名为'Sales'的列中
type="type"
price="price"
sale_volume="sale_volume"
introduce="introduce"
image="image"

# 遍历DataFrame中的每一行
for index, row in df.iterrows():
    # 根据您的模型字段创建一个新实例
    my_model_instance = Product(
        type=row['type'],  # 替换为Excel中的列名和模型字段名
        price=row['price'],  # 替换为Excel中的列名和模型字段名
        sale_volume=row['sale_volume'],  # 替换为Excel中的列名和模型字段名
        introduce=row['introduce'],  # 替换为Excel中的列名和模型字段名
        image=row['image'],  # 替换为Excel中的列名和模型字段名
        # ... 添加更多字段
    )
    # 保存实例到数据库
    my_model_instance.save()

print("数据上传完成。")
