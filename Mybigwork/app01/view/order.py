from django.shortcuts import render, get_object_or_404, redirect
from app01.models import *
from django.contrib.auth.models import AnonymousUser
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
import uuid
import datetime
from django.forms import ModelForm
import json
from django.utils import timezone
import uuid
from django.views.decorators.csrf import csrf_exempt
from app01.utils.delete_image import upload_to_cos
import time

# 假设有一个支付页面的视图
def payment_page(request, product_id):
    # 从URL查询参数中获取数量
    quantity = int(request.GET.get('quantity', 1))  # 确保quantity是整数
    # 获取当前用户
    user = request.user
    # 获取用户的默认地址
    try:
        addr = user.address_set.get(isdefault=True)
    except Address.DoesNotExist:
        # 处理 Address.DoesNotExist 异常
        addr = None
    product = Product.objects.get(id=product_id)
    total_price = product.price * quantity
    context = {'product': product, 'quantity': quantity, 'addr': addr, 'total_price': total_price}
    return render(request, 'home/payment_page.html', context)

@csrf_exempt
def Pay(request):
    if request.method == 'POST':
        # 获取请求参数
        aid = request.POST.get('address', -1)
        payway = request.POST.get('payway', '')
        items = request.POST.get('items', '{}')

        # 参数校验
        if aid == -1 or not payway or not items:
            return JsonResponse({'success': False, 'message': '参数错误'})

        try:
            aid = int(aid)
            addrObj = get_object_or_404(Address, id=aid)
        except ValueError:
            return JsonResponse({'success': False, 'message': '地址参数错误'})

        try:
            items = json.loads(items)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': '商品参数错误'})

        # 创建订单对象
        orderObj = Order.objects.create(
            out_trade_num=uuid.uuid4().hex,
            order_num=timezone.now().strftime('%Y%m%d%H%M%S'),
            payway=payway,
            address=addrObj,
            user=request.user,
            status='已支付'
        )

        # 创建订单项对象，并调整商品库存和销量
        for item in items:
            # 获取商品对象
            product = get_object_or_404(Product, id=item['goodsid'])

            # 检查库存是否足够
            if product.inventory < int(item['count']):
                return JsonResponse({'success': False, 'message': '商品库存不足'})

            # 创建订单项
            OrderItem.objects.create(order=orderObj, goodsid=product, count=item['count'])

            # 调整商品库存和销量
            product.inventory -= int(item['count'])
            product.sale_volume += int(item['count'])
            product.save()

        return JsonResponse({'success': True, 'order_id': orderObj.id})
    else:
        return JsonResponse({'success': False, 'message': '请求方法错误'})



# 从购物车页面支付
def toOrder(request):
    # 获取请求参数中的 cartitems
    cartitems_str = request.GET.get('cartitems', '')
    try:
        # 尝试将 cartitems 反序列化为 JSON
        cartitems = json.loads(cartitems_str)
    except json.JSONDecodeError:
        # 处理 JSON 解码错误
        cartitems = []
    # 获取当前用户
    user = request.user
    # 获取用户的默认地址
    try:
        addr = user.address_set.get(isdefault=True)
    except Address.DoesNotExist:
        # 处理 Address.DoesNotExist 异常
        addr = None
    # 获取选中商品列表
    cartitem_list = []
    for item_data in cartitems:
        try:
            # 尝试获取 CartItem 对象
            cartitem = CartItem.objects.get(user=user, goodsid=item_data['goodsid'], count=item_data['count'])
            cartitem_list.append(cartitem)
        except CartItem.DoesNotExist:
            # 处理 CartItem.DoesNotExist 异常
            pass
    # 计算总金额
    total_price = sum(item.getTotalPrice() for item in cartitem_list)
    # 渲染订单页面
    return render(request, 'home/order.html',
                  {'cartitem_list': cartitem_list, 'addr': addr, 'total_price': total_price})


