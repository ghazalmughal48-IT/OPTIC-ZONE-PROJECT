from functools import wraps

from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.mongo_models import verify_password
from opticzone_backend.mongo_auth import MongoUser, login_admin, logout_admin, staff_required
from opticzone_backend.mongo_db import cart, contacts, orders, products, users, payments, utcnow


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        doc = users.find_one({'email': email, 'is_staff': True, 'is_active': True})
        if doc and verify_password(password, doc.get('password_hash')):
            login_admin(request, MongoUser(doc))
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid admin email or password.')
    return render(request, 'mongo_admin/login.html')


def admin_logout(request):
    logout_admin(request)
    return redirect('admin_login')


@staff_required
def dashboard(request):
    user_docs = list(users.find({}, {'password_hash': 0, 'password': 0}).sort('created_at', -1).limit(200))
    product_docs = list(products.find({}).sort('product_id', 1).limit(200))
    order_docs = list(orders.find({}).sort('created_at', -1).limit(200))
    contact_docs = list(contacts.find({}).sort('created_at', -1).limit(200))
    for doc in contact_docs:
        doc['id_str'] = str(doc.get('_id', ''))
    context = {
        'users': user_docs,
        'products': product_docs,
        'orders': order_docs,
        'contacts': contact_docs,
        'order_statuses': ['Processing', 'Delivered', 'Refund Requested', 'Refund Received', 'Cancelled'],
        'contact_statuses': ['unread', 'read', 'replied'],
        'counts': {
            'users': users.count_documents({}),
            'products': products.count_documents({}),
            'orders': orders.count_documents({}),
            'contacts': contacts.count_documents({}),
            'carts': cart.count_documents({}),
        },
    }
    return render(request, 'mongo_admin/dashboard.html', context)


@require_POST
@staff_required
def product_update(request):
    try:
        product_id = int(request.POST.get('product_id'))
        price = float(request.POST.get('price'))
        stock = int(request.POST.get('stock'))
        if price < 0:
            raise ValueError('Price cannot be negative.')
        if stock < 0 or stock > 100:
            raise ValueError('Stock must be between 0 and 100.')
        result = products.update_one(
            {'product_id': product_id},
            {'$set': {'price': price, 'stock': stock, 'updated_at': utcnow()}},
        )
        messages.success(request, f'Product {product_id} updated.' if result.matched_count else f'Product {product_id} not found.')
    except Exception as exc:
        messages.error(request, f'Product update failed: {exc}')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def product_delete(request):
    try:
        product_id = int(request.POST.get('product_id'))
        result = products.delete_one({'product_id': product_id})
        messages.success(request, f'Product {product_id} deleted.') if result.deleted_count else messages.error(request, 'Product not found.')
    except Exception as exc:
        messages.error(request, f'Product delete failed: {exc}')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def order_status(request):
    order_id = request.POST.get('order_id', '').strip()
    status = request.POST.get('status', '').strip()
    allowed = {'Processing', 'Delivered', 'Refund Requested', 'Refund Received', 'Cancelled'}
    if status not in allowed:
        messages.error(request, 'Invalid order status.')
    else:
        result = orders.update_one({'order_id': order_id}, {'$set': {'order_status': status, 'updated_at': utcnow()}})
        messages.success(request, f'Order {order_id} updated.') if result.matched_count else messages.error(request, 'Order not found.')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def payment_confirm(request):
    order_id = request.POST.get('order_id', '').strip()
    action = request.POST.get('payment_action', '').strip()

    order = orders.find_one({'order_id': order_id})
    if not order:
        messages.error(request, 'Order not found.')
        return redirect('admin_dashboard')

    current_status = order.get('payment_status')

    if action == 'confirm':
        if current_status != 'Payment Submitted':
            messages.error(request, 'This payment is not waiting for verification.')
            return redirect('admin_dashboard')

        orders.update_one(
            {'order_id': order_id},
            {
                '$set': {
                    'payment_status': 'Paid',
                    'payment_verified_by': request.admin_user.email,
                    'payment_verified_at': utcnow(),
                    'updated_at': utcnow(),
                }
            }
        )
        payments.update_one(
            {'order_id': order_id},
            {'$set': {
                'status': 'Paid',
                'payment_verified_by': request.admin_user.email,
                'payment_verified_at': utcnow(),
                'updated_at': utcnow(),
            }}
        )
        messages.success(request, f'Payment for {order_id} confirmed.')

    elif action == 'reject':
        if current_status != 'Payment Submitted':
            messages.error(request, 'This payment is not waiting for verification.')
            return redirect('admin_dashboard')

        # Return reserved stock exactly once when a payment proof is rejected.
        if order.get('stock_reserved') and not order.get('stock_restored'):
            for item in order.get('items', []):
                products.update_one(
                    {'product_id': item.get('product_id')},
                    {
                        '$inc': {'stock': int(item.get('qty', 0))},
                        '$set': {'updated_at': utcnow()},
                    }
                )

        orders.update_one(
            {'order_id': order_id},
            {
                '$set': {
                    'payment_status': 'Payment Rejected',
                    'order_status': 'Cancelled',
                    'stock_restored': True,
                    'updated_at': utcnow(),
                }
            }
        )
        payments.update_one(
            {'order_id': order_id},
            {'$set': {
                'status': 'Payment Rejected',
                'updated_at': utcnow(),
            }}
        )
        messages.warning(
            request,
            f'Payment for {order_id} rejected and reserved stock restored.'
        )

    else:
        messages.error(request, 'Invalid payment action.')

    return redirect('admin_dashboard')


