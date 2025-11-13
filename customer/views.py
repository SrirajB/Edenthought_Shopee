from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from accounts.forms import CustomerRegistrationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from seller.models import Product, Category, Wishlist, Review
from django.db.models import Q
from .models import CartItem, Order, OrderItem, Address
from seller.models import Product
from .forms import AddressForm, PaymentForm, ReviewForm
import uuid

def customer_register(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect('customer:home')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'customer/register.html', {'form': form})

def customer_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('customer:home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'customer/login.html', {'form': form})

def customer_logout(request):
    logout(request)
    return redirect('customer:login')

def customer_home(request):
    search_query = request.GET.get('search', '')
    return render(request, 'customer/home.html', {
        'search_query': search_query,
    })

def search_results(request):
    search_query = request.GET.get('search', '')
    selected_category = request.GET.get('category', '')
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    sort_by = request.GET.get('sort_by', '')

    products = Product.objects.filter(status='available')

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if selected_category:
        products = products.filter(category__id=selected_category)
        
    # Apply price filter based on discounted price
    if price_min:
        products = [product for product in products if product.discounted_price >= float(price_min)]
    if price_max:
        products = [product for product in products if product.discounted_price <= float(price_max)]

    

    # Sort products based on discounted price
    if sort_by:
        if sort_by == 'price_asc':
            products = sorted(products, key=lambda x: x.discounted_price)
        elif sort_by == 'price_desc':
            products = sorted(products, key=lambda x: x.discounted_price, reverse=True)

    categories = Category.objects.all()

    return render(request, 'customer/search_results.html', {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'price_min': price_min,
        'price_max': price_max,
        'sort_by': sort_by,
        'search_query': search_query,
    })

# def product_detail(request, pk):
#     product = get_object_or_404(Product, pk=pk)
#     print(product.price)
#     reviews = Review.objects.filter(product=product)
#     in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists() if request.user.is_authenticated else False
#     return render(request, 'customer/product_detail.html', {
#         'product': product,
#         'reviews': reviews,
#         'in_wishlist': in_wishlist,
#     })
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = Review.objects.filter(product=product)
    in_wishlist = False
    in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists() if request.user.is_authenticated else False
    return render(request, 'customer/product_detail.html', {
        'product': product,
        'user': request.user,
        'reviews': reviews,
        'in_wishlist': in_wishlist,
    })


@login_required(login_url='customer:login')
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'{product.name} has been added to your cart.')
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.total_price() for item in cart_items)
    return render(request, 'customer/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })

@login_required(login_url='customer:login')
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.total_price() for item in cart_items)
    return render(request, 'customer/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })

@login_required(login_url='customer:login')
def update_cart(request, pk):
    cart_item = get_object_or_404(CartItem, user=request.user, pk=pk)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
        return redirect('customer:view_cart')
    return render(request, 'customer/update_cart.html', {'cart_item': cart_item})

@login_required(login_url='customer:login')
def remove_from_cart(request, pk):
    cart_item = get_object_or_404(CartItem, user=request.user, pk=pk)
    cart_item.delete()
    messages.success(request, f'{cart_item.product.name} has been removed from your cart.')
    return redirect('customer:view_cart')


@login_required(login_url='customer:login')
def add_to_wishlist(request, pk):
    product = get_object_or_404(Product, id=pk)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f'{product.name} has been added to your wishlist.')
    else:
        messages.info(request, f'{product.name} is already in your wishlist.')
    return redirect(request.META.get('HTTP_REFERER', 'customer:product_detail'), pk=pk)

@login_required(login_url='customer:login')
def remove_from_wishlist(request, pk):
    product = get_object_or_404(Product, id=pk)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f'{product.name} has been removed from your wishlist.')
    return redirect(request.META.get('HTTP_REFERER', 'customer:wishlist'))

@login_required(login_url='customer:login')
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)

    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'customer/wishlist.html', context)



@login_required(login_url='customer:login')
def buy_now(request, pk):
    # Implement buy now functionality here
    return redirect('customer:home')


@login_required
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'Address added successfully.')
            return redirect('customer:list_addresses')
    else:
        form = AddressForm()
    return render(request, 'customer/add_address.html', {'form': form})

