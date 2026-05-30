from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import *
from .forms import *


def home(request):
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id:
        products = products.filter(category_id=category_id)
    return render(request, 'home.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
    })


def stores_list(request):
    stores = Store.objects.all()
    return render(request, 'stores.html', {'stores': stores})


def store_detail(request, store_id):
    store = get_object_or_404(Store, id=store_id)
    products = store.products.all()
    is_owner = False
    if request.user.is_authenticated:
        try:
            seller = request.user.seller_profile
            is_owner = store.owner == seller
        except:
            pass
    return render(request, 'store_detail.html', {
        'store': store,
        'products': products,
        'is_owner': is_owner,
    })


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data['role']
            if role == 'seller':
                SellerProfile.objects.create(user=user)
            else:
                CustomerProfile.objects.create(user=user, phone='')
            login(request, user)
            return redirect('/')
    else:
        form = SignupForm()
    return render(request, 'registration/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('/')


@login_required
def seller_panel(request):
    try:
        seller = request.user.seller_profile
    except:
        messages.error(request, "You don't have a seller account.")
        return redirect('/')
    stores = seller.stores.all()
    return render(request, 'seller_panel.html', {'stores': stores})


@login_required
def create_store(request):
    try:
        seller = request.user.seller_profile
    except:
        return redirect('/')
    if request.method == 'POST':
        form = StoreForm(request.POST)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = seller
            store.save()
            return redirect('seller_panel')
    else:
        form = StoreForm()
    return render(request, 'create_store.html', {'form': form})


@login_required
def add_product(request, store_id):
    store = get_object_or_404(Store, id=store_id)
    try:
        seller = request.user.seller_profile
        if store.owner != seller:
            return redirect('/')
    except:
        return redirect('/')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            return redirect('store_detail', store_id=store.id)
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form, 'store': store})


@login_required
def customer_panel(request):
    try:
        customer = request.user.customer_profile
    except:
        messages.error(request, "You don't have a customer account.")
        return redirect('/')
    orders = customer.orders.all().order_by('-date')
    return render(request, 'customer_panel.html', {'customer': customer, 'orders': orders})


@login_required
def cart_view(request):
    try:
        customer = request.user.customer_profile
    except:
        return redirect('/')
    cart_items = customer.cart_items.all()
    total = sum(item.get_total() for item in cart_items)
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})


@login_required
def add_to_cart(request, product_id):
    try:
        customer = request.user.customer_profile
    except:
        messages.error(request, "Only customers can add to cart.")
        return redirect('/')
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(product=product, customer=customer)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'"{product.name}" added to cart.')
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def remove_from_cart(request, item_id):
    try:
        customer = request.user.customer_profile
    except:
        return redirect('/')
    item = get_object_or_404(CartItem, id=item_id, customer=customer)
    item.delete()
    return redirect('cart')


@login_required
def checkout(request):
    try:
        customer = request.user.customer_profile
    except:
        return redirect('/')
    cart_items = customer.cart_items.all()
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('cart')
    total = sum(item.get_total() for item in cart_items)
    if customer.balance < total:
        messages.error(request, f"Not enough balance. You need ${total} but have ${customer.balance}.")
        return redirect('cart')
    order = Order.objects.create(customer=customer, total_amount=total)
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
        item.product.store.balance += item.get_total()
        item.product.store.save()
        if item.product.stock >= item.quantity:
            item.product.stock -= item.quantity
            item.product.save()
    customer.balance -= total
    customer.save()
    cart_items.delete()
    return redirect('thank_you')


@login_required
def payment_view(request):
    try:
        customer = request.user.customer_profile
    except:
        return redirect('/')
    if request.method == 'POST':
        form = AddBalanceForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            customer.balance += amount
            customer.save()
            messages.success(request, f"${amount} added to your balance!")
            return redirect('customer_panel')
    else:
        form = AddBalanceForm()
    return render(request, 'payment.html', {'form': form})


@login_required
def thank_you(request):
    return render(request, 'thank_you.html')