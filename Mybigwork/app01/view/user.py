import re
import time
from django import forms
from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from app01.utils.delete_image import upload_to_cos, deletefromcloud
from app01.utils.encrypt import md5
from app01.models import User, Address, Admin
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseRedirect
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from app01.utils.pagination import Pagination

class UserForm(ModelForm):
    class Meta:
        model = User
        fields = ['account_number', 'name', 'password','image']
        widgets = {
            'password': forms.PasswordInput(),
        }

from django.core.serializers import serialize

def user_list(request):
    data_list = {}
    search_data = request.GET.get('q', "")
    if search_data:
        data_list["account_number__contains"] = search_data

    queryset = User.objects.filter(**data_list)

    page_object = Pagination(request, queryset, page_size=10)
    page_queryset = page_object.page_queryset
    page_string = page_object.html()

    # 将 queryset 序列化为 JSON 格式
    users_json = serialize('json', queryset)
    contend={
        'queryset': page_queryset,
        'users_json': users_json,
        "page_object":page_object,
        "page_string": page_string,
        "search_data":search_data,
    }
    return render(request,'user/user_list.html',contend)

class UserAddForm(ModelForm):
    verify_pwd = forms.CharField(widget=forms.PasswordInput, label="确认密码")
    code = forms.CharField(
        label="验证码",
        widget=forms.TextInput(attrs={'placeholder': '请输入图片验证码', 'class': 'form-control'}),
        required=True,
        error_messages={'required': '验证码不能为空'}
    )

    class Meta:
        model = User
        fields = ['account_number', 'name', 'password', "verify_pwd",'image','code']
        widgets = {
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(UserAddForm, self).__init__(*args, **kwargs)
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
        password = self.cleaned_data.get('password')
        verify_pwd = md5(self.cleaned_data.get('verify_pwd'))
        if password != verify_pwd:
            raise ValidationError("密码不一致！")

def user_add(request):
    if request.method == 'GET':
        form = UserAddForm()
        contend = {
            'form': form,
        }
        return render(request, "user/user_add.html", contend)
    else:
        form = UserAddForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/user/list')
        else:
            return render(request, 'user/user_add.html', {'form': form})

def user_delete(request,account_number):
    User.objects.filter(account_number=account_number).delete()
    return redirect('/user/list')

class UserUpdateForm(ModelForm):
    class Meta:
        model=User
        fields=['name','image']# 只允许编辑用户名以及头像
        widgets={
            "account_number":forms.TextInput(attrs={"readonly":"readonly"}),
        }
    def __init__(self, *args, **kwargs):
        super(UserUpdateForm, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})

    def clean_name(self):
        pattern = re.compile('^[a-zA-Z\u4e00-\u9fa5].*')
        name = self.cleaned_data.get('name')
        if pattern.match(name):
            return name
        else:
            raise ValidationError("名称格式错误！")

def user_update(request,account_number):
    if request.method == 'GET':
        data=User.objects.filter(account_number=account_number).first()
        form=UserUpdateForm(instance=data)
        contend={
            'form':form,
            'account_number':account_number,
        }
        return render(request, "user/user_update.html", contend)

    else:
        form = UserUpdateForm(request.POST, request.FILES)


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
                    image_path = 'images_users/user' + str(time.time())
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response['ETag']:
                        # 将图片URL赋值给 new_date 实例的 image 字段
                        new_date.image = new_image_name
                        # print('new_image_name', new_image_name)
                        # new_date.save()  # 保存到数据库
            # 如果没有文件上传，或者文件上传成功，保存表单数据
            # form.save()
            User.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'],image=new_date.image)
            # 更新用户名
            request.session["info"]["name"] = form.cleaned_data['name']
            request.session.modified = True  # 确保session被标记为修改，以便保存
            return redirect('/home/page/')

        else:
            form=UserUpdateForm(request.POST, request.FILES)
            return render(request, 'user/user_update.html', {'form': form})

from app01.models import User_punish
def user_suspension_or_unblock(request,account_number):
    data=User.objects.filter(account_number=account_number).first().status
    User.objects.filter(account_number=account_number).update(status=1-data)
    user=get_object_or_404(User,account_number=account_number)
    admin=get_object_or_404(Admin,account_number=request.session['info']['account_number'])
    User_punish.objects.create(user=user,admin=admin,formal_status=data,new_status=1-data)
    User_punish.objects.filter()
    return redirect('/user/list')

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
        c = User.objects.filter(account_number=account_number,password=password)
        if_exist=User.objects.filter(account_number=account_number)
        if not if_exist:
            self.add_error('account_number','账号不存在')
        if c:
            return self.cleaned_data
        else:
            self.add_error('password','密码错误！')
            return None
    def clean_account_number(self):
        account_number=self.cleaned_data.get('account_number')
        data=User.objects.filter(account_number=account_number).first()
        if not data:
            self.add_error('account_number', '账号不存在')
            return None
        else:
            return account_number

    def clean_password(self):
        password=md5(self.cleaned_data.get('password'))
        return password
