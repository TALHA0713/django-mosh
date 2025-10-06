from django.urls import path, include
from .views import (
    ProductViewSet,
    CollectionViewSet,
    ReviewViewSet,
    CartViewSet,
    CartItemViewSet,
)
from rest_framework_nested import routers

# ✅ Main Router
router = routers.DefaultRouter()
router.register(r"products", ProductViewSet, basename="product")
router.register(r"collections", CollectionViewSet, basename="collection")
router.register(r"carts", CartViewSet, basename="cart")

# ✅ Nested Router (reviews belong to products, not collections)
products_router = routers.NestedDefaultRouter(router, r"products", lookup="product")
products_router.register(r"reviews", ReviewViewSet, basename="product-reviews")
carts_router = routers.NestedDefaultRouter(router, r"carts", lookup="cart")
carts_router.register(r"items", CartItemViewSet, basename="cart-items")

urlpatterns = [
    path("", include(router.urls)),
    path("", include(products_router.urls)),
    path("", include(carts_router.urls)),
    # include nested routes
]

# ====================================================
# Old Class-based Views (commented out for reference)
# ====================================================

# urlpatterns = [
#     # ✅ Class-based views
#     path("products/", views.ProductView.as_view(), name="product_list"),
#     path(
#         "products/<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"
#     ),
#     path(
#         "collections/<int:pk>/",
#         views.CollectionDetailView.as_view(),
#         name="collection-detail",
#     ),
#     path("collections/", views.CollectionView.as_view(), name="collection-list"),
#
#     # ❌ Old function-based views (commented, not removed)
#     # path('products/', views.product_list, name='product_list'),
#     # path('products/<int:id>/', views.product_detail, name='product_detail'),
#     # path('collections/<int:pk>/', views.collection_detail, name='collection-detail'),
#     # path('collections/', views.collection_list, name='collection-list')
#     # path('products/create/', views.product_create, name='product_create')
# ]
