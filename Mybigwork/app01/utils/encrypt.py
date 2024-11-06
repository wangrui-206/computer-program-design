import hashlib
from django.conf import settings

def md5(data):
    """
    实现md5加密
    :param data:原数据
    :return:加密数据
    """
    hasher = hashlib.md5(settings.SECRET_KEY.encode('utf-8')) # 用Django的字符串进行加盐
    hasher.update(data.encode('utf-8'))
    return hasher.hexdigest()