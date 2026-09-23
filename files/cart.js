// ===== OPTICZONE CART SYSTEM - MONGODB BACKED =====

let serverCartCache = [];

function getCartKey() {
  if (window.OPTICZONE_AUTH && window.OPTICZONE_USER_ID) return 'opticzone_cart_user_' + window.OPTICZONE_USER_ID;
  return 'opticzone_cart_guest';
}

function getCart() {
  return window.OPTICZONE_AUTH ? serverCartCache : JSON.parse(localStorage.getItem(getCartKey()) || '[]');
}

function getCSRFToken() {
  const name = 'csrftoken=';
  const c = document.cookie.split(';').map(s => s.trim()).find(s => s.startsWith(name));
  return c ? c.substring(name.length) : '';
}

async function loadServerCart() {
  if (!window.OPTICZONE_AUTH) return;
  try {
    const r = await fetch('/cart/');
    if (!r.ok) return;
    const data = await r.json();
    serverCartCache = data.items || [];
    updateCartBadge();
    if (document.getElementById('cartSidebar')?.classList.contains('open')) renderCartSidebar();
  } catch (e) { console.error('Cart load error:', e); }
}

function saveCart(cart) {
  if (window.OPTICZONE_AUTH) {
    serverCartCache = cart;
    updateCartBadge();
    return;
  }
  localStorage.setItem(getCartKey(), JSON.stringify(cart));
  updateCartBadge();
}

async function clearCart() {
  if (window.OPTICZONE_AUTH) {
    try { await fetch('/cart/clear/', { method: 'POST', headers: { 'X-CSRFToken': getCSRFToken() } }); } catch (e) { console.error(e); }
    serverCartCache = [];
  } else {
    localStorage.removeItem(getCartKey());
    localStorage.removeItem('opticzone_cart_guest');
  }
  updateCartBadge();
  renderCartSidebar();
}

function updateCartBadge() {
  const cart = getCart();
  const total = cart.reduce((sum, item) => sum + Number(item.qty || 0), 0);
  document.querySelectorAll('.cart-badge').forEach(b => { b.textContent = total; b.style.display = total > 0 ? 'flex' : 'none'; });
}

async function addToCart(name, price, image) {
  if (window.OPTICZONE_AUTH) {
    try {
      const r = await fetch('/cart/add/', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRFToken() }, body: JSON.stringify({ name, price, image }) });
      const data = await r.json();
      if (!r.ok) { showToast('❌ ' + (data.error || 'Product is not added into cart yet.')); return; }
      serverCartCache = data.items || [];
      updateCartBadge();
      showToast(`✅ "${name}" Added to Cart!`);
    } catch (e) { showToast('❌ Cart is not connected with server.'); }
    return;
  }
  const cart = getCart();
  const existing = cart.find(i => i.name === name);
  if (existing) existing.qty += 1; else cart.push({ name, price, image, qty: 1 });
  saveCart(cart);
  showToast(`✅ "${name}" Added to Cart!`);
}

function showToast(msg) {
  let toast = document.getElementById('cartToast');
  if (!toast) { toast = document.createElement('div'); toast.id = 'cartToast'; toast.style.cssText = 'position:fixed;bottom:30px;left:50%;transform:translateX(-50%);background:#1a1a2e;color:white;padding:12px 24px;border-radius:8px;font-size:15px;z-index:9999;box-shadow:0 4px 20px rgba(0,0,0,.3);transition:opacity .3s;opacity:0;white-space:nowrap;'; document.body.appendChild(toast); }
  toast.textContent = msg; toast.style.opacity = '1'; clearTimeout(toast._timer); toast._timer = setTimeout(() => toast.style.opacity = '0', 2500);
}

function openProductDetail(name, price, image, rating) {
  document.getElementById('pdName').textContent = name;
  document.getElementById('pdPrice').textContent = 'Rs. ' + Number(price).toLocaleString();
  document.getElementById('pdImage').src = image; document.getElementById('pdImage').alt = name;
  document.getElementById('pdBuyNow').onclick = async () => {
    document.getElementById('productDetailModal').classList.remove('open');
    currentCheckoutItems = [{ name, price, image, qty: 1 }];
    await startCheckout(currentCheckoutItems);
  };
  document.getElementById('pdAddCart').onclick = () => addToCart(name, price, image);
  document.getElementById('productDetailModal').classList.add('open');
}
function closeProductDetail() { document.getElementById('productDetailModal').classList.remove('open'); }

