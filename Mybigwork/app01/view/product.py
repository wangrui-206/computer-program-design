import os

from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect

from Mybigwork import settings
from app01.models import Product


class ProductModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price', 'sale_volume', 'introduce', 'inventory', 'image']

    def __init__(self, *args, **kwargs):
        super(ProductModelForm, self).__init__(*args, **kwargs)


from app01.view.admin import LoginForm
from app01.models import Admin
from app01.utils.pagination import Pagination


def product_list(request):
    if request.method == "GET":

        data_list = {}
        search_data = request.GET.get('q', "")
        if search_data:
            data_list["introduce__contains"] = search_data
        queryset = Product.objects.filter(**data_list)
        page_object = Pagination(request, queryset, page_size=10)
        page_queryset = page_object.page_queryset

        page_string = page_object.html()
        # form = LoginForm()
        contend = {
            "queryset": page_queryset,
            "search_data": search_data,
            "page_string": page_string,
            # "form": form,
        }

        return render(request, 'product/product_list.html', contend)

    else:
        obj = LoginForm(request.POST)
        if obj.is_valid():
            account_number = obj.cleaned_data['account_number']
            password = obj.cleaned_data['password']
            namefilter = Admin.objects.filter(account_number=account_number, password=password).first()
            if namefilter:
                request.session['info'] = {
                    'account_number': namefilter.account_number,
                }  # 更新cookie
                return redirect('/product/list')


class ProductUpdateModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price', 'sale_volume', 'introduce', 'inventory', 'image']

    def __init__(self, *args, **kwargs):
        super(ProductUpdateModelForm, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})


from app01.utils.delete_image import deletefromcloud, upload_to_cos


def product_update(request, product_id):
    new_date = Product.objects.filter(id=product_id).first()
    if request.method == 'GET':
        form = ProductUpdateModelForm(instance=new_date)
        return render(request, 'product/product_update.html', {'form': form})

    if request.method == 'POST':
        form = ProductUpdateModelForm(request.POST, request.FILES, instance=new_date)
        if_image = 0
        if 'image' in request.FILES:
            image_file = request.FILES['image']
            if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif']:
                image_path = new_date.image
                default_image_path = 'default'
                if image_path != default_image_path:
                    deletefromcloud(image_path)
                response, new_image_name = upload_to_cos(image_file, image_path)
                if response['ETag']:
                    new_date.image = new_image_name  # 更新 new_date 实例的 image 字段
                    if_image = 1
                    new_date.save()  # 确保更改被保存到数据库

        if form.is_valid():
            # 保存表单，包括更新后的 image 字段
            form.save()
            return redirect('/product/list')
        elif if_image == 0:
            # 如果表单无效，重新渲染表单，并包含错误信息
            return render(request, 'product/product_update.html', {'form': form})
        else:
            return redirect('/product/list')


def product_delete(request, product_id):
    new_date = Product.objects.filter(id=product_id).first()
    image_path = new_date.image
    default_image_path = 'default'
    if image_path != default_image_path:
        deletefromcloud(image_path)
    Product.objects.filter(id=product_id).delete()
    return redirect('/product/list')


import time


def product_add(request):
    if request.method == 'GET':
        form = ProductUpdateModelForm()
        return render(request, 'product/product_add.html', {'form': form})
    else:
        form = ProductUpdateModelForm(request.POST, request.FILES)
        if form.is_valid():
            # 保存表单数据到实例，但不提交到数据库
            new_date = form.save(commit=False)

            # 检查是否有文件上传
            if 'image' in request.FILES:
                image_file = request.FILES['image']
                # 检查文件类型
                if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif']:
                    image_path = 'new_product' + str(time.time())
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response['ETag']:
                        # 将图片URL赋值给 new_date 实例的 image 字段
                        new_date.image = new_image_name
                        new_date.save()  # 保存到数据库

            # 如果没有文件上传，或者文件上传成功，保存表单数据
            form.save()
            return redirect('/product/list')
        else:
            print(form.errors)
            return render(request, 'product/product_add.html', {'form': form})


def product_purchase(request):
    return render(request, 'product/product_purchase.html')


from app01.utils.product_recommendation import recommend_products


def product_recommend(request):
    id = 4
    products = recommend_products(request, id=id)
    return HttpResponse(products)


from app01.utils.comment_cloud import generate_wordcloud


def product_comments_wordcloud(request, product_id):
    image_base64 = generate_wordcloud(product_id)
    return render(request, 'product/product_comment_cloud.html', {'wordcloud_image': image_base64})
