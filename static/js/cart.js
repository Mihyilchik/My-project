function updateCartUI() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    
    const badge = document.getElementById('cart-badge');
    const floatingBtn = document.getElementById('floating-cart-btn');
    
    if (badge) badge.innerText = totalItems;

    if (floatingBtn) {
        if (totalItems > 0) {
            floatingBtn.classList.remove('d-none');
            floatingBtn.classList.add('d-flex');
        } else {
            floatingBtn.classList.add('d-none');
            floatingBtn.classList.remove('d-flex');
        }
    }

    const cartIds = cart.map(item => item.id.toString()); 
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        const btnId = btn.getAttribute('data-id');
        if (cartIds.includes(btnId)) {
            btn.style.opacity = '1'; 
        } else {
            btn.style.opacity = '0.6'; 
        }
    });
}

document.addEventListener('DOMContentLoaded', function () {
    updateCartUI();
    document.addEventListener('click', function (e) {
        const btn = e.target.closest('.add-to-cart-btn');
        if (!btn) return;

        e.preventDefault();
        
        const id = btn.getAttribute('data-id');
        const title = btn.getAttribute('data-title');
        const price = parseFloat(btn.getAttribute('data-price'));
        const image = btn.getAttribute('data-image') || '';

        let cart = JSON.parse(localStorage.getItem('cart')) || [];
        let existingItem = cart.find(item => item.id === id);

        if (existingItem) {
            existingItem.quantity += 1;
        } else {
            cart.push({ id, title, price, image, quantity: 1, checked: true });
        }

        localStorage.setItem('cart', JSON.stringify(cart));
        
        updateCartUI();

        const floatingCart = document.getElementById('floating-cart-btn');
        if (floatingCart) {
            floatingCart.classList.remove('cart-pulse');
            void floatingCart.offsetWidth; 
            floatingCart.classList.add('cart-pulse');
            setTimeout(() => floatingCart.classList.remove('cart-pulse'), 500);
        }

        btn.style.transform = 'scale(0.9)';
        setTimeout(() => btn.style.transform = 'scale(1)', 150);
    });

    if (document.getElementById('cart-items-container')) {
        renderCartPage();
    }
});

window.addEventListener('pageshow', function (event) {
    updateCartUI();
    if (document.getElementById('cart-items-container')) {
        renderCartPage();
    }
});
window.addEventListener('storage', function (e) {
    if (e.key === 'cart') {
        updateCartUI();
        if (document.getElementById('cart-items-container')) {
            renderCartPage();
        }
    }
});


// ---------- Для корзины ----------

function renderCartPage() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const container = document.getElementById('cart-items-container');
    const emptyMsg = document.getElementById('empty-cart-message');
    
    if (cart.length === 0) {
        if(container) container.style.display = 'none';
        if(emptyMsg) emptyMsg.style.display = 'block';
        updateTotal();
        return;
    }

    if(container) {
        container.style.display = 'block';
        container.innerHTML = '';
    }
    if(emptyMsg) emptyMsg.style.display = 'none';

    cart.forEach(item => {
        const itemHTML = `
            <div class="d-flex align-items-center border-bottom pb-3 mb-3 cart-item" data-id="${item.id}">
                <div class="me-3">
                    <input type="checkbox" class="form-check-input cart-checkbox fs-4" ${item.checked ? 'checked' : ''} data-id="${item.id}">
                </div>
                <div class="me-3" style="width: 60px; height: 60px; background: #f8f9fa; border-radius: 8px; overflow: hidden;">
                    ${item.image ? `<img src="${item.image}" style="width: 100%; height: 100%; object-fit: contain;">` : '<div class="d-flex align-items-center justify-content-center h-100 text-muted small">Нет фото</div>'}
                </div>
                <div class="flex-grow-1">
                    <h6 class="mb-1 fw-bold">${item.title}</h6>
                    <span class="text-success fw-bold">${item.price} руб.</span>
                </div>
                <div class="d-flex align-items-center gap-2 ms-3">
                    <button class="btn btn-sm btn-outline-secondary decrease-qty" data-id="${item.id}">-</button>
                    <span class="fw-bold px-2" style="min-width: 30px; text-align: center;">${item.quantity}</span>
                    <button class="btn btn-sm btn-outline-secondary increase-qty" data-id="${item.id}">+</button>
                </div>
                <div class="ms-3 text-end" style="width: 100px;">
                    <span class="fw-bold">${(item.price * item.quantity).toFixed(2)} руб.</span>
                </div>
            </div>
        `;
        if(container) container.insertAdjacentHTML('beforeend', itemHTML);
    });

    attachCartEvents();
    updateTotal();
}

function attachCartEvents() {
    document.querySelectorAll('.increase-qty').forEach(btn => {
        btn.addEventListener('click', (e) => updateQuantity(e.target.dataset.id, 1));
    });

    document.querySelectorAll('.decrease-qty').forEach(btn => {
        btn.addEventListener('click', (e) => updateQuantity(e.target.dataset.id, -1));
    });

    document.querySelectorAll('.cart-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', (e) => toggleCheck(e.target.dataset.id, e.target.checked));
    });
}

function updateQuantity(id, delta) {
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    let item = cart.find(i => i.id === id);
    
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) {
            cart = cart.filter(i => i.id !== id); 
        }
        localStorage.setItem('cart', JSON.stringify(cart));
        
        updateCartUI(); 
        renderCartPage(); 
    }
}

function toggleCheck(id, isChecked) {
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    let item = cart.find(i => i.id === id);
    if (item) {
        item.checked = isChecked;
        localStorage.setItem('cart', JSON.stringify(cart));
        updateTotal();
    }
}

function updateTotal() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const selectedItems = cart.filter(item => item.checked);
    
    let totalSum = 0;
    let totalCount = 0;

    selectedItems.forEach(item => {
        totalSum += item.price * item.quantity;
        totalCount += item.quantity;
    });

    const totalEl = document.getElementById('cart-total');
    const countEl = document.getElementById('selected-count');
    const checkoutBtn = document.getElementById('checkout-btn');

    if (totalEl) totalEl.innerText = `${totalSum.toFixed(2)} руб.`;
    if (countEl) countEl.innerText = totalCount;
    
    if (checkoutBtn) {
        checkoutBtn.disabled = totalCount === 0;
    }
}