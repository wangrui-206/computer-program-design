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
