from django.http import HttpResponse
from django.shortcuts import render, redirect

from app01.utils.image_code import check_code
from io import BytesIO

def image_code(request):
    """生成图像验证码"""
    img,code_string=check_code()
    # 写入自己的session，以便后续获得验证码再进行校验
    request.session['image_code'] = code_string
    # 给session设置60秒超时
    request.session.set_expiry(60)
    stream=BytesIO()
    img.save(stream,"png")
    stream.getvalue()
    return HttpResponse(stream.getvalue())


def text(request):
    return render(request,'textpachong.html')
