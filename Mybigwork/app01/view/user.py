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




def user_list(request):
    queryset = User.objects.all()
    contend={
        'queryset': queryset,
    }
    return render(request,'user/user_list.html',contend)