def user_login(request):
    if request.method == 'POST':
        obj = LoginForm(request.POST)
        if obj.is_valid():
            # print("obj", obj.cleaned_data)
            # 验证码校验
            input_code = obj.cleaned_data.pop('code')
            code = request.session.get('image_code', "")
            if input_code.upper() != code.upper():
                # print("验证码错误")
                obj.add_error("code", "验证码错误")
                return render(request, 'admin/admin_login.html', {'form': obj})
            account_number = obj.cleaned_data['account_number']
            password = obj.cleaned_data['password']
            namefilter = User.objects.filter(account_number=account_number, password=password).first()
            if namefilter:
                request.session['info'] = {
                    'account_number': namefilter.account_number,
                    'name': namefilter.name,
                    'is_staff': 0,
                }
                # 重新设置超时时间(7天)
                request.session.set_expiry(60 * 60 * 24 * 7)
                return redirect('/home/page')
        else:
            print(obj.errors.as_data())
    else:
        obj = LoginForm()
    return render(request, 'user/user_login.html', {'form': obj})

def user_register(request):
    if request.method == 'GET':
        form = UserAddForm()
        contend = {
            'form': form,
        }
        return render(request, "user/user_register.html", contend)
    else:
        form = UserAddForm(request.POST, request.FILES)

        if form.is_valid():
            # 验证码校验
            input_code = form.cleaned_data.pop('code')
            code = request.session.get('image_code', "")
            if input_code.upper() != code.upper():
                form.add_error("code", "验证码错误")
                return render(request, 'user/user_register.html', {'form': form})
            # 保存表单数据到实例，但不提交到数据库
            new_date = form.save(commit=False)
            # 检查是否有文件上传
            print(request.FILES)
            if 'image' in request.FILES:
                image_file = request.FILES['image']
                # 检查文件类型
                if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif', 'image/jpg', 'image/webp']:
                    image_path = 'images_users/admin' + str(time.time())
                    response, new_image_name = upload_to_cos(image_file, image_path)
                    if response['ETag']:
                        # 将图片URL赋值给 new_date 实例的 image 字段
                        new_date.image = new_image_name
                        new_date.save()  # 保存到数据库
                        print('new_image_name', new_image_name)
                        print('image_path', image_path)
                        print('new_date', new_date)
            # 如果没有文件上传，或者文件上传成功，保存表单数据
            form.save()
            request.session['info'] = {
                'account_number': form.cleaned_data['account_number'],
                'name': form.cleaned_data['name'],
                'is_staff': 0,
            }
            return redirect('/home/page')
        else:
            return render(request, 'user/user_register.html', {'form': form})

def user_home(request,account_number):
    contend = {
        'account_number': account_number,
    }
    return render(request, 'user/user_home.html', contend)

class AddressView(View):
    def get(self,request):
        # 获取当前登录用户对象
        user = request.user
        addrList = user.address_set.all()
        return render(request,'user/address.html',{'addrList':addrList})

    def post(self,request):
        #获取请求参数
        params =  request.POST.dict()
        params.pop('csrfmiddlewaretoken')
        #获取当前登录用户对象
        user = request.user
        Address.objects.create(userinfo=user,isdefault=(lambda count:True if count==0 else False)(user.address_set.count()),**params)
        return HttpResponseRedirect('/user/address/')

@require_http_methods(["DELETE"])
def delete_address(request, address_id):
    try:
        # 获取地址对象
        address = Address.objects.get(id=address_id)
    except Address.DoesNotExist:
        # 如果地址不存在，返回404
        return JsonResponse({'message': 'Address not found'}, status=404)
    # 删除地址
    address.delete()
    # 返回成功响应
    return JsonResponse({'message': 'Address deleted successfully'}, status=204)

class UserResetModelForm(UserAddForm):
    class Meta:
        model=User
        fields=['password','verify_pwd']
        widgets = {
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def clean_password(self):
        old_password=self.instance.password
        new_password=md5(self.cleaned_data.get('password'))
        if_same=User.objects.filter(account_number=self.instance.account_number,password=new_password)
        print('self.instance.account_number',self.instance.account_number)
        if if_same:
            raise ValidationError("新旧密码不能相同!")
        else:
            return new_password
def user_reset(request,account_number):
    data = User.objects.filter(account_number=account_number).first()
    if not data:
        # 如果没有找到对应的用户，可以返回一个错误信息或者重定向
        return HttpResponse("无该用户！")
    if request.method == 'GET':
        data = User.objects.filter(account_number=account_number).first()
        form = UserResetModelForm()
        contend = {
            'form': form,
            'account_number': account_number,
        }
        return render(request, 'user/user_reset.html', contend)
    else:
        form = UserResetModelForm(request.POST, request.FILES)
        if form.is_valid():
            # 验证码校验
            input_code = form.cleaned_data.pop('code')
            code = request.session.get('image_code', "")
            if input_code.upper() != code.upper():
                form.add_error("code", "验证码错误")
                return render(request, 'user/user_reset.html', {'form': form})
            if_exist = User.objects.filter(account_number=account_number,password=form.cleaned_data['password']).first()
            if if_exist:
                form.add_error("password", "新旧密码不能相同！")
                return render(request, 'user/user_reset.html', {'form': form})
            User.objects.filter(account_number=account_number).update(password=form.cleaned_data['password'])
            # print(form.cleaned_data['password'])
            return redirect('/home/page/')
        else:
            form = UserResetModelForm(request.POST, request.FILES)
            contend = {
                'form': form,
                'account_number': account_number,
            }
            return render(request, 'user/user_reset.html', contend)