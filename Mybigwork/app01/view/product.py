import os

from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.shortcuts import render, redirect, get_object_or_404
from Mybigwork import settings
from app01.models import Product, Product_manage, Admin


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
        data_list["is_delete"] = False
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


from app01.utils.delete_image import deletefromcloud, upload_to_cos, upload_to_local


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
                # image_path = 'images_/' + str(time.time())
                default_image_path = 'default'
                if image_path != default_image_path:
                    deletefromcloud(image_path)
                response, new_image_name = upload_to_local(image_file, image_path)
                # if response['ETag']:
                new_date.image = new_image_name  # 更新 new_date 实例的 image 字段
                if_image = 1
                new_date.save()  # 确保更改被保存到数据库
                # 商品管理创建新的列表
                admin = get_object_or_404(Admin, account_number=request.session['info']['account_number'])
                Product_manage.objects.create(product=new_date, admin=admin, manage=2)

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
    # 商品管理创建新的列表
    admin = get_object_or_404(Admin, account_number=request.session['info']['account_number'])
    Product_manage.objects.create(product=new_date, admin=admin, manage=1)
    # image_path = new_date.image
    # default_image_path = 'default'
    # if image_path != default_image_path:
    #     deletefromcloud(image_path)
    Product.objects.filter(id=product_id).update(is_delete=True)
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
                    response, new_image_name = upload_to_local(image_file, image_path)
                    # if response['ETag']:
                    # 将图片URL赋值给 new_date 实例的 image 字段
                    new_date.image = new_image_name
                    new_date.save()  # 保存到数据库

            # 如果没有文件上传，或者文件上传成功，保存表单数据
            form.save()
            # 商品管理创建新的列表
            admin = get_object_or_404(Admin, account_number=request.session['info']['account_number'])
            product = Product.objects.latest('id')
            Product_manage.objects.create(product=product, admin=admin, manage=0)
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
from django.shortcuts import render
from app01.utils.pie_chart import generate_type_pie_chart, generate_total_pie_chart, get_sales_ranking_percentage, \
    generate_sales_bar_chart
import json
from app01.utils.merge_recommend import combined_recommendations_byuser, combined_recommendations

def product_data_analysis(request, product_id):
    # return
    # 获取商品评论词云图
    image_base64 = generate_wordcloud(product_id)
    wordcloud_context = {'wordcloud_image': image_base64} if image_base64 else {'no_comments': True}

    # 获取商品销量图表和统计数据
    product = Product.get_by_id(product_id)
    sales_percentage = product.get_sales_percentage()
    ranking_percentage = get_sales_ranking_percentage(product)
    type_pie_chart = generate_type_pie_chart(product)
    total_pie_chart = generate_total_pie_chart(product)
    # sales_bar_chart = generate_sales_bar_chart(product)

    # 获取推荐商品列表的ID
    recommended_products_response = combined_recommendations(request, product.id, number=8)

    # 由于 recommend_products 返回 JsonResponse，直接访问 .content 获取 JSON 字符串
    recommended_products_json = recommended_products_response.content
    recommended_products_data = json.loads(recommended_products_json)
    # recommended_products_id = recommended_products_data.get('recommended_products', [])
    recommended_products_id = recommended_products_data
    print('recommended_products_id', recommended_products_id)
    # recommended_products_id = int(recommended_products_response.data)

    # 根据ID列表获取推荐商品对象列表
    recommended_products = Product.objects.filter(id__in=recommended_products_id)

    sales_context = {
        'product': product,
        'sales_percentage': sales_percentage,
        'ranking_percentage': ranking_percentage,
        'type_pie_chart': type_pie_chart,
        'total_pie_chart': total_pie_chart,
        # 'sales_bar_chart': sales_bar_chart,
        'recommended_products': recommended_products
    }

    # 合并上下文
    context = {**wordcloud_context, **sales_context}

    return render(request, 'product/product_data_analysis.html', context)


from django.core.serializers import serialize


def product_manage(request, account_number):
    data_list = {}
    search_data = request.GET.get('q', "")
    if search_data:
        data_list["product__id__contains"] = search_data
    admin = get_object_or_404(Admin, account_number=account_number)
    data_list["admin"] = admin
    queryset = Product_manage.objects.filter(**data_list).order_by('-time')
    page_object = Pagination(request, queryset, page_size=10)
    page_queryset = page_object.page_queryset
    page_string = page_object.html()
    # 将 queryset 序列化为 JSON 格式
    product_json = serialize('json', queryset, fields=('user', 'new_status'))
    # form = LoginForm()
    contend = {
        "queryset": page_queryset,
        "page_string": page_string,
        "users_json": product_json,
        "search_data": search_data,
        # "form": form,
    }
    return render(request, 'admin/product_manage.html', contend)


def product_recoment_text(request):
    """
    测试一下基于评论的推荐算法
    """
    product_id = 5
    return HttpResponse(recommend_products(request, product_id, number=5))