@csrf_exempt
def toPay(request):
    if request.method == 'POST':
        # 获取请求参数
        aid = request.POST.get('address', -1)
        payway = request.POST.get('payway', '')
        cartitems = request.POST.get('cartitems', '{}')

        # 参数校验
        if aid == -1 or not payway:
            return JsonResponse({'success': False, 'message': '参数错误'})

        try:
            aid = int(aid)
            addrObj = get_object_or_404(Address, id=aid)
        except ValueError:
            return JsonResponse({'success': False, 'message': '地址参数错误'})

        try:
            cartitems = json.loads(cartitems)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': '商品参数错误'})

        # 创建订单对象
        orderObj = Order.objects.create(
            out_trade_num=uuid.uuid4().hex,
            order_num=timezone.now().strftime('%Y%m%d%H%M%S'),
            payway=payway,
            address=addrObj,
            user=request.user,
            status='已支付'
        )

        # 创建订单项对象，并调整商品库存和销量
        for ci in cartitems:
            # 获取商品对象
            product = get_object_or_404(Product, id=ci['goodsid'])
            cartitem = get_object_or_404(CartItem, goodsid=product)

            # 检查库存是否足够
            if product.inventory < int(ci['count']):
                return JsonResponse({'success': False, 'message': '商品库存不足'})

            # 创建订单项
            OrderItem.objects.create(order=orderObj, goodsid=product, count=ci['count'])

            # 调整商品库存和销量
            product.inventory -= int(ci['count'])
            product.sale_volume += int(ci['count'])
            product.save()

            # 清空购物车
            cartitem.delete()

        return JsonResponse({'success': True, 'order_id': orderObj.id})
    else:
        return JsonResponse({'success': False, 'message': '请求方法错误'})


def order_detail(request, order_id):
    order = Order.objects.get(id=order_id)
    order_items = OrderItem.objects.filter(order=order)

    # 计算总金额
    total_price = 0
    for item in order_items:
        goods_price = item.getGoods().price
        total_price += goods_price * item.count

    rating_choices = Comment.RATING_CHOICES

    # 将订单详情和总金额传递给模板
    context = {
        'order': order,
        'order_items': order_items,
        'total_price': total_price,
        'rating_choices': rating_choices
    }
    return render(request, 'home/order_detail.html', context)


def comment(request):
    # 从查询参数中获取商品ID
    product_id = request.GET.get('product_id')
    # 根据商品ID获取商品对象，如果商品不存在则返回404错误
    product = get_object_or_404(Product, pk=product_id)
    rating_choices = Comment.RATING_CHOICES
    # 渲染评论页面，并传递商品对象
    context = {
        'product': product,
        'rating_choices': rating_choices
    }
    return render(request, 'home/comment.html', context)


class CommentModelForm(ModelForm):
    class Meta:
        model = Comment
        exclude = ["user", "product", "created_at"]


def add_comment(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == 'POST':
        # 实例化表单并绑定POST数据
        form = CommentModelForm(request.POST, request.FILES)
        if form.is_valid():
            # 获取表单数据
            print(form.cleaned_data)
            user = request.user
            content = form.cleaned_data['content']
            rating = form.cleaned_data['rating']

            # 创建评论实例，但不提交到数据库
            comment = Comment(
                user=user,
                product=product,
                content=content,
                rating=rating,
                created_at=timezone.now()
            )
            # 保存评论到数据库
            comment.save()

            print(request.FILES)
            new_date = form.save(commit=False)
            # 处理上传的图片列表
            images = request.FILES.getlist('images')
            for image_file in images:
                print("Entering the for loop with image:", image_file.name)  # 检查是否进入for循环
                # 检查文件类型
                if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif', 'image/jpg', 'image/webp']:
                    image_path = 'comment_images/new_comment_' + str(time.time()) + '_' + image_file.name
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response and response.get('ETag'):
                        # 创建图片记录并关联到评论
                        comment_image = CommentImage(
                            comment=comment,
                            image=new_image_name
                        )
                        comment_image.save()
                        print('new_image_name', new_image_name)
                        print('image_path', image_path)

                    else:
                        # 如果上传失败，返回错误信息
                        return JsonResponse({'status': 'error', 'message': 'Image upload failed'}, status=500)

            try:
                product_detail_url = reverse('product_detail', kwargs={'pk': product_id})
                return JsonResponse(
                    {'status': 'success', 'message': 'Comment added successfully', 'redirect_url': product_detail_url})
            except Exception as e:
                # 如果保存失败，返回错误信息
                return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
        else:
            # 如果表单验证失败，返回错误信息
            return JsonResponse({'status': 'error', 'message': form.errors}, status=400)
    else:
        # 如果不是 POST 请求，返回错误响应
        return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)


def order_list(request):
    # 获取当前登录用户的订单列表
    orders = Order.objects.filter(user=request.user).order_by('-out_trade_num')

    # 构建订单列表数据
    order_list_data = []
    for order in orders:
        order_items = OrderItem.objects.filter(order=order)
        total_price = sum(item.getTotalPrice() for item in order_items)
        order_list_data.append({
            'order': order,
            'total_price': total_price,
            'order_items': order_items,
        })

    context = {
        'order_list': order_list_data,
    }
    return render(request, 'user/myOrder.html', context)
