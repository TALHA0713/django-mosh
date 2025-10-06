from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.mixins import (
    CreateModelMixin,
    RetrieveModelMixin,
    DestroyModelMixin,
)
from rest_framework.viewsets import ModelViewSet, GenericViewSet
from .models import Product, Collection, Review, Cart, CartItem
from .serializer import (
    ProductSerializer,
    CollectionSerializer,
    ReviewSerializer,
    CartSerializer,
    CartItemSerializer,
    AddCartItemSerializer,
    UpdateCartItemSerializer,
)
from .filters import ProductFilter
from .pagination import DefaultPagination

# from rest_framework.pagination import PageNumberPagination

# =========================
# New ViewSets
# =========================
# pagination can be set globally but it not good for that create a sepeate class and add a custom pagination
# queryset?
# serliazer_clas
# get_serrializer_class
# get_serlizer_class
# lookup_field
# get_serlizer_context
# get_queryset
# Generic APi view
# mixins
# viewset


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    # queryset = Product.objects.select_related("collection").all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    pagination_class = DefaultPagination
    search_fields = ["title", "description"]
    ordering_fields = ["unit_price", "last_update"]

    # write a separte filter for this  look in filter class
    # filterset_fields = ["collection_id", "unit_price"]

    # this below line replace the filtering logic really awsom
    # filter_backends = [DjangoFilterBackend]
    # filterset_fields = ["collection_id", "unit_price"]

    # def get_queryset(self):
    #     querySet = Product.objects.all()
    #     collection_id = self.request.query_params.get("collection_id")
    #     if collection_id is not None:
    #         querySet = querySet.filter(collection_id=collection_id)
    #     return querySet

    def get_serializer_context(self):
        return {"request": self.request}

    def destroy(self, request, *args, **kwargs):
        product = self.get_object()
        if product.orderitems.count() > 0:
            return Response(
                {
                    "error": "Product cannot be deleted because it is associated with an order item."
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        return super().destroy(request, *args, **kwargs)


class CollectionViewSet(viewsets.ModelViewSet):
    queryset = Collection.objects.annotate(products_count=Count("products"))
    serializer_class = CollectionSerializer

    def get_serializer_context(self):
        return {"request": self.request}

    def destroy(self, request, *args, **kwargs):
        collection = self.get_object()
        if collection.products.count() > 0:
            return Response(
                {
                    "error": "Collection cannot be deleted because it still contains products."
                },
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        return super().destroy(request, *args, **kwargs)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return Review.objects.filter(product_id=self.kwargs["product_pk"])

    def get_serializer_context(self):
        return {"product_id": self.kwargs["product_pk"]}


class CartViewSet(
    CreateModelMixin, RetrieveModelMixin, DestroyModelMixin, viewsets.GenericViewSet
):
    queryset = Cart.objects.prefetch_related("items__product").all()
    serializer_class = CartSerializer


class CartItemViewSet(ModelViewSet):
    # queryset = CartItem.objects.all()
    # serializer_class = CartItemSerializer
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AddCartItemSerializer
        elif self.request.method == "PATCH":
            return UpdateCartItemSerializer
        return CartItemSerializer

    def get_serializer_context(self):
        return {"cart_id": self.kwargs["cart_pk"]}

    def get_queryset(self):
        return CartItem.objects.filter(cart_id=self.kwargs["cart_pk"]).select_related(
            "product"
        )


# CreateModelMixin → allows POST /store/carts/ (create a cart)

# RetrieveModelMixin → allows GET /store/carts/<cart_id>/ (fetch a cart by ID)

# queryset → must be Cart.objects.all(), not Review.objects.all()


# Summary (easy rule)

# queryset → base dataset for the view.

# serializer_class → serializer to use.

# get_queryset() → override when queryset depends on request or URL.

# get_serializer_class() → override when serializer depends on action.

# get_serializer_context() → override when serializer needs extra info.

# *args, **kwargs → used to pass data from URL patterns into views.


# ====================================================
# Old Generic Views (commented out for reference)
# ====================================================

# from django.shortcuts import get_object_or_404
# from django.db.models import Count
# from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Product, Collection
# from .serializer import ProductSerializer, CollectionSerializer


# class ProductView(ListCreateAPIView):
#     queryset = Product.objects.select_related("collection").all()
#     serializer_class = ProductSerializer
#
#     def get_serializer_context(self):
#         return {"request": self.request}
#
#
# class ProductDetailView(RetrieveUpdateDestroyAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#
#     def delete(self, request, *args, **kwargs):
#         product = self.get_object()
#         if product.orderitems.count() > 0:
#             return Response(
#                 {
#                     "error": "Product cannot be deleted because it is associated with an order item."
#                 },
#                 status=status.HTTP_405_METHOD_NOT_ALLOWED,
#             )
#         return super().delete(request, *args, **kwargs)
#
#
# class CollectionView(ListCreateAPIView):
#     queryset = Collection.objects.annotate(products_count=Count("products"))
#     serializer_class = CollectionSerializer
#
#     def get_serializer_context(self):
#         return {"request": self.request}
#
#
# class CollectionDetailView(RetrieveUpdateDestroyAPIView):
#     queryset = Collection.objects.annotate(products_count=Count("products"))
#     serializer_class = CollectionSerializer
#
#     def delete(self, request, *args, **kwargs):
#         collection = self.get_object()
#         if collection.products.count() > 0:
#             return Response(
#                 {
#                     "error": "Collection cannot be deleted because it still contains products."
#                 },
#                 status=status.HTTP_405_METHOD_NOT_ALLOWED,
#             )
#         return super().delete(request, *args, **kwargs)


# ====================================================
# Old APIView-based code (commented out for reference)
# ====================================================

"""
from rest_framework.views import APIView
from django.shortcuts import render
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.db.models import Count
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.mixins import ListModelMixin, CreateModelMixin
from rest_framework.generics import ListCreateAPIView
from .models import Product, Collection
from .serializer import ProductSerializer, CollectionSerializer

class ProductView(APIView):
    def get(self, request):
        querySet = Product.objects.select_related("collection").all()
        serializer = ProductSerializer(querySet, many=True, context={"request": request})
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProductDetailView(APIView):
    def get(self, request, id):
        product = get_object_or_404(Product, pk=id)
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    def put(self, request, id):
        product = get_object_or_404(Product, pk=id)
        serializer = ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, id):
        product = get_object_or_404(Product, pk=id)
        if product.orderitems.count() > 0:
            return Response(
                {"error": "Product cannot be deleted because it is associated with an order item."},
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CollectionView(APIView):
    def get(self, request):
        querySet = Collection.objects.annotate(products_count=Count("products"))
        serializer = CollectionSerializer(querySet, many=True, context={"request": request})
        return Response(serializer.data)

    def post(self, request):
        serializer = CollectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CollectionDetailView(APIView):
    def get(self, request, pk):
        collection = get_object_or_404(Collection.objects.annotate(products_count=Count("products")), pk=pk)
        serializer = CollectionSerializer(collection)
        return Response(serializer.data)

    def put(self, request, pk):
        collection = get_object_or_404(Collection, pk=pk)
        serializer = CollectionSerializer(collection, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        collection = get_object_or_404(Collection, pk=pk)
        if collection.products.count() > 0:
            return Response(
                {"error": "Collection cannot be deleted because it still contains products."},
                status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        collection.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
"""


# ========================
# OLD FUNCTION BASED VIEWS
# ========================

# @api_view(['GET', 'POST'])
# def product_list(request):
#     if request.method == 'GET':
#         querySet = Product.objects.select_related('collection').all()
#         serializer = ProductSerializer(querySet, many=True, context={'request': request})
#         return Response(serializer.data)
#     elif request.method == 'POST':
#         serializer = ProductSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(serializer.data, status=status.HTTP_201_CREATED)


# @api_view(['GET', 'PUT', 'DELETE'])
# def product_detail(request, id):
#     product  = get_object_or_404(Product, pk=id)   # ✅ FIXED: added Product
#     if request.method == 'GET':
#         serializer = ProductSerializer(product)
#         return Response(serializer.data)
#     elif request.method == 'PUT':
#         serializer = ProductSerializer(product,data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(serializer.data)
#     elif request.method == 'DELETE':
#         if product.orderitems.count() > 0:
#             return Response({'error': 'Product cannot be deleted because it is associated with an order item.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)
#         product.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


# @api_view(['GET', 'POST'])
# def collection_list(request):
#     if request.method == 'GET':
#         querySet = Collection.objects.annotate(products_count=Count('products'))
#         serializer = CollectionSerializer(querySet, many=True, context={'request': request})
#         return Response(serializer.data)
#     elif request.method == 'POST':
#         serializer = CollectionSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(serializer.data, status=status.HTTP_201_CREATED)


# @api_view(['GET','DELETE','PUT'])
# def collection_detail(request, pk):
#     collection = get_object_or_404(
#         Collection.objects.annotate(products_count=Count('products')),
#         pk=pk
#     )
#     if request.method == 'GET':
#         serializer = CollectionSerializer(collection)
#         return Response(serializer.data)
#     elif request.method == 'PUT':
#         serializer = CollectionSerializer(collection, data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         return Response(serializer.data)
#     elif request.method == 'DELETE':
#         if collection.products.count() > 0:
#             return Response(
#                 {"error": "Collection cannot be deleted because it still contains products."},
#                 status=status.HTTP_405_METHOD_NOT_ALLOWED
#             )
#         collection.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)


# /////////////////////=======================
# try:
#     product  = Product.objects.get(pk=id)
#     serializer = ProductSerializer(product)
#     return Response(serializer.data)
# except Product.DoesNotExist:
#     return Response({'error': 'Product not found'}, status=404)

# both are same

#   product  = get_object_or_404(pk=id)
#   serializer = ProductSerializer(product)
#   return Response(serializer.data)


# =========================

# if serializer.is_valid(raise_exception=True):
#     serializer.validated_data
#     # serializer.save()
#     return Response('ok')

# else:
#     return Response(serializer.errors, status=400)
