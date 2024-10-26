from tkinter import image_types

from django.http import HttpResponse
from django.shortcuts import render

# Create your views here.

from app01.models import Product

def home_page(request):
    # Product.objects.create(type=1,price=25,image_path='static/img/coat/coat2.jpg')
    # Product.objects.create(type=1,price=35,image_path='static/img/coat/coat3.jpg')
    # Product.objects.create(type=1,price=45,image_path='static/img/coat/coat4.jpg')
    # Product.objects.create(type=1,price=55,image_path='static/img/coat/coat5.jpg')
    # Product.objects.create(type=1,price=25,image_path='static/img/coat/coat6.jpg')
    # Product.objects.create(type=1,price=35,image_path='static/img/coat/coat7.jpg')
    # Product.objects.create(type=2, price=35, image_path='static/img/dress/dress1.jpg')
    # for i in range(1,28):
    #     data='static/img/coat/coat{}.jpg'.format(i)
    #     Product.objects.create(type=3, price=35, image_path=data)
    # for i in range(1,6):
    #     data='static/img/other/other{}.jpg'.format(i)
    #     Product.objects.create(type=4, price=35, image_path=data)
    Product.objects.create(type=5, price=35, image_path='static/img/trousers/trousers1.jpg')


    return render(request,'home_page.html')