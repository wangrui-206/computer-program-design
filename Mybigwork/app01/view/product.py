from django.forms import ModelForm
from django.shortcuts import render, redirect

from app01.models import Product






class ProductModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price','sale_volume','image_path','introduce']
    def __init__(self, *args, **kwargs):
        super(ProductModelForm, self).__init__(*args, **kwargs)


def product_list(request):

    data_list={}
    search_data=request.GET.get('q',"")
    if search_data:
        data_list["introduce__contains"]=search_data
    queryset=Product.objects.filter(**data_list)
    for item in queryset:
        print(item.image)

    return render(request,'product_list.html',{'queryset':queryset})



class ProductUpdateModelForm(ModelForm):
    class Meta:
        model = Product
        fields = ['type', 'price','sale_volume','image_path','introduce','image']
    def __init__(self, *args, **kwargs):
        super(ProductUpdateModelForm, self).__init__(*args, **kwargs)
        for name,field in self.fields.items():
            field.widget.attrs.update({'class':'form-control','placeholder':field.label})


def product_update(request,product_id):
    if request.method=='GET':
        new_date=Product.objects.filter(id=product_id).first()
        form=ProductUpdateModelForm(instance=new_date)
        return render(request,'product_update.html',{'form':form})

    if request.method=='POST':
        new_date=Product.objects.filter(id=product_id).first()
        form=ProductUpdateModelForm(request.POST,request.FILES,instance=new_date)
        if form.is_valid():
            form.save()
            return redirect('/product/list')
        else:
            form =ProductUpdateModelForm(instance=new_date)
            return render(request,'product_update.html',{'form':form})






def product_delete(request,product_id):
    Product.objects.filter(id=product_id).delete()
    return redirect('/product/list')