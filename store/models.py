from django.db import models
from uuid import uuid4


# -------------------------
# Promotion Model
# -------------------------
class Promotion(models.Model):
    description = models.CharField(max_length=255)
    discount = models.FloatField()

    def __str__(self):
        return self.description


# -------------------------
# Collection Model
# -------------------------
class Collection(models.Model):
    title = models.CharField(max_length=255)
    featured_product = models.ForeignKey(
        "Product",
        on_delete=models.SET_NULL,  # If the featured product is deleted, set to NULL
        null=True,
        blank=True,
        related_name="+",  # '+' disables reverse relation from Product to Collection
    )

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["title"]


# -------------------------
# Product Model
# -------------------------
class Product(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    slug = models.SlugField()
    unit_price = models.DecimalField(max_digits=6, decimal_places=2)
    inventory = models.IntegerField()
    last_update = models.DateTimeField(auto_now=True)

    # One-to-Many relationship: Collection → Product
    collection = models.ForeignKey(
        "Collection", on_delete=models.PROTECT, related_name="products"
    )

    # Many-to-Many relationship: Product ↔ Promotion
    promotions = models.ManyToManyField(Promotion, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["last_update"]


# -------------------------
# Customer Model
# -------------------------
class Customer(models.Model):
    MEMBERSHIP_BRONZE = "B"
    MEMBERSHIP_SILVER = "S"
    MEMBERSHIP_GOLD = "G"

    MEMBERSHIP_CHOICES = [
        (MEMBERSHIP_BRONZE, "Bronze"),
        (MEMBERSHIP_SILVER, "Silver"),
        (MEMBERSHIP_GOLD, "Gold"),
    ]

    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=255)
    birth_date = models.DateField(null=True, blank=True)
    membership = models.CharField(
        max_length=1, choices=MEMBERSHIP_CHOICES, default=MEMBERSHIP_BRONZE
    )

    class Meta:
        db_table = "store_customers"
        indexes = [models.Index(fields=["last_name", "first_name"])]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# -------------------------
# Address Model
# -------------------------
class Address(models.Model):
    street = models.CharField(max_length=255)
    city = models.CharField(max_length=255)

    # One-to-One relationship: Customer → Address
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE)
    # CASCADE: if customer is deleted, address is also deleted

    def __str__(self):
        return f"{self.street}, {self.city}"


# -------------------------
# Order Model
# -------------------------
class Order(models.Model):
    PAYMENT_STATUS_PENDING = "P"
    PAYMENT_STATUS_COMPLETE = "C"
    PAYMENT_STATUS_FAILED = "F"

    PAYMENT_STATUS_CHOICES = [
        (PAYMENT_STATUS_PENDING, "Pending"),
        (PAYMENT_STATUS_COMPLETE, "Complete"),
        (PAYMENT_STATUS_FAILED, "Failed"),
    ]

    placed_at = models.DateTimeField(auto_now_add=True)

    # Char field with choices for payment status
    payment_status = models.CharField(
        max_length=1, choices=PAYMENT_STATUS_CHOICES, default=PAYMENT_STATUS_PENDING
    )

    # One-to-Many relationship: Customer → Order
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    # PROTECT: prevent deletion of customer if orders exist

    def __str__(self):
        return f"Order {self.id} - {self.customer}"


# -------------------------
# OrderItem Model
# -------------------------
class OrderItem(models.Model):
    # One-to-Many relationship: Order → OrderItem
    order = models.ForeignKey(Order, on_delete=models.PROTECT)

    # One-to-Many relationship: Product → OrderItem
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="orderitems"
    )

    quantity = models.PositiveSmallIntegerField()
    unit_price = models.DecimalField(max_digits=6, decimal_places=2)
    # Stores price of the product at order time


# -------------------------
# Cart and CartItem Models
# -------------------------
class Cart(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4)
    created_at = models.DateTimeField(auto_now_add=True)


class CartItem(models.Model):
    # One-to-Many relationship: Cart → CartItem
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")

    # One-to-Many relationship: Product → CartItem
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ("cart", "product")  # Prevent duplicate items for same cart


class Review(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews"
    )
    name = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateField(auto_now_add=True)

    # CASCA
    # DE when a customer delete the address is automatically delte cascade doing this
    # also we have model.prevent
    # and models.set_null


# 2️The solution: String references
# 'Book' is just a string; Django resolves it later when all models are loaded.
# This is called a forward reference.

# Django lets you pass the model name as a string:

# class Author(models.Model):
#     name = models.CharField(max_length=100)
#     books = models.ManyToManyField('Book')  # ✅ works even if Book is defined later

# class Book(models.Model):
#     title = models.CharField(max_length=100)


# Extra tip: Cross-app references
# If the model is in a different app, you can do:
# books = models.ManyToManyField('appname.Book')
# Django will look for Book inside the appname app.


# Model A	   RelationshipType	                    ModelB	                                   Notes
# Product	   Many-to-Many	                        Promotion	           A product can have multiple promotions, a promotion can apply to multiple products
# Collection   One-to-Many	                        Product	               A collection has many products; a product belongs to one collection
# Collection   Optional One-to-One	                Product                Each collection can have one featured product (SET_NULL if deleted)
# Customer	   One-to-One	                        Address	               Each customer has one address, cascade deletion
# Customer	   One-to-Many	                        Order	               A customer can have many orders
# Order	       One-to-Many	                        OrderItem	           An order can have many items
# Product	   One-to-Many	                        OrderItem	           An order item references a single product
# Cart	       One-to-Many	                        CartItem	           A cart can have multiple cart items
# Product	   One-to-Many	                        CartItem	           A cart item references a single product
