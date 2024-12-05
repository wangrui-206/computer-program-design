from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect

class Admin_login_auth(MiddlewareMixin):
    def process_request(self, request):

        admin_url=['/product/list/','/product/<int:product_id>/update','/product/<int:product_id>/delete','/product/add/','/admin/list/','/admin/add/',
                   '/admin/<int:account_number>/delete','/admin/<int:account_number>/update','/admin/<int:account_number>/reset','/admin/logout/',
                   '/user/list/','/admin/login/','/admin/register/']
        print(request.path)    # 有的页面只有管理员能够进入
        if request.path in admin_url:

            # 获取用户请求的URL，如果是login，就放行
            if request.path_info=="/admin/login/" or request.path_info=="/admin/register/" or request.path_info=="/image/code/":
                return None

            # 如果当前用户有cookie，就放行
            info_dict =request.session.get('info')
            if info_dict:
                if info_dict.get('is_staff')==1:
                    return None
                else:
                    # 若session是用户类型，则需要先管理员登录才能进入页面
                    return redirect('/admin/login/')

            # 若都不是，就先登录，才能访问
            return redirect('/admin/login/')
        else:
            if request.path_info=="/home/page/" or request.path_info=="/user/register/" or request.path_info=="/user/login/" or request.path_info=="/image/code/":
                return None
            info_dict =request.session.get('info')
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
            if request.session['info'].get('is_staff')==1:
                try:
                    request.admin = Admin.objects.get(account_number=account_number)
                except Admin.DoesNotExist:
                    # 如果没有找到对应的Admin对象，可以设置request.admin为None或者进行其他处理
                    request.admin = None
            elif request.session['info'].get('is_staff')==0:
                try :
                    request.user = User.objects.get(account_number=account_number,is_staff=0)
                except User.DoesNotExist:
                    request.user = None
        else:
            # 如果session中没有info键，可以设置request.admin为None或者进行其他处理
            request.admin = None
            request.user = None



# class UserImageMiddleware(MiddlewareMixin):
#     def process_request(self, request):
#         if 'info' in request.session:
#             # 获取管理员账号信息
#             account_number = request.session['info']['account_number']
#             # 根据账号信息获取管理员对象
#             try:
#                 request.user = User.objects.get(account_number=account_number)
#             except User.DoesNotExist:
#                 # 如果没有找到对应的Admin对象，可以设置request.admin为None或者进行其他处理
#                 request.user = None
#         else:
#             # 如果session中没有info键，可以设置request.admin为None或者进行其他处理
#             request.user = None