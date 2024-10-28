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
    image_path = models.CharField(verbose_name='图片路径',max_length=255)  # 这里保存图片的路径，如 'images/your_image.jpg'
    # created_at = models.DateTimeField(auto_now_add=True,default=timezone.)
    introduce=models.CharField(verbose_name='文字介绍',max_length=64,default='')
    image=models.ImageField(verbose_name='图片',upload_to='images/',default='img1.jpg')


class DiffImg(models.Model):
    image_id=models.AutoField(primary_key=True,unique=True)
    image_name1=models.CharField(max_length=64,null=False)
    image_name2=models.CharField(max_length=64,null=False)
    image_data1=models.ImageField(upload_to='images',default='img1.jpg')
    image_data2=models.ImageField(upload_to='images',default='img2.jpg')



class Meta(models.Model):
    managed=False
    db_table='Product'




