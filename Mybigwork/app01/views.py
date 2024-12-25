from .utils.merge_recommend import combined_recommendations_byuser, combined_recommendations
from .utils.pagination import Pagination
from django.shortcuts import render, redirect, get_object_or_404
from app01.models import CartItem, Comment, CommentImage, Product, User
import json
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.models import AnonymousUser
from django.views import View
import jsonpickle
from app01.utils.product_recommendation import recommend_products
from app01.utils.apriori_recommend_products import *


# 主页
def home_page(request):
    # Product.objects.create(type=5, price=35)
    # return render(request,'home_page.html')
    products = Product.objects.order_by('id')[:8]
    # 获取当前登录用户的ID，这里假设request.user.id是当前登录用户的ID
    user = request.user
    if user is not None:
        target_user_id = request.user.pk
    else:
        target_user_id = None

    # 如果有登录用户，获取推荐商品
    if target_user_id is not None:
        user = request.user
        # 调用 combined_recommendations_byuser 函数并获取 JsonResponse 对象
        response = combined_recommendations_byuser(request, number=20)
        # 从 JsonResponse 对象中获取 JSON 字符串
        recommended_ids_json = response.content.decode('utf-8')
        # 将 JSON 字符串解析为 Python 对象（通常是字典或列表）
        recommended_ids = json.loads(recommended_ids_json)
        print(recommended_ids)
        if recommended_ids:
            recommended_products = get_recommended_products(recommended_ids, request)[:8]
        else:
            recommended_products = Product.objects.order_by('-sale_volume')[:8]
    else:
        recommended_products = Product.objects.order_by('-sale_volume')[:8]
    contend = {
        'products': products,
        'recommended_products': recommended_products
    }
    info = request.session.get('info', {})
    if info.get('is_staff') == 0:
        account_number = request.session['info']['account_number']
        user = User.objects.get(account_number=account_number)
        contend = {
            'products': products,
            'recommended_products': recommended_products,
            'status': user.status
        }
        print("status", user.status)
    return render(request, 'home/home_page.html', contend)


# 商品展示页
def home_products(request):
    # 获取筛选参数
    product_type_str = request.GET.get('type', None)
    sort = request.GET.get('sort', None)
    search_data = request.GET.get('q', "")

    # 初始化查询集
    number = Product.objects.count()
    # recommended_ids = combined_recommendations_byuser(request, number=number)
    queryset = Product.objects.filter(is_delete=False)

    # 根据搜索参数过滤查询集
    if search_data:
        queryset = queryset.filter(introduce__contains=search_data)

    # 尝试将product_type_str转换为整数，如果失败则保持为None
    product_type = int(product_type_str) if product_type_str and product_type_str.isdigit() else None

    # 根据筛选参数过滤查询集
    if product_type is not None:
        queryset = queryset.filter(type=product_type)

    # 排序逻辑
    if sort:
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'sale_asc':
            queryset = queryset.order_by('sale_volume')
        elif sort == 'sale_desc':
            queryset = queryset.order_by('-sale_volume')

    # 分页
    pagination = Pagination(request, queryset=queryset, page_size=20, page_param='page', plus=5)

    # 渲染模板
    return render(request, 'home/home_products.html', {
        'page_obj': pagination.page_queryset,
        'pagination_html': pagination.html(),
        'product_type': product_type,
        'search_data': search_data,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    # 检查用户是否已登录
    if request.user.is_authenticated:
        # 获取或创建ProductClick记录
        product_click, created = ProductClick.objects.get_or_create(
            user=request.user,
            goodsid=product,
            defaults={'click_times': 0, 'time': timezone.now()}
        )

        # 更新点击次数和时间
        product_click.click_times += 1
        product_click.time = timezone.now()
        product_click.save()
    comments = Comment.objects.filter(product=product).order_by('-created_at')
    # 分页
    pagination = Pagination(request, queryset=comments, page_size=5, page_param='page', plus=5)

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

    return render(request, 'home/product_detail.html', {
        'product': product,
        'comments': comments,
        'page_obj': pagination.page_queryset,
        'pagination_html': pagination.html(),
        'recommended_products': recommended_products
    })


def logout(request):
    request.session.clear()
    return redirect('/home/page/')


# 购物车
def cart(request):
    if isinstance(request.user, AnonymousUser):
        return HttpResponseRedirect(reverse('user_login'))
    user = request.user
    cart_items = CartItem.objects.filter(user=user, isdelete=False)
    total_price = sum(item.getTotalPrice() for item in cart_items)
    return render(request, 'home/cart.html', {'cart_items': cart_items, 'total_price': total_price})


def add_to_cart(request, product_id):
    if isinstance(request.user, AnonymousUser):
        return HttpResponseRedirect(reverse('user_login'))
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('count', 1))
    user = request.user
    try:
        cart_item = CartItem.objects.get(goodsid=product, user=user, isdelete=False)
        cart_item.count += quantity
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(goodsid=product, count=quantity, user=user)
    return JsonResponse({'status': 'success', 'count': cart_item.count})


def remove_from_cart(request, product_id):
    if isinstance(request.user, AnonymousUser):
        return HttpResponseRedirect(reverse('user_login'))
    product = get_object_or_404(Product, id=product_id)
    user = request.user
    try:
        cart_item = CartItem.objects.get(goodsid=product, user=user, isdelete=False)
    except CartItem.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Item not found in cart'}, status=404)
    cart_item.delete()  # 直接删除购物车项
    cart_items_count = CartItem.objects.filter(user=user, isdelete=False).count()
    # 返回删除商品的信息和购物车商品数量
    return JsonResponse({
        'status': 'success',
        'cart_items_count': cart_items_count,
        'deleted_product_id': product_id
    })


@csrf_exempt
def calculate_total_price(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            selected_items = data.get('selected_items', [])
            if not selected_items:  # 检查列表是否为空
                return JsonResponse({'status': 'error', 'message': '没有选择任何商品。'}, status=400)

            user = request.user
            cart_items = CartItem.objects.filter(user=user, goodsid__in=selected_items, isdelete=False)
            if not cart_items.exists():  # 检查是否有对应的购物车项
                return JsonResponse({'status': 'error', 'message': '购物车中没有找到对应的商品。'}, status=400)

            total_price = sum(item.getTotalPrice() for item in cart_items)
            return JsonResponse({'status': 'success', 'total_price': total_price})
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'JSON 解析错误。'}, status=400)
        except ObjectDoesNotExist:
            return JsonResponse({'status': 'error', 'message': '商品不存在。'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@csrf_exempt
@require_POST
def update_cart_item_count(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            product_id = data.get('product_id')
            count = data.get('count')
            product = get_object_or_404(Product, id=product_id)
            cart_item = CartItem.objects.get(goodsid=product, user=request.user, isdelete=False)

            if count <= 0:
                # 如果数量小于等于0，则删除购物车项
                cart_item.delete()
                return JsonResponse({'status': 'deleted'})
            else:
                # 否则更新数量
                cart_item.count = count
                cart_item.save()
                return JsonResponse({'status': 'success'})

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'JSON 解析错误。'}, status=400)
        except ObjectDoesNotExist:
            return JsonResponse({'status': 'error', 'message': '商品不存在或购物车中没有该商品。'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