@login_required
def edit_address(request, pk):
    address = get_object_or_404(Address, pk=pk)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, 'Address updated successfully.')
            return redirect('customer:list_addresses')
    else:
        form = AddressForm(instance=address)
    return render(request, 'customer/edit_address.html', {'form': form})

@login_required
def list_addresses(request):
    addresses = Address.objects.filter(user=request.user)
    return render(request, 'customer/list_addresses.html', {'addresses': addresses})

# @login_required
# def checkout(request):
#     cart_items = CartItem.objects.filter(user=request.user)
#     addresses = Address.objects.filter(user=request.user)
#     if request.method == 'POST':
#         address_id = request.POST.get('address')
#         address = get_object_or_404(Address, id=address_id)
#         order = Order.objects.create(user=request.user, address=address, complete=False)
#         for item in cart_items:
#             OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity)
#             item.delete()
#         messages.success(request, 'Order has been placed successfully.')
#         return redirect('customer:order_confirmation', pk=order.id)
#     total_price = sum([item.total_price() for item in cart_items])
#     return render(request, 'customer/checkout.html', {'cart_items': cart_items, 'total_price': total_price, 'addresses': addresses})

@login_required(login_url='customer:login')
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    addresses = Address.objects.filter(user=request.user)
    total_price = sum(item.total_price() for item in cart_items)

    if request.method == 'POST':
        address_id = request.POST.get('address')
        address = get_object_or_404(Address, id=address_id, user=request.user)
        payment_form = PaymentForm(request.POST)
        
        if payment_form.is_valid():
            transaction_id = str(uuid.uuid4())  # Generate unique transaction ID
            order = Order.objects.create(
                user=request.user,
                address=address,
                complete=True,
                transaction_id=transaction_id
            )
            for item in cart_items:
                OrderItem.objects.create(
                    product=item.product,
                    order=order,
                    quantity=item.quantity,
                )
            cart_items.delete()
            messages.success(request, "Your order has been placed successfully!")
            return redirect('customer:order_confirmation', pk=order.pk)
        else:
            messages.error(request, "There was an error with your payment details. Please try again.")
    else:
        payment_form = PaymentForm()

    return render(request, 'customer/checkout.html', {
        'cart_items': cart_items,
        'addresses': addresses,
        'total_price': total_price,
        'payment_form': payment_form,
    })

@login_required(login_url='customer:login')
def order_confirmation(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'customer/order_confirmation.html', {'order': order})

@login_required(login_url='customer:login')
def orders(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-date_ordered')
    return render(request, 'customer/orders.html', {'orders': user_orders})

@login_required(login_url='customer:login')
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status == 'placed':
        order.status = 'user_cancelled'
        order.save()
        messages.success(request, 'Your order has been cancelled.')
    else:
        messages.error(request, 'You cannot cancel this order.')
    return redirect('customer:orders')

@login_required(login_url='customer:login')
def submit_review(request, order_item_id):
    order_item = get_object_or_404(OrderItem, id=order_item_id)
    product = order_item.product

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()
            messages.success(request, 'Your review has been submitted.')
            return redirect('customer:orders')
    else:
        form = ReviewForm()

    return render(request, 'customer/submit_review.html', {'form': form, 'product': product})


@login_required(login_url='customer:login')
def profile(request):
    addresses = Address.objects.filter(user=request.user)
    return render(request, 'customer/profile.html', {
        'user': request.user,
        'addresses': addresses,
    })

@login_required(login_url='customer:login')
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            address.save()
            messages.success(request, 'Address added successfully.')
            return redirect('customer:profile')
    else:
        form = AddressForm()
    return render(request, 'customer/add_address.html', {'form': form})

@login_required(login_url='customer:login')
def edit_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, 'Address updated successfully.')
            return redirect('customer:profile')
    else:
        form = AddressForm(instance=address)
    return render(request, 'customer/edit_address.html', {'form': form})

@login_required(login_url='customer:login')
def delete_address(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        address.delete()
        messages.success(request, 'Address deleted successfully.')
        return redirect('customer:profile')
    return render(request, 'customer/delete_address.html', {'address': address})