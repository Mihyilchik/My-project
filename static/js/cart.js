// ------------------- Логика корзины -----------------------
function updateCartUI() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    const badge = document.getElementById('cart-badge');
    const floatingBtn = document.getElementById('floating-cart-btn');

    if (badge) badge.innerText = totalItems;

    if (floatingBtn) {
        totalItems > 0
            ? floatingBtn.classList.replace('d-none', 'd-flex')
            : floatingBtn.classList.replace('d-flex', 'd-none');
    }

    const cartIds = cart.map(item => String(item.id));

    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        const btnId = String(btn.getAttribute('data-id'));
        const icon = btn.querySelector('svg');
        const textSpan = btn.querySelector('.fw-semibold');

        if (cartIds.includes(btnId)) {
            btn.style.opacity = '1';
            btn.title = "Удалить из корзины";
            if (icon) icon.innerHTML = '<path d="M6.5 7a.5.5 0 0 0 0 1h4a.5.5 0 0 0 0-1z"/><path d="M.5 1a.5.5 0 0 0 0 1h1.11l.401 1.607 1.498 7.985A.5.5 0 0 0 4 12h1a2 2 0 1 0 0 4 2 2 0 0 0 0-4h7a2 2 0 1 0 0 4 2 2 0 0 0 0-4h1a.5.5 0 0 0 .491-.408l1.5-8A.5.5 0 0 0 14.5 3H2.89l-.405-1.621A.5.5 0 0 0 2 1zm3.915 10L3.102 4h10.796l-1.313 7zM6 14a1 1 0 1 1-2 0 1 1 0 0 1 2 0m7 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0"/>';
            if (textSpan) textSpan.innerText = 'В корзине';
        } else {
            btn.style.opacity = '0.6';
            btn.title = "Добавить в корзину";
            if (icon) icon.innerHTML = '<path d="M9 5.5a.5.5 0 0 0-1 0V7H6.5a.5.5 0 0 0 0 1H8v1.5a.5.5 0 0 0 1 0V8h1.5a.5.5 0 0 0 0-1H9z"/><path d="M.5 1a.5.5 0 0 0 0 1h1.11l.401 1.607 1.498 7.985A.5.5 0 0 0 4 12h1a2 2 0 1 0 0 4 2 2 0 0 0 0-4h7a2 2 0 1 0 0 4 2 2 0 0 0 0-4h1a.5.5 0 0 0 .491-.408l1.5-8A.5.5 0 0 0 14.5 3H2.89l-.405-1.621A.5.5 0 0 0 2 1zm3.915 10L3.102 4h10.796l-1.313 7zM6 14a1 1 0 1 1-2 0 1 1 0 0 1 2 0m7 0a1 1 0 1 1-2 0 1 1 0 0 1 2 0"/>';
            if (textSpan) textSpan.innerText = 'В корзину';
        }
    });
}

