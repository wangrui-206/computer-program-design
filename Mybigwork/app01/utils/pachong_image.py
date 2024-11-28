import pandas as pd
import requests

# 读取Excel文件
df = pd.read_excel(r"E:\1688-产品——外套.xlsx")

# 图片保存的文件夹路径
save_folder = r"E:\images\images_coat"

# 遍历每一行的URL
for index, row in df.iterrows():
    # 图片的URL
    image_url = row['图片链接']

    # 图片的文件名
    image_name = f'coat{index + 1}.jpg'

    # 尝试下载图片
    try:

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
        }
        response = requests.get(image_url, headers=headers)

        # response = requests.get(image_url)
        response.raise_for_status()  # 确保请求成功

        # 图片保存路径
        image_path = save_folder + image_name

        # 保存图片
        with open(image_path, 'wb') as f:
            f.write(response.content)

        # 在第J列写入图片文件名
        df.at[index, '图片'] = image_name

    except requests.RequestException as e:
        print(f"无法下载图片：{image_url}，错误：{e}")
        df.at[index, '图片'] = '下载失败'

# 保存修改后的Excel文件
df.to_excel('updated_file.xlsx', index=False)
