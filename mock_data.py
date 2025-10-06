from store.models import *

# Promotions
promo1 = Promotion.objects.create(description="New Year Sale", discount=10)
promo2 = Promotion.objects.create(description="Black Friday", discount=20)

# Collections
electronics = Collection.objects.create(title="Electronics")
fashion = Collection.objects.create(title="Fashion")

# Products
laptop = Product.objects.create(
    title="Gaming Laptop",
    description="High performance laptop",
    slug="gaming-laptop",
    unit_price=1200,
    inventory=10,
    collection=electronics
)
shirt = Product.objects.create(
    title="Cotton Shirt",
    description="Comfortable cotton shirt",
    slug="cotton-shirt",
    unit_price=25,
    inventory=100,
    collection=fashion
)

# Add Promotions
laptop.promotions.add(promo1, promo2)
shirt.promotions.add(promo1)

# Customers
cust1 = Customer.objects.create(
    first_name="Ali", last_name="Khan", email="ali@example.com",
    phone="03001234567", membership=Customer.MEMBERSHIP_GOLD
)
cust2 = Customer.objects.create(
    first_name="Sara", last_name="Ahmed", email="sara@example.com",
    phone="03007654321", membership=Customer.MEMBERSHIP_SILVER
)

# Address
Address.objects.create(street="123 Main St", city="Lahore", customer=cust1)

# Order
order1 = Order.objects.create(customer=cust1, payment_status=Order.PAYMENT_STATUS_PENDING)

# OrderItems
OrderItem.objects.create(order=order1, product=laptop, quantity=1, unit_price=laptop.unit_price)
OrderItem.objects.create(order=order1, product=shirt, quantity=2, unit_price=shirt.unit_price)

# Cart + Items
cart = Cart.objects.create()
CartItem.objects.create(cart=cart, product=laptop, quantity=1)
CartItem.objects.create(cart=cart, product=shirt, quantity=3)

print("✅ Dummy data inserted successfully!")