document.addEventListener('DOMContentLoaded', function () {
    updateCartUI();

    document.addEventListener('click', function (e) {
        const btn = e.target.closest('.add-to-cart-btn');
        if (!btn) return;

        e.preventDefault();
        e.stopPropagation();

        const id = String(btn.getAttribute('data-id'));
        const title = btn.getAttribute('data-title');
        const price = parseFloat(btn.getAttribute('data-price'));
        const image = btn.getAttribute('data-image') || '';

        let cart = JSON.parse(localStorage.getItem('cart')) || [];
        let existingItem = cart.find(item => String(item.id) === id);

        if (existingItem) {
            cart = cart.filter(item => String(item.id) !== id);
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

window.addEventListener('pageshow', function () {
    updateCartUI();
    if (document.getElementById('cart-items-container')) renderCartPage();
});

window.addEventListener('storage', function (e) {
    if (e.key === 'cart') {
        updateCartUI();
        if (document.getElementById('cart-items-container')) renderCartPage();
    }
});

function renderCartPage() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const container = document.getElementById('cart-items-container');
    const emptyMsg = document.getElementById('empty-cart-message');

    if (cart.length === 0) {
        if (container) container.style.display = 'none';
        if (emptyMsg) emptyMsg.style.display = 'block';
        updateTotal();
        return;
    }

    if (container) { container.style.display = 'block'; container.innerHTML = ''; }
    if (emptyMsg) emptyMsg.style.display = 'none';

    cart.forEach(item => {
        container.insertAdjacentHTML('beforeend', `
            <div class="d-flex align-items-center border-bottom pb-3 mb-3 cart-item" data-id="${item.id}">
                <div class="me-3"><input type="checkbox" class="form-check-input cart-checkbox fs-4" ${item.checked ? 'checked' : ''} data-id="${item.id}"></div>
                <div class="me-3" style="width: 60px; height: 60px; background: #f8f9fa; border-radius: 8px; overflow: hidden;">
                    ${item.image ? `<img src="${item.image}" style="width: 100%; height: 100%; object-fit: contain;">` : '<div class="d-flex align-items-center justify-content-center h-100 text-muted small">Нет фото</div>'}
                </div>
                <div class="flex-grow-1"><h6 class="mb-1 fw-bold">${item.title}</h6><span class="text-success fw-bold">${item.price} руб.</span></div>
                <div class="d-flex align-items-center gap-2 ms-3">
                    <button class="btn btn-sm btn-outline-secondary decrease-qty" data-id="${item.id}">-</button>
                    <span class="fw-bold px-2" style="min-width: 30px; text-align: center;">${item.quantity}</span>
                    <button class="btn btn-sm btn-outline-secondary increase-qty" data-id="${item.id}">+</button>
                </div>
                <div class="ms-3 text-end" style="width: 100px;"><span class="fw-bold">${(item.price * item.quantity).toFixed(2)} руб.</span></div>
            </div>`);
    });

    attachCartEvents();
    updateTotal();
}

function attachCartEvents() {
    document.querySelectorAll('.increase-qty').forEach(btn =>
        btn.addEventListener('click', (e) => updateQuantity(e.target.dataset.id, 1))
    );
    document.querySelectorAll('.decrease-qty').forEach(btn =>
        btn.addEventListener('click', (e) => updateQuantity(e.target.dataset.id, -1))
    );
    document.querySelectorAll('.cart-checkbox').forEach(cb =>
        cb.addEventListener('change', (e) => toggleCheck(e.target.dataset.id, e.target.checked))
    );
}

function updateQuantity(id, delta) {
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    let item = cart.find(i => String(i.id) === String(id));
    if (item) {
        item.quantity += delta;
        if (item.quantity <= 0) cart = cart.filter(i => String(i.id) !== String(id));
        localStorage.setItem('cart', JSON.stringify(cart));
        updateCartUI();
        renderCartPage();
    }
}

function toggleCheck(id, isChecked) {
    let cart = JSON.parse(localStorage.getItem('cart')) || [];
    let item = cart.find(i => String(i.id) === String(id));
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
    if (checkoutBtn) checkoutBtn.disabled = totalCount === 0;
}

// ------------------- DaData Подсказки + автозаполнение -----------------------
const DADATA_API_KEY = "cb8f355eea47a1892a9b35cc939c755847c933ee";

document.addEventListener('DOMContentLoaded', function () {
    const addressInput = document.getElementById('address-input');
    const suggestionsBox = document.getElementById('address-suggestions');
    if (!addressInput) return;

    //  Автозаполнение из сохранённого адреса профиля 
    if (window.SAVED_ADDRESS && window.SAVED_ADDRESS.full) {
        const a = window.SAVED_ADDRESS;
        addressInput.value = a.full;
        document.getElementById('addr-full').value   = a.full;
        document.getElementById('addr-postal').value = a.postal || '';
        document.getElementById('addr-region').value = a.region || '';
        document.getElementById('addr-city').value   = a.city || '';
        document.getElementById('addr-street').value = a.street || '';
        document.getElementById('addr-house').value  = a.house || '';
        document.getElementById('addr-block').value  = a.block || '';
        document.getElementById('addr-flat').value   = a.flat || '';
        document.getElementById('addr-lat').value    = a.lat || '';
        document.getElementById('addr-lon').value    = a.lon || '';
    }

    let timeout = null;

    addressInput.addEventListener('input', function () {
        clearTimeout(timeout);
        const query = this.value.trim();
        if (query.length < 3) { suggestionsBox.innerHTML = ''; return; }

        timeout = setTimeout(() => {
            fetch(`https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'Authorization': 'Token ' + DADATA_API_KEY
                },
                body: JSON.stringify({ query: query, count: 5 })
            })
            .then(res => res.json())
            .then(data => {
                suggestionsBox.innerHTML = '';
                data.suggestions.forEach(s => {
                    const item = document.createElement('button');
                    item.type = 'button';
                    item.className = 'list-group-item list-group-item-action py-2';
                    item.textContent = s.value;
                    item.addEventListener('click', () => {
                        addressInput.value = s.value;
                        document.getElementById('addr-full').value   = s.value;
                        document.getElementById('addr-postal').value = s.data.postal_code || '';
                        document.getElementById('addr-region').value = s.data.region_with_type || '';
                        document.getElementById('addr-city').value   = s.data.city_with_type || '';

                        const streetOrSettlement = s.data.street_with_type || s.data.settlement_with_type || '';
                        document.getElementById('addr-street').value = streetOrSettlement;

                        document.getElementById('addr-house').value = s.data.house || '';
                        document.getElementById('addr-block').value = s.data.block || '';
                        document.getElementById('addr-flat').value  = s.data.flat || '';
                        document.getElementById('addr-lat').value   = s.data.geo_lat || '';
                        document.getElementById('addr-lon').value   = s.data.geo_lon || '';
                        suggestionsBox.innerHTML = '';
                        addressInput.classList.remove('is-invalid');
                    });
                    suggestionsBox.appendChild(item);
                });
            }).catch(err => console.error('DaData error:', err));
        }, 300);
    });

    document.addEventListener('click', function (e) {
        if (!addressInput.contains(e.target) && !suggestionsBox.contains(e.target)) {
            suggestionsBox.innerHTML = '';
        }
    });
});

// ------------------- Оплата -----------------------
document.addEventListener('DOMContentLoaded', function () {
    const checkoutBtn = document.getElementById('checkout-btn');
    if (!checkoutBtn) return;

    checkoutBtn.addEventListener('click', function (e) {
        e.preventDefault();

        const addressInput = document.getElementById('address-input');
        const addressFull = document.getElementById('addr-full').value;

        if (!addressFull) {
            alert('Пожалуйста, выберите адрес доставки из подсказок.');
            return;
        }

        const streetValue = document.getElementById('addr-street').value.trim();
        const houseValue = document.getElementById('addr-house').value.trim();

        if (!streetValue || !houseValue) {
            alert('Ошибка! Пожалуйста, укажите улицу и обязательно номер дома в адресе доставки.');
            addressInput.classList.add('is-invalid');
            addressInput.focus();
            return;
        }

        let flatValue = document.getElementById('addr-flat').value.trim();
        if (!flatValue) {
            const userConfirmed = confirm('Вы не указали квартиру или офис. Вы уверены, что доставка осуществляется не в квартиру? (Нажмите ОК, если это частный дом или офис целиком)');
            if (!userConfirmed) {
                addressInput.focus();
                return;
            }
        }

        addressInput.classList.remove('is-invalid');

        const totalEl = document.getElementById('cart-total');
        const cleanAmount = parseFloat(totalEl.innerText.replace(/[^\d.]/g, ''));

        const cart = JSON.parse(localStorage.getItem('cart')) || [];
        const selectedItems = cart.filter(item => item.checked);

        checkoutBtn.disabled = true;
        checkoutBtn.innerText = 'Переход к оплате...';

        const payload = {
            amount: cleanAmount,
            items: selectedItems,
            address: {
                full: addressFull,
                postal_code: document.getElementById('addr-postal').value,
                region: document.getElementById('addr-region').value,
                city: document.getElementById('addr-city').value,
                street: streetValue,
                house: houseValue,
                block: document.getElementById('addr-block').value,
                flat: flatValue,
                lat: document.getElementById('addr-lat').value,
                lon: document.getElementById('addr-lon').value
            }
        };

        fetch('/payment/start/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(payload)
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.url) {
                localStorage.removeItem('cart');
                window.location.href = data.url;
            } else {
                alert('Ошибка: ' + (data.message || 'Не удалось создать платеж'));
                checkoutBtn.disabled = false;
                checkoutBtn.innerText = 'Купить';
            }
        })
        .catch(error => {
            console.error('Ошибка:', error);
            alert('Ошибка сети.');
            checkoutBtn.disabled = false;
            checkoutBtn.innerText = 'Купить';
        });
    });
});

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}