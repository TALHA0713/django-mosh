from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import render
from django.http import HttpResponse
from store.models import Product



# Create your views here.
# this view takes a request --> and returns response
# request handler
# actions
#None
# product = Product.objects.filter(pk=0).first()

#boolean
# exists = Product.objects.filter(pk=0).exists()

def say_hello(request):
    # Notice the equal sign and tuple
    # products = Product.objects.filter(unit_price__range=(1, 100))
    products = Product.objects.raw('SELECT * FROM store_product')
    return render(
        request,
        "hello.html",
        {
            "name": "Ali",
            "products": products,
        },
    )

    # pull data from database 
    # transform
    # email

    # just taking a overview how to fetch dta from db