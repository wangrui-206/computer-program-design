from django.db import models
from flask import Flask
from django.core.validators import MinValueValidator
import math
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Product(models.Model):
    """商品表"""
    type_choices = (
        (1, '外套'),
        (2, '裙装'),
        (3, '上衣'),
        (4, '其他'),
        (5, '裤装')
    )
    type = models.IntegerField(verbose_name='服装类型', choices=type_choices, default=1)
    price = models.DecimalField(verbose_name='价格', max_digits=10, decimal_places=2, default=99)
    sale_volume = models.IntegerField(verbose_name='销量', default=0)
    introduce = models.CharField(verbose_name='文字介绍', max_length=64, default='')
    image = models.ImageField(verbose_name='图片', upload_to='images/', default='default')
    inventory = models.IntegerField(verbose_name='库存', default=0)
    is_delete = models.BooleanField(verbose_name="是否被删除", default=False)

    def get_by_id(product_id):
        return Product.objects.get(id=product_id)

    def get_total_sales(self):
        return Product.objects.aggregate(total_sales=models.Sum('sale_volume'))['total_sales'] or 0

    @staticmethod
    def get_type_sales(product_type):
        # 计算同类型商品的总销量
        return Product.objects.filter(type=product_type).aggregate(total=models.Sum('sale_volume'))['total'] or 0

    def get_sales_percentage(self):
        total_sales = self.get_total_sales()
        type_sales = self.get_type_sales(self.type)
        return {
            'total_percentage': round((self.sale_volume / total_sales * 100), 2) if total_sales else 0,
            'type_percentage': round((self.sale_volume / type_sales * 100), 2) if type_sales else 0
        }


class Admin(models.Model):
    name = models.CharField(max_length=64, default='', verbose_name="用户名")
    account_number = models.CharField(max_length=11, primary_key=True, verbose_name="账号")
    password = models.CharField(max_length=128, verbose_name="密码")  # 密码使用md5加密后再进行存储
    is_staff = models.BooleanField(default=True)  # 管理员默认有访问权限
    image = models.ImageField(verbose_name='头像', upload_to='images/images_users/', default='images_users/default')


class User(models.Model):
    name = models.CharField(max_length=64, verbose_name="昵称", blank=True)
    account_number = models.CharField(max_length=11, primary_key=True, verbose_name="账号")
    password = models.CharField(max_length=128, verbose_name="密码")
    staus_choices = (
        (0, '正常'),
        (1, '封号')
    )
    status = models.IntegerField(choices=staus_choices, default=0)
    is_staff = models.BooleanField(default=False)  # 用户默认没有权限
    image = models.ImageField(verbose_name='图片', upload_to='images/images_users/', default='images_users/default')

    def save(self, *args, **kwargs):
        if not self.name:  # 如果没有输入昵称
            self.nickname = self.account_number  # 默认昵称为手机号
        super(User, self).save(*args, **kwargs)  # 调用父类的save方法

    @property
    def is_authenticated(self):
        return True


class CartItem(models.Model):
    goodsid = models.ForeignKey(Product, on_delete=models.CASCADE)
    count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    isdelete = models.BooleanField(default=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def getGoods(self):
        try:
            return self.goodsid
        except Product.DoesNotExist:
            return None

    def getTotalPrice(self):
        if self.goodsid:
            return math.ceil(self.count * self.goodsid.price)
        return 0


class Comment(models.Model):
    RATING_CHOICES = (
        (1, '1 星'),
        (2, '2 星'),
        (3, '3 星'),
        (4, '4 星'),
        (5, '5 星'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    content = models.TextField()
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name='评分', default=5)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'Comment by {self.user.id} on {self.product.id} ({self.get_rating_display()})'


class CommentImage(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='images/comment_images/', max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Image for comment {self.comment.id}'


class Address(models.Model):
    aname = models.CharField(max_length=30)
    aphone = models.CharField(max_length=11)
    addr = models.CharField(max_length=100)
    isdefault = models.BooleanField(default=False)
    userinfo = models.ForeignKey(User, on_delete=models.CASCADE)


class Order(models.Model):
    out_trade_num = models.UUIDField()
    order_num = models.CharField(max_length=50)
    trade_no = models.CharField(max_length=120, default='')
    status = models.CharField(max_length=20, default=u'待支付')
    payway = models.CharField(max_length=20, default='alipay')
    address = models.ForeignKey(Address, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)


class OrderItem(models.Model):
    goodsid = models.ForeignKey(Product, on_delete=models.CASCADE)
    count = models.PositiveIntegerField()
    order = models.ForeignKey(Order, on_delete=models.CASCADE)

    def getGoods(self):
        try:
            return self.goodsid
        except Product.DoesNotExist:
            return None

    def getTotalPrice(self):
        if self.goodsid:
            return math.ceil(self.count * self.goodsid.price)
        return 0


class User_punish(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    admin = models.ForeignKey(Admin, on_delete=models.CASCADE)
    time = models.DateTimeField(default=timezone.now)
    formal_staus_choices = (
        (0, '正常'),
        (1, '封号')
    )
    formal_status = models.IntegerField(choices=formal_staus_choices, default=0)
    new_status_choice = (
        (0, '正常'),
        (1, '封号')
    )
    new_status = models.IntegerField(choices=formal_staus_choices, default=1)


class Product_manage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    admin = models.ForeignKey(Admin, on_delete=models.PROTECT)
    time = models.DateTimeField(default=timezone.now)
    manage_choice = (
        (0, '上架'),
        (1, '下架'),
        (2, '操作'),
    )
    manage = models.IntegerField(choices=manage_choice, default=0)


class ProductClick(models.Model):
    """商品点击记录表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="用户")
    goodsid = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="商品")
    click_times = models.IntegerField(verbose_name="点击次数", default=0)
    time = models.DateTimeField(verbose_name="点击时间", auto_now_add=True)