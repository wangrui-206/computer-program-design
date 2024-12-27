"""
URL configuration for Mybigwork project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

from app01 import views
from app01.view import product
from app01.view import admin
from app01.view import user
from app01.view import account
from app01.view import image_code_create
from app01.view import order

urlpatterns = [
    # path('admin/', admin.site.urls),
    path('home/page/', views.home_page),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('home/products/', views.home_products, name='home_products'),
    path('home/cart/', views.cart, name='cart'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove_from_cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('calculate_total_price/', views.calculate_total_price, name='calculate_total_price'),
    path('update_cart_item_count/', views.update_cart_item_count, name='update_cart_item_count'),
    path('toOrder/', order.toOrder),
    path('toPay/', order.toPay),
    path('order/detail/<int:order_id>/', order.order_detail, name='order_detail'),
    path('comment/', order.comment, name='comment'),
    path('add_comment/<int:product_id>/', order.add_comment, name='add_comment'),

    path('home/payment_page/<int:product_id>/', order.payment_page, name='payment_page'),
    path('Pay/', order.Pay),

    path('product/list/', product.product_list),
    path('product/<int:product_id>/update', product.product_update),
    path('product/<int:product_id>/delete', product.product_delete),
    path('product/add/', product.product_add),
    path('product/purchase/', product.product_purchase),
    path('product/recommend/', product.product_recommend),
    path('product/<int:product_id>/data_analysis/', product.product_data_analysis, name='product_data_analysis'),
    path('product/<int:account_number>/manage/', product.product_manage),

    path('admin/list/', admin.admin_list),
    path('admin/add/', admin.admin_add),
    path('admin/<int:account_number>/delete', admin.admin_delete),
    path('admin/<int:account_number>/update', admin.admin_update),
    path('admin/<int:account_number>/reset', admin.admin_reset),
    path('admin/login/', admin.admin_login),
    # path('admin/logout/',admin.admin_logout),
    path('admin/register/', admin.admin_register),
    path('admin/<int:account_number>/home/', admin.admin_home),
    path('admin/<int:account_number>/user_punish/', admin.user_punish, name='user_punish'),

    path('user/list/', user.user_list),
    path('user/add/', user.user_add),
    path('user/<int:account_number>/delete/', user.user_delete),
    path('user/<int:account_number>/update/', user.user_update),
    path('user/<int:account_number>/reset/', user.user_reset),

    path('user/<int:account_number>/suspension_or_unblock', user.user_suspension_or_unblock),
    path('user/login/', user.user_login, name='user_login'),
    path('user/register/', user.user_register),
    path('user/<int:account_number>/home/', user.user_home, name='user_home'),

    path('user/address/', user.AddressView.as_view()),
    path('delete-address/<int:address_id>/', user.delete_address, name='delete_address'),
    path('myOrder/', order.order_list, name='myOrder'),

    path('image/code/', image_code_create.image_code),

    path('text/', image_code_create.text),
    path('logout/', views.logout),
    path('product/text/', product.product_recoment_text),
]

# 这个不能动，不然就不显示图片了
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
