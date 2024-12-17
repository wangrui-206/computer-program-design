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

urlpatterns = [
    # path('admin/', admin.site.urls),
    path('home/page/', views.home_page),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('home/products/', views.home_products, name='home_products'),

    path('login/', account.login),

    path('product/list/', product.product_list),
    path('product/<int:product_id>/update', product.product_update),
    path('product/<int:product_id>/delete', product.product_delete),
    path('product/add/', product.product_add),
    path('product/purchase/', product.product_purchase),

    path('product/recommend/', product.product_recommend),


    path('product/<int:product_id>/commentcloud/', product.product_comments_wordcloud),


    path('admin/list/', admin.admin_list),
    path('admin/add/', admin.admin_add),
    path('admin/<int:account_number>/delete', admin.admin_delete),
    path('admin/<int:account_number>/update', admin.admin_update),
    path('admin/<int:account_number>/reset', admin.admin_reset),
    path('admin/login/', admin.admin_login),
    # path('admin/logout/',admin.admin_logout),
    path('admin/register/', admin.admin_register),
    path('admin/<int:account_number>/home/', admin.admin_home),

    path('user/list/', user.user_list),
    path('user/add/', user.user_add),
    path('user/<int:account_number>/delete/', user.user_delete),
    path('user/<int:account_number>/update/', user.user_update),

    path('user/<int:account_number>/suspension_or_unblock', user.user_suspension_or_unblock),
    path('user/login/', user.user_login),
    path('user/register/', user.user_register),

    path('user/<int:account_number>/home/',user.user_home),
    path('user/<int:account_number>/reset',user.user_reset),

    path('image/code/', image_code_create.image_code),

    path('text/', image_code_create.text),
    path('logout/', views.logout),



]

# 这个不能动，不然就不显示图片了
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
