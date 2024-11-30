from tkinter import image_types
from .models import Product
from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import get_object_or_404, render,redirect
# Create your views here.

from app01.models import Product


def home_page(request):
    # Product.objects.create(type=5, price=35)
    # return render(request,'home_page.html')
    products = Product.objects.order_by('-id')[:8]  # 获取最后6个商品
    return render(request, 'home/home_page.html', {'products': products})


def home_products(request):
    products = Product.objects.all()  # 获取所有商品
    return render(request, 'home/home_products.html', {'products': products})


def product_detail(request, pk):
    # 通过主键(pk)获取产品实例，如果不存在则返回404错误
    product = get_object_or_404(Product, pk=pk)

    # 将产品实例传递给模板
    return render(request, 'home/product_detail.html', {'product': product})


def logout(request):
    request.session.clear()
    return redirect('/home/page')