import os

from django.forms import ModelForm
from django.http import HttpResponse
from django.shortcuts import render, redirect

from Mybigwork import settings
from app01.models import Product


class ProductModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price', 'sale_volume','introduce','image']

    def __init__(self, *args, **kwargs):
        super(ProductModelForm, self).__init__(*args, **kwargs)


from app01.view.admin import LoginForm
from app01.models import Admin
from app01.utils.pagination import  Pagination
def product_list(request):
    if request.method == "GET":

        data_list = {}
        search_data = request.GET.get('q', "")
        if search_data:
            data_list["introduce__contains"] = search_data
        queryset = Product.objects.filter(**data_list)

        page_object = Pagination(request, queryset,page_size=10)
        page_queryset = page_object.page_queryset

        page_string = page_object.html()
        # form = LoginForm()
        contend = {
            "queryset": page_queryset,
            "search_data": search_data,
            "page_string": page_string,
            # "form": form,
        }

        return render(request, 'product/product_list.html',contend)

    else:
        obj = LoginForm(request.POST)
        if obj.is_valid():
            account_number = obj.cleaned_data['account_number']
            password = obj.cleaned_data['password']
            namefilter = Admin.objects.filter(account_number=account_number, password=password).first()
            if namefilter:
                request.session['info'] = {
                    'account_number': namefilter.account_number,
                } # 更新cookie
                return redirect('/product/list')





class ProductUpdateModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price', 'sale_volume', 'introduce', 'image']

    def __init__(self, *args, **kwargs):
        super(ProductUpdateModelForm, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control', 'placeholder': field.label})


def product_update(request, product_id):
    if request.method == 'GET':
        new_date = Product.objects.filter(id=product_id).first()
        form = ProductUpdateModelForm(instance=new_date)
        return render(request, 'product/product_update.html', {'form': form})

    if request.method == 'POST':

        # 从POST请求中获取单位ID
        unit_id = request.POST.get('product_id')

        # 根据单位ID构建图片存储路径
        image_path = os.path.join(settings.MEDIA_ROOT, f'unit_{unit_id}.jpg')

        # 检查图片是否存在并且不是默认图片
        if os.path.exists(image_path):
            # 删除图片
            os.remove(image_path)

        new_date = Product.objects.filter(id=product_id).first()
        form = ProductUpdateModelForm(request.POST, request.FILES, instance=new_date)
        # 判断是否上传了图片文件
        if 'image' in request.FILES:
            image_file=request.FILES['image']
            # 进一步检查上传的文件是否为图片
            if image_file.content_type in ['image/png', 'image/jpeg', 'image/gif']:
                # 上传的文件无误后，就要删除原来的文件，防止内存浪费
                # 找到原图的存储路径
                image_path=os.path.join(settings.MEDIA_ROOT, new_date.image.path)
                print(image_path)# 输出一下，看看是否有问题
                # 检查图片存在并且不是默认图片
                if os.path.exists(image_path) and new_date.image!='img1.jpg':
                    os.remove(image_path)# 删除图片
        if form.is_valid():
            form.save()
            return redirect('/product/list')
        else:
            form = ProductUpdateModelForm(instance=new_date)
            return render(request, 'product/product_update.html', {'form': form})


def product_delete(request, product_id):
    Product.objects.filter(id=product_id).delete()
    return redirect('/product/list')



def product_add(request):
    if request.method == 'GET':
        form = ProductUpdateModelForm()
        return render(request, 'product/product_add.html', {'form':form})
    else:
        form = ProductUpdateModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/product/list')
        else:
            return render(request, 'product/product_add.html', {'form': form})



def product_purchase(request):
    return render(request, 'product/product_purchase.html')
