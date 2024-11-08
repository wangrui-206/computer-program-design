import re
from threading import active_count

from django import forms
from django.core.exceptions import ValidationError
from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect
from app01.utils.encrypt import md5

from app01.models import User


class UserForm(ModelForm):
    class Meta:
        model = User
        fields = ['account_number', 'name', 'password']
        widgets = {
            'password': forms.PasswordInput(),
        }


from django.core.serializers import serialize


def user_list(request):
    queryset = User.objects.all()
    # 将 queryset 序列化为 JSON 格式
    users_json = serialize('json', queryset)
    print(users_json)
    contend={
        'queryset': queryset,
        'users_json': users_json,
    }
    return render(request,'user/user_list.html',contend)


class UserAddForm(ModelForm):
    verify_pwd = forms.CharField(widget=forms.PasswordInput, label="确认密码")

    class Meta:
        model = User
        fields = ['account_number', 'name', 'password', "verify_pwd"]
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
        fields=['name']# 只允许编辑用户名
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
        # Admin.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'])

        if form.is_valid():
            User.objects.filter(account_number=account_number).update(name=form.cleaned_data['name'])
            return redirect('/user/list')
        else:
            form=UserUpdateForm(request.POST, request.FILES)
            return render(request, 'user/user_update.html', {'form': form})



def user_suspension_or_unblock(request,account_number):
    data=User.objects.filter(account_number=account_number).first().status
    User.objects.filter(account_number=account_number).update(status=1-data)

    return redirect('/user/list')


