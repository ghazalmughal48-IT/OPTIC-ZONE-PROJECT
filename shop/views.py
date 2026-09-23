import os
import json
from decimal import Decimal
from datetime import datetime, timezone
from uuid import uuid4

from django.conf import settings
from django.shortcuts import redirect, render
from django.http import JsonResponse
from django.contrib import messages
from .forms import SignUpForm
from accounts.mongo_models import hash_password, next_user_id, verify_password
from opticzone_backend.mongo_auth import login_required, login_user, logout_user
from opticzone_backend.mongo_db import (
    users as mongo_users,
    products as mongo_products,
    orders as mongo_orders,
    contacts as mongo_contacts,
    cart as mongo_cart,
    checkout_sessions,
    payments,
    utcnow,
)

GLASSES_PRODUCTS = [
    {'product_id': 101, 'name': 'Classic Black Frame', 'price': 2500, 'image': '/files/White Bg/1.jpg', 'overlay': '/files/overlays/1.png', 'stock': 20},
    {'product_id': 102, 'name': 'Black Wooden Style', 'price': 3200, 'image': '/files/White Bg/2.jpg', 'overlay': '/files/overlays/2.png', 'stock': 20},
    {'product_id': 103, 'name': 'Round Platinium Frame', 'price': 4000, 'image': '/files/White Bg/3.jpg', 'overlay': '/files/overlays/3.png', 'stock': 20},
    {'product_id': 104, 'name': 'Aura Farm Glasses', 'price': 2800, 'image': '/files/White Bg/4.jpg', 'overlay': '/files/overlays/4.png', 'stock': 20},
    {'product_id': 105, 'name': 'Aviator Black', 'price': 3500, 'image': '/files/White Bg/5.jpg', 'overlay': '/files/overlays/5.png', 'stock': 20},
    {'product_id': 106, 'name': 'Tortoise Shell', 'price': 3800, 'image': '/files/White Bg/6.jpg', 'overlay': '/files/overlays/6.png', 'stock': 20},
    {'product_id': 107, 'name': 'Black Cat Eye', 'price': 2200, 'image': '/files/White Bg/7.jpg', 'overlay': '/files/overlays/7.png', 'stock': 20},
    {'product_id': 108, 'name': 'Full Rim Black', 'price': 1800, 'image': '/files/White Bg/8.jpg', 'overlay': '/files/overlays/8.png', 'stock': 20},
    {'product_id': 109, 'name': 'Half Rim Brown', 'price': 2100, 'image': '/files/White Bg/9.jpg', 'overlay': '/files/overlays/9.png', 'stock': 20},
    {'product_id': 110, 'name': 'Slim Metal Frame', 'price': 4500, 'image': '/files/White Bg/10.jpg', 'overlay': '/files/overlays/10.png', 'stock': 20},
    {'product_id': 111, 'name': 'Square Black Frame', 'price': 2700, 'image': '/files/White Bg/11.jpg', 'overlay': '/files/overlays/11.png', 'stock': 20},
    {'product_id': 112, 'name': 'Oval Rose Gold', 'price': 3900, 'image': '/files/White Bg/12.jpg', 'overlay': '/files/overlays/12.png', 'stock': 20},
    {'product_id': 113, 'name': 'Rectangular Transparent', 'price': 2300, 'image': '/files/White Bg/13.jpg', 'overlay': '/files/overlays/13.png', 'stock': 20},
    {'product_id': 114, 'name': 'Brown Edge Frame', 'price': 1500, 'image': '/files/White Bg/14.jpg', 'overlay': '/files/overlays/14.png', 'stock': 20},
    {'product_id': 115, 'name': 'Titanium Lightweight', 'price': 6000, 'image': '/files/White Bg/15.jpg', 'overlay': '/files/overlays/15.png', 'stock': 20},
]