@require_POST
@staff_required
def order_delete(request):
    order_id = request.POST.get('order_id', '').strip()
    result = orders.delete_one({'order_id': order_id})
    messages.success(request, f'Order {order_id} deleted.') if result.deleted_count else messages.error(request, 'Order not found.')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def user_toggle(request):
    try:
        user_id = int(request.POST.get('user_id'))
        doc = users.find_one({'django_user_id': user_id})
        if not doc:
            raise ValueError('User not found.')
        if doc.get('is_staff'):
            raise ValueError('Admin/staff accounts cannot be disabled here.')
        new_state = not bool(doc.get('is_active', True))
        users.update_one({'django_user_id': user_id}, {'$set': {'is_active': new_state, 'updated_at': utcnow()}})
        messages.success(request, f'User {user_id} is now {"active" if new_state else "disabled"}.')
    except Exception as exc:
        messages.error(request, str(exc))
    return redirect('admin_dashboard')


@require_POST
@staff_required
def user_delete(request):
    try:
        user_id = int(request.POST.get('user_id'))
        doc = users.find_one({'django_user_id': user_id})
        if not doc:
            raise ValueError('User not found.')
        if doc.get('is_staff') or user_id == request.user.id:
            raise ValueError('Admin accounts cannot be deleted from this panel.')
        users.delete_one({'django_user_id': user_id})
        cart.delete_one({'django_user_id': user_id})
        messages.success(request, f'User {user_id} deleted. Their cart was also removed.')
    except Exception as exc:
        messages.error(request, str(exc))
    return redirect('admin_dashboard')


@require_POST
@staff_required
def contact_status(request):
    from bson import ObjectId
    try:
        contact_id = ObjectId(request.POST.get('contact_id'))
        status = request.POST.get('status', 'read')
        if status not in {'unread', 'read', 'replied'}:
            raise ValueError('Invalid contact status.')
        contacts.update_one({'_id': contact_id}, {'$set': {'status': status, 'updated_at': utcnow()}})
        messages.success(request, 'Contact status updated.')
    except Exception as exc:
        messages.error(request, f'Contact update failed: {exc}')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def contact_reply(request):
    from bson import ObjectId
    try:
        contact_id = ObjectId(request.POST.get('contact_id'))
        reply = request.POST.get('reply', '').strip()
        if not reply:
            raise ValueError('Reply cannot be empty.')
        contact = contacts.find_one({'_id': contact_id})
        if not contact:
            raise ValueError('Message not found.')
        recipient = contact.get('email', '').strip()
        if not recipient:
            raise ValueError('This message has no email address.')

        # Keep a MongoDB copy even when SMTP is not configured.
        replies = list(contact.get('replies', []))
        replies.append({'message': reply, 'admin_email': request.admin_user.email, 'created_at': utcnow()})
        contacts.update_one(
            {'_id': contact_id},
            {'$set': {'replies': replies, 'admin_reply': reply, 'status': 'replied', 'updated_at': utcnow()}},
        )

        # If SMTP settings are configured, also send the reply to the customer.
        from django.conf import settings
        if getattr(settings, 'EMAIL_HOST', ''):
            send_mail(
                subject=f"Re: {contact.get('subject') or 'OpticZone message'}",
                message=reply,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
                recipient_list=[recipient],
                fail_silently=False,
            )
            messages.success(request, f'Reply saved and emailed to {recipient}.')
        else:
            messages.success(request, 'Reply saved in MongoDB. SMTP is not configured, so no email was sent.')
    except Exception as exc:
        messages.error(request, f'Reply failed: {exc}')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def contact_delete(request):
    from bson import ObjectId
    try:
        contact_id = ObjectId(request.POST.get('contact_id'))
        result = contacts.delete_one({'_id': contact_id})
        messages.success(request, 'Message deleted.') if result.deleted_count else messages.error(request, 'Message not found.')
    except Exception as exc:
        messages.error(request, f'Message delete failed: {exc}')
    return redirect('admin_dashboard')


@require_POST
@staff_required
def cart_delete(request):
    try:
        user_id = int(request.POST.get('user_id'))
        result = cart.delete_one({'django_user_id': user_id})
        messages.success(request, f'Cart for user {user_id} deleted.') if result.deleted_count else messages.error(request, 'Cart not found.')
    except Exception as exc:
        messages.error(request, f'Cart delete failed: {exc}')
    return redirect('admin_dashboard')