let currentCheckoutItems = [];
function openPaymentModal(productName, productPrice) {
  document.getElementById('payProductName').textContent = productName;
  document.getElementById('payProductPrice').textContent = 'Rs. ' + Number(productPrice).toLocaleString();
  ['shipCountry', 'shipAddress', 'shipPhone'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  document.getElementById('paymentModal')?.classList.add('open');
}

function closePaymentModal() {
  document.getElementById('paymentModal')?.classList.remove('open');
}

async function confirmPayment() {
  const country = document.getElementById('shipCountry')?.value.trim() || '';
  const phone = document.getElementById('shipPhone')?.value.trim() || '';
  const address = document.getElementById('shipAddress')?.value.trim() || '';

  if (!currentCheckoutItems.length) {
    alert('Koi product checkout ke liye select nahi hua.');
    return;
  }

  if (!country || !phone || !address) {
    alert('Please enter Country, Phone and Complete Address.');
    return;
  }

  closePaymentModal();
  await startCheckout(currentCheckoutItems, phone, address);
}

async function startCheckout(items, phone = '', address = '') {
  if (!window.OPTICZONE_AUTH) {
    alert('First you have to log in before Checkout.');
    return;
  }

  try {
    const r = await fetch('/create-manual-checkout/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCSRFToken()
      },
      body: JSON.stringify({ items, phone, address })
    });

    const data = await r.json();

    if (data.url) {
      window.location.href = data.url;
    } else {
      alert(data.error || 'Checkout failed');
    }
  } catch (e) {
    console.error(e);
    alert('Checkout cannot be started. Please try again.');
  }
}

function updateOrdersBadge() {
  if (!window.OPTICZONE_AUTH) { document.querySelectorAll('.orders-badge').forEach(b => { b.textContent = '0'; b.style.display = 'none'; }); return; }
  fetch('/orders/count/').then(r => r.json()).then(data => document.querySelectorAll('.orders-badge').forEach(b => { b.textContent = data.count || 0; b.style.display = (data.count || 0) > 0 ? 'flex' : 'none'; })).catch(() => { });
}
function openOrders() { renderOrdersSidebar(); document.getElementById('ordersSidebar').classList.add('open'); document.getElementById('ordersOverlay').style.display = 'block'; }
function closeOrders() { document.getElementById('ordersSidebar').classList.remove('open'); document.getElementById('ordersOverlay').style.display = 'none'; }
async function renderOrdersSidebar() {
  const container = document.getElementById('ordersItems');
  if (!window.OPTICZONE_AUTH) { container.innerHTML = '<p style="text-align:center;color:#888;padding:30px 0;">You Have to Log In first for Viewing Orders 🔒</p>'; return; }
  try {
    const data = await (await fetch('/orders/')).json(); const orders = data.orders || [];
    if (!orders.length) { container.innerHTML = '<p style="text-align:center;color:#888;padding:30px 0;">You did not order yet📦</p>'; updateOrdersBadge(); return; }
    container.innerHTML = orders.map(order => { const itemsHtml = (order.items || []).map(it => `<div style="font-size:13px;color:#555;">${it.name} ${it.qty > 1 ? '× ' + it.qty : ''}</div>`).join(''); const status = order.payment_status || 'Pending'; const orderStatus = order.order_status || 'Processing'; return `<div style="padding:14px 0;border-bottom:1px solid #eee;"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><span style="font-weight:700;color:#1a1a2e;font-size:14px;">${order.id}</span><span style="color:#e94560;font-weight:700;">Rs. ${Number(order.total_amount || 0).toLocaleString()}</span></div><div style="margin-bottom:6px;">${itemsHtml}</div><div style="font-size:12px;color:#888;margin-bottom:2px;">📅 ${order.date}</div><div style="font-size:12px;color:#e94560;margin-bottom:2px;font-weight:700;">📦 Order: ${orderStatus}</div><div style="font-size:12px;color:#2e7d32;margin-bottom:2px;font-weight:700;">💳 Payment: ${status}</div><div style="font-size:12px;color:#888;margin-bottom:8px;">📍 ${order.address || 'Not provided'}</div><button onclick="removeOrderById('${order.id}')" style="background:none;border:none;color:#e94560;cursor:pointer;font-size:13px;padding:0;">🗑 Remove Order</button></div>`; }).join('');
    updateOrdersBadge();
  } catch (e) { console.error(e); container.innerHTML = '<p style="text-align:center;color:#888;padding:30px 0;">Orders load nahi huay. Dobara koshish karein.</p>'; }
}
function removeOrderById(orderId) { fetch('/remove-order/', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRFToken() }, body: JSON.stringify({ order_id: orderId }) }).then(r => r.json()).then(data => { showToast(data.message || 'Order updated.'); if (data.success) renderOrdersSidebar(); }).catch(() => showToast('Network error.')); }

