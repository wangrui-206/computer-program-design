# from qcloud_cos import CosConfig, CosS3Client
# from django.conf import settings
# from django.core.files.storage import default_storage
#
#
def deletefromcloud(filekey):
    return
#     """
#     实现云服务器图片删除
#     """
#     # 腾讯云COS配置
#     secret_id = 'AKIDc8TtFUJ9mGwUxWOEuVxqgXegaInGGD23'  # 替换为您的SecretId
#     secret_key = '0pV2Uq140nPs9E8qNlxqX0HLDtNlvufE'  # 替换为您的SecretKey
#     region = 'ap-beijing'  # 替换为您的存储桶所在地域
#     bucket = 'images-1332012864'  # 替换为您的存储桶名称
#     folder = 'images/'  # 替换为您在存储桶中存放图片的文件夹
#
#     config = CosConfig(Region=region, SecretId=secret_id, SecretKey=secret_key)
#     client = CosS3Client(config)
#
#     # 图片存储在存储桶的image文件夹下，因此需要拼接完整的文件路径
#     full_filekey = f'{folder}{filekey}.jpg'
#     print(full_filekey)
#
#     # 执行删除操作
#     client.delete_object(
#         Bucket=bucket,
#         Key=full_filekey
#     )
#
#
def upload_to_cos(file_obj,image_path):
    return
#     # 腾讯云COS配置
#     secret_id = 'AKIDc8TtFUJ9mGwUxWOEuVxqgXegaInGGD23'  # 替换为您的SecretId
#     secret_key = '0pV2Uq140nPs9E8qNlxqX0HLDtNlvufE'  # 替换为您的SecretKey
#     region = 'ap-beijing'  # 替换为您的存储桶所在地域
#     bucket = 'images-1332012864'  # 替换为您的存储桶名称
#     folder = 'images/'  # 替换为您在存储桶中存放图片的文件夹
#
#     config = CosConfig(Region=region, SecretId=secret_id, SecretKey=secret_key)
#     client = CosS3Client(config)
#
#     # 拼接完整的文件路径
#     file_name = default_storage.get_available_name(image_path)
#
#     full_target_path = f'{folder}{file_name}.jpg'
#
#     # 执行上传操作
#     response = client.put_object(
#         Bucket=bucket,
#         Body=file_obj,
#         Key=full_target_path,
#         StorageClass='default'
#     )
#
#     # 返回上传结果
#     return response,file_name
import os
from django.conf import settings


def delete_local_image(filekey):
    """
    实现本地图片删除
    filekey: 图片文件名（不需要路径，只需要文件名）
    """
    try:
        # 构建完整的本地文件路径
        # 假设图片存储在 media/images/ 目录下
        image_path = os.path.join(settings.MEDIA_ROOT, 'images', filekey)

        # 检查文件是否存在
        if os.path.exists(image_path):
            # 删除文件
            os.remove(image_path)
            print(f"成功删除本地图片: {image_path}")
            return True
        else:
            print(f"本地图片不存在: {image_path}")
            return False

    except Exception as e:
        print(f"删除本地图片时出错: {str(e)}")
        return False


# import os
from django.core.files.storage import default_storage
# from django.conf import settings


def upload_to_local(file_obj, image_path):
    """
    实现本地图片上传
    file_obj: 文件对象
    image_path: 图片相对路径
    """
    try:
        # 确保 images 目录存在
        images_dir = os.path.join(settings.MEDIA_ROOT, 'images')
        if not os.path.exists(images_dir):
            os.makedirs(images_dir)

        # 获取原始文件名和扩展名
        original_name = file_obj.name if hasattr(file_obj, 'name') else 'uploaded_file'

        # 如果 image_path 没有扩展名，使用原始文件的扩展名
        if '.' not in image_path:
            # 从原始文件名获取扩展名
            _, ext = os.path.splitext(original_name)
            if not ext:
                ext = '.jpg'  # 默认扩展名
            image_path += ext

        # 生成唯一的文件名
        file_name = default_storage.get_available_name(image_path)

        # 完整的本地文件路径
        full_local_path = os.path.join('images', file_name)
        full_target_path = f'{file_name}.jpg'

        # 保存文件到本地
        saved_path = default_storage.save(full_target_path, file_obj)
        print(saved_path)

        # 返回保存的文件路径
        return saved_path, file_name

    except Exception as e:
        print(f"上传本地图片时出错: {str(e)}")
        return None, None