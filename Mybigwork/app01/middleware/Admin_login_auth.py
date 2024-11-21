from django.utils.deprecation import MiddlewareMixin
from django.shortcuts import redirect

class Admin_login_auth(MiddlewareMixin):
    def process_request(self, request):
        # 获取用户请求的URL，如果是login，就放行
        if request.path_info=="/admin/login/" or request.path_info=="/admin/register/" or request.path_info=="/image/code/":
            print("diyige")
            return None

        # 如果当前用户有cookie，就放行
        info_dict =request.session.get('info')
        if info_dict:
            return None

        # 若都不是，就先登录，才能访问
        return redirect('/admin/login/')