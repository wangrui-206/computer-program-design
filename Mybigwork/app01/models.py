from django.db import models
from flask import Flask


class Product(models.Model):
    """商品表"""
    type_choices=(
        (1,'外套'),
        (2,'裙装'),
        (3,'上衣'),
        (4,'其他'),
        (5,'裤装')
    )
    type=models.IntegerField(verbose_name='服装类型',choices=type_choices,default=1)
    price=models.DecimalField(verbose_name='价格',max_digits=10,decimal_places=2,default=99)
    sale_volume=models.IntegerField(verbose_name='销量',default=0)
    # image_path = models.CharField(verbose_name='图片路径',max_length=255)  # 这里保存图片的路径，如 'images/your_image.jpg'
    # created_at = models.DateTimeField(auto_now_add=True,default=timezone.)
    introduce=models.CharField(verbose_name='文字介绍',max_length=64,default='')
    image=models.ImageField(verbose_name='图片',upload_to='images/',default='default')
    inventory=models.IntegerField(verbose_name='库存',default=0)


class Admin(models.Model):
    name=models.CharField(max_length=64,default='',verbose_name="用户名")
    account_number=models.CharField(max_length=11,primary_key=True,verbose_name="账号")
    password=models.CharField(max_length=128,verbose_name="密码") # 密码使用md5加密后再进行存储
    is_staff = models.BooleanField(default=True)  # 管理员默认有访问权限
    image=models.ImageField(verbose_name='头像',upload_to='images/images_users/',default='images_users/default.jpg')

class User(models.Model):
    name=models.CharField(max_length=64,verbose_name="昵称",blank=True)
    account_number=models.CharField(max_length=11,primary_key=True,verbose_name="账号")
    password=models.CharField(max_length=128,verbose_name="密码")
    staus_choices=(
        (0,'正常'),
        (1,'封号')
    )
    status=models.IntegerField(choices=staus_choices,default=0)
    is_staff = models.BooleanField(default=False)  # 用户默认没有权限

    def save(self, *args, **kwargs):
        if not self.name:  # 如果没有输入昵称
            self.nickname = self.account_number  # 默认昵称为手机号
        super(User, self).save(*args, **kwargs)  # 调用父类的save方法

