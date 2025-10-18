# test_import.py
import os
import django
import sys
import random
import pandas as pd

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Mybigwork.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

django.setup()

from app01.models import Product


def import_data():
    file_path = r"E:\Desktop\trousers.xlsx"  # 你的路径已经正确！

    # 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"❌ 错误：文件不存在 - {file_path}")
        return

    print(f"✅ 找到文件: {file_path}")

    try:
        # 读取Excel文件
        df = pd.read_excel(file_path)
        print(f"✅ 成功读取Excel，共有 {len(df)} 行数据")

        print("📊 Excel文件列名:", df.columns.tolist())
        print("📋 前3行数据:")
        print(df.head(3))

        products_created = 0
        for index, row in df.iterrows():
            print(f"正在处理第 {index + 1} 行...")

            # 检查必需的字段是否存在
            required_fields = ['type', 'price', 'sale_volume', 'introduce', 'image']
            for field in required_fields:
                if field not in df.columns:
                    print(f"❌ 错误：缺少必需的列 '{field}'")
                    return

            # 创建商品
            product = Product.objects.create(
                type=row['type'],
                price=row['price'],
                sale_volume=row['sale_volume'],
                introduce=row['introduce'],
                image=f"images/{row['image']}",
                inventory=random.randint(1, 1000) * 10
            )
            products_created += 1
            print(f"✅ 已创建商品: {product.type} (ID: {product.id})")

        print(f'🎉 成功导入 {products_created} 条商品数据')

    except Exception as e:
        print(f'❌ 导入失败: {str(e)}')
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("🚀 开始导入数据...")
    import_data()
    print("🏁 导入过程结束")