LENSES_PRODUCTS = [
    {'product_id': 201, 'name': 'Daily Clear Lens', 'price': 1200, 'image': '/files/lenses/1.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 202, 'name': 'Monthly Green Lens', 'price': 1500, 'image': '/files/lenses/2.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Green'},
    {'product_id': 203, 'name': 'Blue Color Lens', 'price': 1800, 'image': '/files/lenses/3.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Blue'},
    {'product_id': 204, 'name': 'Green Hazel Lens', 'price': 1600, 'image': '/files/lenses/4.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Hazel Green'},
    {'product_id': 205, 'name': 'Grey Toric Lens', 'price': 2000, 'image': '/files/lenses/5.jpg', 'stock': 50, 'type': 'monthly', 'color': 'Grey'},
    {'product_id': 206, 'name': 'Golden Cosmetic Lens', 'price': 1400, 'image': '/files/lenses/6.jpg', 'stock': 50, 'type': 'daily', 'color': 'Golden'},
    {'product_id': 207, 'name': 'Honey Color Lens', 'price': 1700, 'image': '/files/lenses/7.jpg', 'stock': 50, 'type': 'daily', 'color': 'Honey'},
    {'product_id': 208, 'name': 'Red Fantasy Lens', 'price': 1900, 'image': '/files/lenses/8.jpg', 'stock': 50, 'type': 'daily', 'color': 'Red'},
    {'product_id': 209, 'name': 'Extended Wear Lens', 'price': 2200, 'image': '/files/lenses/9.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 210, 'name': 'Astigmatism Lens', 'price': 2400, 'image': '/files/lenses/10.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 211, 'name': 'Multifocal Lens', 'price': 2800, 'image': '/files/lenses/11.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 212, 'name': 'UV Protection Lens', 'price': 1600, 'image': '/files/lenses/12.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 213, 'name': 'Silicon Hydrogel', 'price': 2100, 'image': '/files/lenses/13.jpg', 'stock': 50, 'type': 'daily', 'color': 'Clear'},
    {'product_id': 214, 'name': 'Weekly Disposable', 'price': 1300, 'image': '/files/lenses/14.jpg', 'stock': 50, 'type': 'weekly', 'color': 'Clear'},
    {'product_id': 215, 'name': 'Ocean Green Lens', 'price': 1850, 'image': '/files/lenses/15.jpg', 'stock': 50, 'type': 'daily', 'color': 'Green'},
]


def ensure_product_catalog():
    """Create/update only the real OpticZone catalog; never create fake users/orders."""
    for p in GLASSES_PRODUCTS + LENSES_PRODUCTS:
        category = 'glasses' if p['product_id'] < 200 else 'lenses'
        doc = dict(p)
        doc['category'] = category
        doc.setdefault('created_at', utcnow())
        # Keep existing live stock. Only insert the initial stock on first creation.
        mongo_products.update_one(
            {'product_id': p['product_id']},
            {'$set': {k: v for k, v in doc.items() if k not in {'stock', 'created_at'}},
             '$setOnInsert': {'stock': p['stock'], 'created_at': doc['created_at']}},
            upsert=True,
        )


def _serialize(doc):
    if not doc:
        return doc
    out = dict(doc)
    if '_id' in out:
        out['_id'] = str(out['_id'])
    for key in ('created_at', 'updated_at'):
        if hasattr(out.get(key), 'isoformat'):
            out[key] = out[key].isoformat()
    return out


def _mongo_user(user):
    return mongo_users.find_one({'django_user_id': int(user.id)}) if user and user.id is not None else None


def home(request):
    return render(request, 'home.html')


def glasses(request):
    ensure_product_catalog()
    products = list(mongo_products.find({'category': 'glasses'}, {'_id': 0}).sort('product_id', 1))
    return render(request, 'glasses.html', {'products': products})


def lenses(request):
    ensure_product_catalog()
    products = list(mongo_products.find({'category': 'lenses'}, {'_id': 0}).sort('product_id', 1))
    return render(request, 'lenses.html', {'products': products})


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        if not name or not email or not message:
            messages.error(request, 'Please fill in all required fields.')
        else:
            mongo_contacts.insert_one({'name': name, 'email': email, 'subject': subject, 'message': message, 'status': 'unread', 'created_at': utcnow()})
            messages.success(request, 'Your message has been sent successfully.')
            return redirect('contact')
    return render(request, 'contact.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        user_doc = mongo_users.find_one({'email': email}) if email and password else None
        if user_doc and user_doc.get('is_active', True) and verify_password(password, user_doc.get('password_hash')):
            # Legacy records without a password_hash must be re-registered or migrated
            # from the old SQLite database before they can authenticate here.
            from opticzone_backend.mongo_auth import MongoUser
            login_user(request, MongoUser(user_doc))
            messages.success(request, 'Welcome back!')
            return redirect('home')
        messages.error(request, 'Invalid email or password.')
    return render(request, 'login.html')


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            now = utcnow()
            user_doc = {
                'django_user_id': next_user_id(),
                'username': data['username'],
                'name': data['full_name'],
                'first_name': data['full_name'],
                'last_name': '',
                'email': data['email'],
                'phone': data['phone'],
                'address': data['address'],
                'password_hash': hash_password(data['password1']),
                'role': 'user',
                'is_staff': False,
                'is_superuser': False,
                'is_active': True,
                'created_at': now,
                'updated_at': now,
            }
            result = mongo_users.insert_one(user_doc)
            user_doc['_id'] = result.inserted_id
            from opticzone_backend.mongo_auth import MongoUser
            login_user(request, MongoUser(user_doc))
            messages.success(request, 'Account created successfully. Welcome!')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'signup.html', {'form': form})


def logout_view(request):
    logout_user(request)
    return redirect('home')


@login_required
def cart_get(request):
    doc = mongo_cart.find_one({'django_user_id': request.user.id}) or {'items': []}
    return JsonResponse({'items': doc.get('items', [])})


@login_required
def cart_add(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body)
        name = str(data.get('name', '')).strip()
        product = mongo_products.find_one({'name': name})
        if not product:
            return JsonResponse({'error': 'Product not found'}, status=404)
        if product.get('stock', 0) < 1:
            return JsonResponse({'error': 'Product is out of stock'}, status=400)
        doc = mongo_cart.find_one({'django_user_id': request.user.id}) or {'django_user_id': request.user.id, 'items': []}
        items = doc.get('items', [])
        existing = next((x for x in items if x.get('product_id') == product['product_id']), None)
        current_qty = int(existing.get('qty', 0)) if existing else 0
        if current_qty + 1 > int(product.get('stock', 0)):
            return JsonResponse({'error': 'Requested quantity exceeds available stock'}, status=400)
        if existing:
            existing['qty'] = current_qty + 1
        else:
            items.append({'product_id': product['product_id'], 'name': product['name'], 'price': product['price'], 'image': product['image'], 'qty': 1})
        mongo_cart.update_one({'django_user_id': request.user.id}, {'$set': {'items': items, 'updated_at': utcnow()}}, upsert=True)
        return JsonResponse({'success': True, 'items': items})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def cart_update(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body)
        product_id = int(data.get('product_id'))
        qty = int(data.get('qty'))
        doc = mongo_cart.find_one({'django_user_id': request.user.id}) or {'items': []}
        items = doc.get('items', [])
        if qty <= 0:
            items = [x for x in items if x.get('product_id') != product_id]
        else:
            product = mongo_products.find_one({'product_id': product_id})
            if not product:
                return JsonResponse({'error': 'Product not found'}, status=404)
            if qty > int(product.get('stock', 0)):
                return JsonResponse({'error': 'Quantity exceeds stock'}, status=400)
            found = False
            for item in items:
                if item.get('product_id') == product_id:
                    item['qty'] = qty
                    item['price'] = product['price']
                    item['name'] = product['name']
                    item['image'] = product['image']
                    found = True
                    break
            if not found:
                items.append({'product_id': product_id, 'name': product['name'], 'price': product['price'], 'image': product['image'], 'qty': qty})
        mongo_cart.update_one({'django_user_id': request.user.id}, {'$set': {'items': items, 'updated_at': utcnow()}}, upsert=True)
        return JsonResponse({'success': True, 'items': items})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def cart_remove(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body)
        product_id = int(data.get('product_id'))
        mongo_cart.update_one({'django_user_id': request.user.id}, {'$pull': {'items': {'product_id': product_id}}, '$set': {'updated_at': utcnow()}})
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def cart_clear(request):
    mongo_cart.update_one({'django_user_id': request.user.id}, {'$set': {'items': [], 'updated_at': utcnow()}}, upsert=True)
    return JsonResponse({'success': True})


@login_required
def create_manual_checkout(request):
    """Create a manual-payment checkout draft and open the payment-proof page."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request'}, status=405)

    try:
        ensure_product_catalog()
        data = json.loads(request.body)
        raw_items = data.get('items', [])
        normalized_items = []
        total = Decimal('0')

        for item in raw_items:
            if not isinstance(item, dict):
                continue

            product_id = item.get('product_id')
            if product_id is None:
                product = mongo_products.find_one(
                    {'name': str(item.get('name', '')).strip()}
                )
            else:
                product = mongo_products.find_one(
                    {'product_id': int(product_id)}
                )

            if not product:
                return JsonResponse(
                    {'error': f"Product not found: {item.get('name', '')}"},
                    status=400
                )

            qty = int(item.get('qty') or item.get('quantity') or 1)

            if qty <= 0:
                return JsonResponse({'error': 'Invalid quantity'}, status=400)

            if qty > int(product.get('stock', 0)):
                return JsonResponse(
                    {'error': f"Not enough stock for {product['name']}"},
                    status=400
                )

            price = Decimal(str(product['price']))
            normalized_items.append({
                'product_id': product['product_id'],
                'name': product['name'],
                'qty': qty,
                'price': float(price),
                'image': product.get('image', ''),
            })
            total += price * qty

        if not normalized_items or total <= 0:
            return JsonResponse(
                {'error': 'No valid items in cart'},
                status=400
            )

        checkout_id = f"OZ-PAY-{uuid4().hex[:12].upper()}"

        checkout_sessions.insert_one({
            'manual_checkout_id': checkout_id,
            'django_user_id': request.user.id,
            'items': normalized_items,
            'total_amount': float(total),
            'phone': str(data.get('phone', '')).strip(),
            'address': str(data.get('address', '')).strip(),
            'status': 'awaiting_payment',
            'created_at': utcnow(),
        })

        return JsonResponse({
            'success': True,
            'url': f'/manual-payment/?checkout_id={checkout_id}',
        })

    except Exception as e:
        print('MANUAL CHECKOUT ERROR:', str(e))
        return JsonResponse(
            {'error': f'Checkout failed: {str(e)}'},
            status=400
        )


@login_required
def manual_payment(request):
    checkout_id = request.GET.get('checkout_id', '').strip()

    draft = checkout_sessions.find_one({
        'manual_checkout_id': checkout_id,
        'django_user_id': request.user.id,
        'status': 'awaiting_payment',
    })

    if not draft:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Payment session nahi mili ya already submit ho chuki hai.',
        })

    return render(request, 'manual_payment.html', {
        'checkout': draft,
        'checkout_id': checkout_id,
    })


@login_required
def submit_manual_payment(request):
    if request.method != 'POST':
        return redirect('home')

    checkout_id = request.POST.get('checkout_id', '').strip()
    payment_method = request.POST.get('payment_method', '').strip()
    phone = request.POST.get('phone', '').strip()
    address = request.POST.get('address', '').strip()
    screenshot = request.FILES.get('payment_screenshot')

    if payment_method not in {'EasyPaisa', 'JazzCash'}:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Please select EasyPaisa or JazzCash.',
        })

    if not phone or not address:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Phone aur delivery address required hai.',
        })

    if not screenshot:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Payment screenshot upload karna required hai.',
        })

    if screenshot.content_type not in {'image/jpeg', 'image/png', 'image/webp'}:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Sirf JPG, PNG ya WEBP screenshot upload karein.',
        })

    if screenshot.size > 5 * 1024 * 1024:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Screenshot maximum 5MB ka ho sakta hai.',
        })

    draft = checkout_sessions.find_one({
        'manual_checkout_id': checkout_id,
        'django_user_id': request.user.id,
        'status': 'awaiting_payment',
    })

    if not draft:
        return render(request, 'payment_success.html', {
            'success': False,
            'message': 'Payment session nahi mili ya already submit ho chuki hai.',
        })

    try:
        upload_dir = os.path.join(
            settings.BASE_DIR,
            'files',
            'payment_screenshots'
        )
        os.makedirs(upload_dir, exist_ok=True)

        extension = os.path.splitext(screenshot.name)[1].lower()
        filename = f"{checkout_id}{extension}"
        screenshot_path = os.path.join(upload_dir, filename)

        with open(screenshot_path, 'wb+') as destination:
            for chunk in screenshot.chunks():
                destination.write(chunk)

        screenshot_url = f'/files/payment_screenshots/{filename}'
        items = draft.get('items', [])

        # Reserve stock when payment proof is submitted. This prevents
        # another customer from buying the same stock while admin verifies.
        decremented = []
        for item in items:
            result = mongo_products.update_one(
                {
                    'product_id': item['product_id'],
                    'stock': {'$gte': int(item['qty'])},
                },
                {
                    '$inc': {'stock': -int(item['qty'])},
                    '$set': {'updated_at': utcnow()},
                },
            )
            if result.modified_count != 1:
                raise ValueError(f"Not enough stock for {item['name']}")
            decremented.append(item)

        order_id = f"OZ-{uuid4().hex[:12].upper()}"
        full_name = request.user.get_full_name() or request.user.username

        order = {
            'order_id': order_id,
            'django_user_id': request.user.id,
            'username': request.user.username,
            'full_name': full_name,
            'email': request.user.email,
            'phone': phone,
            'address': address,
            'items': items,
            'total_amount': float(draft['total_amount']),
            'payment_method': payment_method,
            'payment_status': 'Payment Submitted',
            'order_status': 'Processing',
            'payment_screenshot': screenshot_url,
            'stock_reserved': True,
            'stock_restored': False,
            'manual_checkout_id': checkout_id,
            'created_at': utcnow(),
            'user_removed': False,
        }

        mongo_orders.insert_one(order)

        payments.insert_one({
            'manual_checkout_id': checkout_id,
            'order_id': order_id,
            'django_user_id': request.user.id,
            'amount': float(draft['total_amount']),
            'payment_method': payment_method,
            'screenshot': screenshot_url,
            'status': 'Payment Submitted',
            'created_at': utcnow(),
        })

        checkout_sessions.update_one(
            {'manual_checkout_id': checkout_id},
            {
                '$set': {
                    'status': 'payment_submitted',
                    'order_id': order_id,
                    'payment_method': payment_method,
                    'payment_screenshot': screenshot_url,
                    'completed_at': utcnow(),
                }
            },
        )

        mongo_cart.update_one(
            {'django_user_id': request.user.id},
            {'$set': {'items': [], 'updated_at': utcnow()}},
            upsert=True,
        )

        return render(request, 'payment_success.html', {
            'success': True,
            'payment_submitted': True,
            'order_id': order_id,
            'message': (
                'Payment proof admin ko successfully send ho gaya hai. '
                'Admin screenshot verify karke payment confirm karega.'
            ),
        })

    except Exception as e:
        for item in decremented:
            mongo_products.update_one(
                {'product_id': item['product_id']},
                {'$inc': {'stock': int(item['qty'])}},
            )

        print('MANUAL ORDER ERROR:', e)
        return render(request, 'payment_success.html', {
            'success': False,
            'message': f'Order save nahi ho saka: {e}',
        })


@login_required
def remove_order(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request method.'}, status=405)
    try:
        data = json.loads(request.body)
        order_id = str(data.get('order_id', '')).strip()
        order = mongo_orders.find_one({'order_id': order_id, 'django_user_id': request.user.id})
        if not order:
            return JsonResponse({'success': False, 'message': 'Order nahin mila.'}, status=404)
        # Do not delete real sales records. Hide them from this user's history.
        mongo_orders.update_one({'_id': order['_id']}, {'$set': {'user_removed': True, 'updated_at': utcnow()}})
        return JsonResponse({'success': True, 'message': 'Order removed from your order history.'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


@login_required
def order_count(request):
    return JsonResponse({'count': mongo_orders.count_documents({'django_user_id': request.user.id, 'user_removed': {'$ne': True}})})


@login_required
def user_orders(request):
    docs = mongo_orders.find({'django_user_id': request.user.id, 'user_removed': {'$ne': True}}).sort('created_at', -1)
    orders_data = []
    for order in docs:
        created = order.get('created_at')
        date = created.astimezone(timezone.utc).strftime('%d %b %Y, %I:%M %p') if hasattr(created, 'astimezone') else ''
        orders_data.append({'id': order.get('order_id'), 'items': order.get('items', []), 'full_name': order.get('full_name'), 'email': order.get('email'), 'phone': order.get('phone'), 'address': order.get('address'), 'total_amount': float(order.get('total_amount', 0)), 'payment_method': order.get('payment_method'), 'payment_status': order.get('payment_status'), 'order_status': order.get('order_status'), 'date': date})
    return JsonResponse({'orders': orders_data})
