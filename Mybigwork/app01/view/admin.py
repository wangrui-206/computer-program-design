import re
from threading import active_count

from django import forms
from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect
from app01.utils.encrypt import md5

from app01.models import Admin

def admin_list(request):
    queryset=Admin.objects.all()
    contend={
        'queryset':queryset,
    }
    return render(request, "admin/admin_list.html", contend)

class AdminAddModelForm(ModelForm):
    verify_pwd=forms.CharField(widget=forms.PasswordInput,label="确认密码")

    class Meta:
        model=Admin
        fields=['account_number','name','password',"verify_pwd"]
        widgets={
            'password':forms.PasswordInput(attrs={'class':'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(AdminAddModelForm, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})

    def clean_account_number(self):
        # 正则表达式匹配电话号码：第一位为1，第二位不为2，其余为任意数字，共11位
        pattern = re.compile(r'^1[^2]\d{9}$')
        account_number = self.cleaned_data.get('account_number')
        # 使用正则表达式匹配传入的电话号码
        if pattern.match(account_number):
            # 如果匹配成功，返回电话号码（这里已经是标准格式，不需要清理）
            return account_number
        else:
            # 如果不匹配，则报错
            raise ValidationError("电话号码不符合标准格式")

    def clean_password(self):
        return md5(self.cleaned_data.get('password'))

    def clean_verify_pwd(self):
        password=self.cleaned_data.get('password')
        verify_pwd=md5(self.cleaned_data.get('verify_pwd'))
        if password != verify_pwd:
            raise ValidationError("密码不一致！")

def admin_add(request):
    if request.method == 'GET':
        form=AdminAddModelForm()
        contend={
            'form':form,
        }
        return render(request, "admin/admin_add.html", contend)
    else:
        form = AdminAddModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/admin/list')
        else:
            return render(request, 'admin/admin_add.html', {'form': form})

def admin_delete(request,account_number):
    Admin.objects.filter(account_number=account_number).delete()
    return redirect('/admin/list')

class AdminUpdateModelForm(ModelForm):
    class Meta:
        model=Admin
        fields=['name']# 只允许编辑用户名
        widgets={
            "account_number":forms.TextInput(attrs={"readonly":"readonly"}),
        }
    def __init__(self, *args, **kwargs):
        super(AdminUpdateModelForm, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})

    def clean_name(self):
        pattern = re.compile('^[a-zA-Z\u4e00-\u9fa5].*')
        name = self.cleaned_data.get('name')
        if pattern.match(name):
            return name
        else:
            raise ValidationError("名称格式错误！")

def admin_update(request,account_number):
    if request.method == 'GET':
        data=Admin.objects.filter(account_number=account_number).first()
        form=AdminUpdateModelForm(instance=data)
        contend={
            'form':form,
            'account_number':account_number,
        }
        return render(request, "admin/admin_update.html", contend)

    else:
        form = AdminUpdateModelForm(request.POST, request.FILES)
        # Admin.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'])

        if form.is_valid():
            Admin.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'])
            return redirect('/admin/list')
        else:
            form=AdminUpdateModelForm(request.POST, request.FILES)
            return render(request, 'admin/admin_update.html', {'form': form})

class AdminResetModelForm(AdminAddModelForm):
    class Meta:
        model=Admin
        fields=['password','verify_pwd']
        widgets = {
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def clean_password(self):
        old_password=self.instance.password
        new_password=md5(self.cleaned_data.get('password'))
        if_same=Admin.objects.filter(account_number=self.instance.account_number,password=new_password)
        if not if_same:
            raise ValidationError("新旧密码不能相同!")
        else:
            return new_password


def admin_reset(request,account_number):
    if request.method == 'GET':
        # data=Admin.objects.filter(account_number=account_number).first()
        form = AdminResetModelForm()
        contend={
            'form':form,
            'account_number':account_number,
        }
        return render(request, 'admin/admin_reset.html', contend)
    else:
        form = AdminResetModelForm(request.POST, request.FILES)
        if form.is_valid():
            Admin.objects.filter(account_number=account_number).update(password=form.cleaned_data['password'])
            print(form.cleaned_data['password'])
            return redirect('/admin/list')
        else:
            form=AdminResetModelForm(request.POST, request.FILES)
            contend = {
                'form': form,
                'account_number': account_number,
            }
            return render(request, 'admin/admin_reset.html', contend)


# class AdminLoginModelForm(ModelForm):
#     class Meta:
#         model=Admin
#         fields=["account_number","password"]
#         widgets = {
#             'password': forms.PasswordInput(attrs={'class': 'form-control'}),
#         }
#
#     def __init__(self, *args, **kwargs):
#         super(AdminLoginModelForm, self).__init__(*args, **kwargs)
#         for name, field in self.fields.items():
#             field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})
#
#     def clean_account_number(self):
#         account_number=self.cleaned_data.get('account_number')
#         data=Admin.objects.filter(account_number=account_number).first()
#         # print(self.account_number)
#         if not data:
#             raise ValidationError("账号不存在！")
#         return account_number
#
#     def clean_password(self):
#         password=self.cleaned_data.get('password')
#         password=md5(password)
#         account_number=self.cleaned_data.get('account_number')
#         trule_pwd=Admin.objects.filter(account_number=account_number,password=password).first()
#         if not trule_pwd:
#             raise ValidationError("密码错误！")
#         else:
#             return password
#
#     def save(self, commit=True):
#         # 登录时不保存ModelForm实例
#         return None

# def admin_login(request):
#     if request.method == 'GET':
#         form=AdminLoginModelForm()
#         contend={
#             'form':form,
#         }
#         return render(request,'admin/admin_login.html',contend)
#     else:
#         form = AdminLoginModelForm(request.POST, request.FILES)
#         if form.is_valid():
#             return redirect('/admin/list')
#         else:
#             form=AdminLoginModelForm(request.POST, request.FILES)
#             return render(request, 'admin/admin_login.html', {'form': form})



from django.forms import fields,widgets
from django import forms

class LoginForm(forms.Form):
    account_number = fields.CharField(
        required=True,
        label='账号',
        widget=widgets.TextInput(attrs={'placeholder':'请输入账号','label':'账号','class': 'form-control'}),
        error_messages={'required':'账号不能为空'}
    )
    password = fields.CharField(
        label="密码",
        widget=widgets.PasswordInput(attrs={'placeholder': '请输入密码','class': 'form-control'}),
        required=True,
        error_messages={'required':'密码不能为空'}
    )
    code=forms.CharField(
        label="验证码",
        widget=forms.TextInput(attrs={'placeholder': '请输入图片验证码','class': 'form-control'}),
        required=True,
        error_messages={'required': '验证码不能为空'}
    )

    def clean(self):
        account_number = self.cleaned_data.get('account_number')
        password = self.cleaned_data.get('password')
        print(password)
        c = Admin.objects.filter(account_number=account_number,password=password)
        if_exist=Admin.objects.filter(account_number=account_number)
        if not if_exist:
            self.add_error('account_number','账号不存在')
        if c:
            return self.cleaned_data
        else:
            self.add_error('password','密码错误！')
            return None
    def clean_account_number(self):
        account_number=self.cleaned_data.get('account_number')
        data=Admin.objects.filter(account_number=account_number).first()
        if not data:
            self.add_error('account_number', '账号不存在')
            return None
        else:
            return account_number

    def clean_password(self):
        password=md5(self.cleaned_data.get('password'))
        return password





def admin_login(request):
    if request.method == 'POST':
        obj = LoginForm(request.POST)
        if obj.is_valid():
            print("obj",obj.cleaned_data)
            # 验证码校验
            input_code=obj.cleaned_data.pop('code')
            code=request.session.get('image_code',"")
            # print("code",code)
            # print(input_code)
            if input_code.upper() != code.upper():
                # print("验证码错误")
                obj.add_error("code","验证码错误")
                return render(request, 'admin/admin_login.html', {'form': obj})
            account_number = obj.cleaned_data['account_number']
            password=obj.cleaned_data['password']
            namefilter = Admin.objects.filter(account_number=account_number, password=password).first()
            if namefilter:
                request.session['info'] = {
                    'account_number': namefilter.account_number,
                    'name': namefilter.name,
                    'is_staff': 1,
                }
                # 重新设置超时时间(7天)
                request.session.set_expiry(60*60*24*7)
                return redirect('/admin/list')
        else:
            print(obj.errors.as_data())
    else:
        obj = LoginForm()
    return render(request, 'admin/admin_login.html', {'form': obj})


def admin_register(request):
    if request.method == 'GET':
        form = AdminAddModelForm()
        contend = {
            'form': form,
        }
        return render(request, "admin/admin_register.html", contend)
    else:
        form = AdminAddModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            request.session['info'] = {
                'account_number': form.cleaned_data['account_number'],
                'name': form.cleaned_data['name'],
                'is_staff': 1,
            }
            return redirect('/product/list')
        else:
            return render(request, 'admin/admin_register.html', {'form': form})


# def admin_logout(request):
#     """管理员注销"""
#     request.session.clear()
#     return redirect('/product/list')



