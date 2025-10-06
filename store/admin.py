from django.contrib import admin, messages
from django.db.models import Count
from django.urls import reverse
from django.utils.html import format_html
from django.utils.http import urlencode
from django.contrib.contenttypes.admin import GenericTabularInline
from tags.models import TaggedItem
from . import models


class InventoryFilter(admin.SimpleListFilter):
    title = 'Inventory Status'
    parameter_name = 'inventory'

    def lookups(self, request, model_admin):
        return [
            ('<10', 'Low')
        ]

    def queryset(self, request, queryset):
        if self.value() == '<10':
            return queryset.filter(inventory__lt=10)


class TaggedItemInline(GenericTabularInline):
    model = TaggedItem
    autocomplete_fields = ['tag']
    extra = 0


@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'unit_price', 'inventory', 'collection_title', 'inventory_status']
    list_editable = ['unit_price', 'inventory']
    list_per_page = 3
    list_select_related = ['collection']
    list_filter = ['collection', 'last_update', InventoryFilter]
    search_fields = ['title__istartswith']
    actions = ['clear_inventory']
    inlines = [TaggedItemInline]

    # ✅ fixed
    prepopulated_fields = {
        'slug': ('title',)
    }
    autocomplete_fields = ['collection']

    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'description', 'collection')
        }),
        ('Pricing & Stock', {
            'fields': ('unit_price', 'inventory'),
            'description': 'Set the price and stock levels here'
        }),
    )

    readonly_fields = ['last_update']

    @admin.action(description="Clear inventory")
    def clear_inventory(self, request, queryset):
        updated_count = queryset.update(inventory=0)
        self.message_user(
            request,
            f'{updated_count} products were successfully updated.',
            messages.ERROR
        )

    def collection_title(self, product):
        return product.collection.title
    collection_title.admin_order_field = 'collection__title'
    collection_title.short_description = 'Collection'

    @admin.display(ordering='inventory', description='Stock')
    def inventory_status(self, product):
        return 'Low' if product.inventory < 10 else 'OK'



class OrderItemInline(admin.TabularInline):
    model = models.OrderItem
    autocomplete_fields = ['product']
    extra = 0
    min_num = 1
    max_num = 10
    


@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):
    autocomplete_fields = ['customer']
    inlines = [OrderItemInline]
    list_display = ['id', 'placed_at', 'customer']


@admin.register(models.Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'featured_product', 'product_count']
    search_fields=['title']

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            product_count=Count('product')
        )

    @admin.display(ordering='product_count')
    def product_count(self, collection):
        url = (
            reverse('admin:store_product_changelist')
            + '?'
            + urlencode({'collection__id': str(collection.id)})
        )
        return format_html('<a href="{}">{}</a>', url, collection.product_count)


@admin.register(models.Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'membership', 'orders_count']
    list_editable = ['membership']
    list_per_page = 3
    search_fields = ['first_name__istartswith', 'last_name__istartswith',]


    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            orders_count=Count('order')
        )

    @admin.display(ordering='orders_count', description='Orders')
    def orders_count(self, customer):
        return customer.orders_count

    
# admin.site.register(models.Collection)
# admin.site.register(models.Product) when we use @admin.Register then no need to use this 
# admin.site.register(models.Customer)
# admin.site.register(models.Order)
# admin.site.register(models.OrderItem)


# Register your models here.
 