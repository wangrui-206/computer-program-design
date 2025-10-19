import re
import time
from threading import active_count

from django import forms
from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect,get_object_or_404

from app01 import models
# from app01.utils.delete_image import upload_to_cos, deletefromcloud
from app01.utils.encrypt import md5

from app01.models import Admin, User_punish
from app01.utils.pagination import Pagination


def admin_list(request):
    queryset=Admin.objects.all()
    contend={
        'queryset':queryset,
    }

    return render(request, "admin/admin_list.html", contend)

class AdminAddModelForm(ModelForm):
    verify_pwd=forms.CharField(widget=forms.PasswordInput,label="确认密码")
    code = forms.CharField(
        label="请输入验证码",
        widget=forms.TextInput(attrs={'placeholder': '请输入图片验证码', 'class': 'form-control'}),
        required=True,
        error_messages={'required': '验证码不能为空'}
    )

    class Meta:
        model=Admin
        fields=['account_number','name','password',"verify_pwd",'image','code']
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

    def save(self, commit=True):
        # 确保只更新密码，而不是创建新记录
        instance = super(AdminResetModelForm, self).save(commit=False)
        instance.password = self.cleaned_data['password']
        if commit:
            instance.save()
        return instance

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
        fields=['name','image']# 只允许编辑用户名以及头像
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
        if form.is_valid():
            # 保存表单数据到实例，但不提交到数据库
            new_date = form.save(commit=False)

            # 检查是否有文件上传
            if 'image' in request.FILES:
                image_file = request.FILES['image']
                # 检查文件类型
                if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif','image/jpg', 'image/webp']:
                    image_path = new_date.image
                    default_image_path = 'images_users/default'
                    if image_path != default_image_path:
                        deletefromcloud(image_path)
                    image_path = 'images_users/admin' + str(time.time())
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response['ETag']:
                        # 将图片URL赋值给 new_date 实例的 image 字段
                        new_date.image = new_image_name
                        # new_date.save()  # 保存到数据库
            # 如果没有文件上传，或者文件上传成功，保存表单数据
            # form.save()
            Admin.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'],image=new_date.image)
            # 更新用户名
            request.session["info"]["name"] = form.cleaned_data['name']
            request.session.modified = True  # 确保session被标记为修改，以便保存

            return redirect('/user/list/')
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
        if if_same:
            raise ValidationError("新旧密码不能相同!")
        else:
            return new_password

def admin_reset(request,account_number):
    data = Admin.objects.filter(account_number=account_number).first()
    if not data:
        # 如果没有找到对应的用户，可以返回一个错误信息或者重定向
        return HttpResponse("无该用户！")
    if request.method == 'GET':
        data=Admin.objects.filter(account_number=account_number).first()
        form = AdminResetModelForm()
        contend={
            'form':form,
            'account_number':account_number,
        }
        return render(request, 'admin/admin_reset.html', contend)
    else:
        form = AdminResetModelForm(request.POST, request.FILES)
        if form.is_valid():
            # 验证码校验
            input_code = form.cleaned_data.pop('code')
            code = request.session.get('image_code', "")
            if input_code.upper() != code.upper():
                form.add_error("code", "验证码错误")
                return render(request, 'admin/admin_reset.html', {'form': form})
            if_exist = Admin.objects.filter(account_number=account_number,password=form.cleaned_data['password']).first()
            if if_exist:
                form.add_error("password", "新旧密码不能相同！")
                return render(request, 'admin/admin_reset.html', {'form': form})
            Admin.objects.filter(account_number=account_number).update(password=form.cleaned_data['password'])
            # print(form.cleaned_data['password'])
            return redirect('/user/list/')
        else:
            form=AdminResetModelForm(request.POST, request.FILES)
            contend = {
                'form': form,
                'account_number': account_number,
            }
            return render(request, 'admin/admin_reset.html', contend)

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
            # 验证码校验
            input_code=obj.cleaned_data.pop('code')
            code=request.session.get('image_code',"")
            if input_code.upper() != code.upper():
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
                    # 'image': namefilter.image,
                }
                # 重新设置超时时间(7天)
                request.session.set_expiry(60*60*24*7)
                return redirect('/user/list/')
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
            # 验证码校验
            input_code = form.cleaned_data.pop('code')
            code = request.session.get('image_code', "")
            if input_code.upper() != code.upper():
                form.add_error("code", "验证码错误")
                return render(request, 'admin/admin_register.html', {'form': form})
            # 保存表单数据到实例，但不提交到数据库
            new_date = form.save(commit=False)
            # 检查是否有文件上传
            if 'image' in request.FILES:
                image_file = request.FILES['image']
                # 检查文件类型
                if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif','image/jpg', 'image/webp']:
                    image_path = 'images_users/admin' + str(time.time())
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response['ETag']:
                        # 将图片URL赋值给 new_date 实例的 image 字段
                        new_date.image = new_image_name
                        new_date.save()  # 保存到数据库
            # 如果没有文件上传，或者文件上传成功，保存表单数据
            form.save()
            request.session['info'] = {
                'account_number': form.cleaned_data['account_number'],
                'name': form.cleaned_data['name'],
                'is_staff': 1,
            }
            # print(form.cleaned_data['image'].url)
            return redirect('/product/list')
        else:
            return render(request, 'admin/admin_register.html', {'form': form})


def admin_home(request,account_number):
    contend={
        'account_number': account_number,
    }
    return render(request, 'admin/admin_home.html',contend)

class User_punish_Model(ModelForm):
    class Meta:
        model=User_punish
        fields=['admin','user','time','formal_status','new_status']


from django.core.serializers import serialize

def user_punish(request,account_number):
    data_list = {}
    search_data = request.GET.get('q', "")
    if search_data:
        data_list["user__account_number__contains"] = search_data

    admin=get_object_or_404(Admin,account_number=account_number)
    data_list["admin"] =admin
    queryset = User_punish.objects.filter(**data_list).order_by('-time')

    page_object = Pagination(request, queryset, page_size=10)
    page_queryset = page_object.page_queryset

    page_string = page_object.html()
    # 将 queryset 序列化为 JSON 格式
    users_json = serialize('json', queryset,fields=('user', 'new_status'))
    # form = LoginForm()
    contend = {
        "queryset": page_queryset,
        "page_string": page_string,
        "users_json":users_json,
        "search_data":search_data,
        # "form": form,
    }

    return render(request, 'admin/user_punish.html', contend)