function openCart() { loadServerCart(); renderCartSidebar(); document.getElementById('cartSidebar').classList.add('open'); document.getElementById('cartOverlay').style.display = 'block'; }
function closeCart() { document.getElementById('cartSidebar').classList.remove('open'); document.getElementById('cartOverlay').style.display = 'none'; }
function renderCartSidebar() {
  const cart = getCart(), container = document.getElementById('cartItems');
  if (!cart.length) { container.innerHTML = '<p style="text-align:center;color:#888;padding:30px 0;">Cart is empty 🛒</p>'; document.getElementById('cartTotal').textContent = 'Rs. 0'; return; }
  let total = 0; container.innerHTML = cart.map((item, i) => { total += Number(item.price) * Number(item.qty); return `<div style="display:flex;gap:12px;align-items:center;padding:12px 0;border-bottom:1px solid #eee;"><img src="${item.image}" style="width:60px;height:60px;object-fit:cover;border-radius:8px;"/><div style="flex:1;"><div style="font-weight:600;font-size:14px;color:#1a1a2e;">${item.name}</div><div style="color:#e94560;font-weight:700;">Rs. ${Number(item.price).toLocaleString()}</div><div style="display:flex;align-items:center;gap:8px;margin-top:5px;"><button onclick="changeQty(${i},-1)" style="width:26px;height:26px;border:1px solid #ddd;background:white;border-radius:4px;cursor:pointer;font-size:16px;">−</button><span style="font-weight:600;">${item.qty}</span><button onclick="changeQty(${i},1)" style="width:26px;height:26px;border:1px solid #ddd;background:white;border-radius:4px;cursor:pointer;font-size:16px;">+</button><button onclick="removeFromCart(${i})" style="margin-left:auto;background:none;border:none;color:#e94560;cursor:pointer;font-size:13px;">🗑 Remove</button></div></div></div>`; }).join('');
  document.getElementById('cartTotal').textContent = 'Rs. ' + total.toLocaleString();
}
async function changeQty(index, delta) { const cart = getCart(); const item = cart[index]; if (!item) return; const newQty = Number(item.qty) + delta; if (window.OPTICZONE_AUTH) { try { const r = await fetch('/cart/update/', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRFToken() }, body: JSON.stringify({ product_id: item.product_id, qty: newQty }) }); const data = await r.json(); if (!r.ok) { showToast('❌ ' + (data.error || 'Stock issue')); return; } serverCartCache = data.items || []; renderCartSidebar(); updateCartBadge(); } catch (e) { showToast('❌ Cart update failed.'); } } else { if (newQty <= 0) cart.splice(index, 1); else item.qty = newQty; saveCart(cart); renderCartSidebar(); } }
async function removeFromCart(index) { const cart = getCart(); const item = cart[index]; if (!item) return; if (window.OPTICZONE_AUTH) { await fetch('/cart/remove/', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRFToken() }, body: JSON.stringify({ product_id: item.product_id }) }); serverCartCache = serverCartCache.filter(x => x.product_id !== item.product_id); updateCartBadge(); renderCartSidebar(); } else { cart.splice(index, 1); saveCart(cart); renderCartSidebar(); } }
async function checkoutCart() { const cart = getCart(); if (!cart.length) { showToast('Cart khali hai!'); return; } currentCheckoutItems = cart; const total = cart.reduce((s, i) => s + Number(i.price) * Number(i.qty), 0); await startCheckout(cart, '', ''); }

document.addEventListener('DOMContentLoaded', () => { loadServerCart(); updateCartBadge(); updateOrdersBadge(); const overlay = document.getElementById('cartOverlay'); if (overlay) overlay.addEventListener('click', closeCart); const ordersOverlay = document.getElementById('ordersOverlay'); if (ordersOverlay) ordersOverlay.addEventListener('click', closeOrders); });


function toggleMobileMenu() {
  const nav = document.getElementById('navLinks');
  if (nav) {
    nav.classList.toggle('show');
  }
}