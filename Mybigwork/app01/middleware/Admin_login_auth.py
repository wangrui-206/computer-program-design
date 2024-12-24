from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect
import re
from django.urls import re_path


class Admin_login_auth(MiddlewareMixin):

    def __init__(self, get_response):
        self.get_response = get_response

        self.async_mode = False

        # 定义你的URL模式列表
        self.admin_url_patterns = [
            '/product/list/',
            '/product/add/',
            '/admin/list',
            '/admin/add/',
            '/admin/logout/',
            '/user/list/',
            '/admin/login/',
            '/admin/register/',
        ]

        # 为包含<int:product_id>或<int:account_number>的URL创建正则表达式
        self.admin_url_regexes = [
            # re_path(r'^product/(?P<product_id>\d+)/update/$', name='product-update'),
            # re_path(r'^product/(?P<product_id>\d+)/delete/$', name='product-delete'),
            # re_path(r'^admin/(?P<product_id>\d+)/delete/$', name='admin-delete'),
            # re_path(r'^admin/(?P<product_id>\d+)/update/$', name='admin-update'),
            # re_path(r'^admin/(?P<product_id>\d+)/reset/$', name='admin-reset'),
            re.compile(r'^/product/\d+/update/$'),
            re.compile(r'^/product/\d+/delete/$'),
            re.compile(r'^/admin/\d+/delete/$'),
            re.compile(r'^/admin/\d+/update/$'),
            re.compile(r'^/admin/\d+/reset$'),
        ]

        self.admin_url_in = [
            # re_path(r'^admin/(?P<product_id>\d+)/reset/$', name='admin-reset'),
            re.compile(r'^/admin/\d+/reset$')
        ]
        self.user_url_in=[
            re.compile(r'^/user/\d+/reset/$'),
        ]

        # self.admin_reset_url_in = re.compile(r'^/admin/(?P<account_number>\d+)/reset/$')

    def process_request(self, request):

        # admin_url = ['/product/list/', '/product/<int:product_id>/update', '/product/<int:product_id>/delete',
        #              '/product/add/', '/admin/list/', '/admin/add/',
        #              '/admin/<int:account_number>/delete', '/admin/<int:account_number>/update',
        #              '/admin/<int:account_number>/reset', '/admin/logout/',
        #              '/user/list/', '/admin/login/', '/admin/register/']

        print(request.path)  # 有的页面只有管理员能够进入
        # print("admin_url_patterns:",self.admin_url_patterns)
        if request.path in self.admin_url_patterns or request.path_info.startswith("/product/list/"):

            # 获取用户请求的URL，如果是login，就放行
            if request.path_info == "/admin/login/" or request.path_info == "/admin/register/" or request.path_info == "/image/code/" :
                return None

            # 如果当前用户有cookie，就放行
            info_dict = request.session.get('info')
            print(info_dict)
            if info_dict:
                if info_dict.get('is_staff') == 1:
                    print('is_staff')
                    return None
                else:
                    # 若session是用户类型，则需要先管理员登录才能进入页面
                    return redirect('/admin/login/')

            # 若都不是，就先登录，才能访问
            return redirect('/admin/login/')


        else:
            info_dict = request.session.get('info')
            # 如果是管理员，就放行
            if info_dict==1:
                return None
            # 登录验证码，放行
            if request.path_info == "/image/code/":
                return None
            # 管理员登录，放行
            for item in self.admin_url_in:
                if item.match(request.path_info):
                    return None
            # 用户登录，放行
            for item in self.user_url_in:
                if item.match(request.path_info):
                    return None
            # 管理员的某些界面，只有管理员能进
            for item in self.admin_url_regexes:
                if item.match(request.path_info):
                    return redirect('/admin/login/')
            # 用户可以注册或者只看首页
            if request.path_info == "/home/page/" or request.path_info == "/user/register/" or request.path_info == "/user/login/" or request.path_info == "/image/code/":
                return None

            info_dict = request.session.get('info')
            if info_dict:
                return None
            return redirect('/user/login/')


from app01.models import *


class AdminImageMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if 'info' in request.session:
            # 获取管理员账号信息
            account_number = request.session['info']['account_number']
            # 根据账号信息获取管理员对象
            if request.session['info'].get('is_staff') == 1:
                try:
                    request.admin = Admin.objects.get(account_number=account_number)
                except Admin.DoesNotExist:
                    # 如果没有找到对应的Admin对象，可以设置request.admin为None或者进行其他处理
                    request.admin = None
            elif request.session['info'].get('is_staff') == 0:
                try:
                    request.user = User.objects.get(account_number=account_number, is_staff=0)
                except User.DoesNotExist:
                    request.user = None
        else:
            # 如果session中没有info键，可以设置request.admin为None或者进行其他处理
            request.admin = None
            request.user = None


class UserPunish(MiddlewareMixin):
    def process_request(self, request):
        if 'info' in request.session and request.session['info'].get('is_staff') == 0:
            account_number = request.session['info']['account_number']
            user=User.objects.get(account_number=account_number)
            # 如果用户被封禁，则只能看主页
            if user.status==1 and request.path != '/home/page/' and request.path != '/logout/':
                return redirect('/home/page/')