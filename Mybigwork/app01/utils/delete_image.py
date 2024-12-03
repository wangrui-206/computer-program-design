from qcloud_cos import CosConfig, CosS3Client
from django.conf import settings
from django.core.files.storage import default_storage


def deletefromcloud(filekey):
    """
    实现云服务器图片删除
    """
    # 腾讯云COS配置
    secret_id = 'AKIDc8TtFUJ9mGwUxWOEuVxqgXegaInGGD23'  # 替换为您的SecretId
    secret_key = '0pV2Uq140nPs9E8qNlxqX0HLDtNlvufE'  # 替换为您的SecretKey
    region = 'ap-beijing'  # 替换为您的存储桶所在地域
    bucket = 'images-1332012864'  # 替换为您的存储桶名称
    folder = 'images/'  # 替换为您在存储桶中存放图片的文件夹

    config = CosConfig(Region=region, SecretId=secret_id, SecretKey=secret_key)
    client = CosS3Client(config)

    # 图片存储在存储桶的image文件夹下，因此需要拼接完整的文件路径
    full_filekey = f'{folder}{filekey}.jpg'
    print(full_filekey)

    # 执行删除操作
    client.delete_object(
        Bucket=bucket,
        Key=full_filekey
    )


def upload_to_cos(file_obj,image_path):
    # 腾讯云COS配置
    secret_id = 'AKIDc8TtFUJ9mGwUxWOEuVxqgXegaInGGD23'  # 替换为您的SecretId
    secret_key = '0pV2Uq140nPs9E8qNlxqX0HLDtNlvufE'  # 替换为您的SecretKey
    region = 'ap-beijing'  # 替换为您的存储桶所在地域
    bucket = 'images-1332012864'  # 替换为您的存储桶名称
    folder = 'images/'  # 替换为您在存储桶中存放图片的文件夹

    config = CosConfig(Region=region, SecretId=secret_id, SecretKey=secret_key)
    client = CosS3Client(config)

    # 拼接完整的文件路径
    file_name = default_storage.get_available_name(image_path)
    print(file_name)

    full_target_path = f'{folder}{file_name}.jpg'
    print(full_target_path)

    # 执行上传操作
    response = client.put_object(
        Bucket=bucket,
        Body=file_obj,
        Key=full_target_path,
        StorageClass='default'
    )

    # 返回上传结果
    return response,file_name
