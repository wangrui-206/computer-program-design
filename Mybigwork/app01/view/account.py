from django.shortcuts import render, redirect
from django import forms
from app01.utils.bootstrap import BootstrapForm
from app01.utils.encrypt import md5
from app01 import models

class LoginForm(BootstrapForm):
    account_number = forms.CharField(
        label="账号",
        widget=forms.TextInput,
        required=True
    )
    password = forms.CharField(
        label="密码",
        widget=forms.PasswordInput(render_value=True),
        required=True
    )

    def clean_password(self):
        pwd = self.cleaned_data.get('password')
        encrypted_pwd = md5(pwd)  # 加密密码
        self.cleaned_data['password'] = encrypted_pwd  # 更新cleaned_data中的密码
        return encrypted_pwd

    def clean(self):
        cleaned_data = super().clean()
        account_number = cleaned_data.get('account_number')
        password = cleaned_data.get('password')
        # 查询数据库以检查用户名和密码是否匹配
        admin_object = models.Admin.objects.filter(account_number=account_number, password=password).first()
        if not admin_object:
            self.add_error('password', "用户名或密码错误")
        else:
            cleaned_data['admin_object'] = admin_object  # 将admin_object添加到cleaned_data中
        return cleaned_data

def login(request):
    """登录"""
    if request.method == 'GET':
        form = LoginForm()
        return render(request, 'login.html', {'form': form})

    form = LoginForm(data=request.POST)
    if form.is_valid():
        admin_object = form.cleaned_data.get('admin_object')  # 从cleaned_data中获取admin_object
        request.session['info'] = {'id': admin_object.account_number, 'name': admin_object.name}
        return redirect('/home/page/')

    return render(request, 'login.html', {'form': form})
