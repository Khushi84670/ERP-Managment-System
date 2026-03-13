/**
 * Purchase Order page: dynamic rows, total calculation, Auto Description (AI).
 */
(function () {
  const TAX_RATE = 0.05;

  function getVendors() {
    return api.get('/vendors');
  }

  function getProducts() {
    return api.get('/products');
  }

  function addProductRow(products, container) {
    const row = document.createElement('div');
    row.className = 'po-item-row row g-2 align-items-end mb-2';
    row.innerHTML = `
      <div class="col-md-5">
        <label class="form-label">Product</label>
        <select class="form-select product-select" required>
          <option value="">Select product</option>
          ${(products || []).map(p => `<option value="${p.id}" data-price="${p.unit_price}" data-category="${(p.category || '').replace(/"/g, '&quot;')}">${escapeHtml(p.name)} (${p.sku})</option>`).join('')}
        </select>
        <div class="ai-description mt-1 small text-muted"></div>
        <button type="button" class="btn btn-sm btn-outline-secondary mt-1 auto-desc-btn">Auto Description</button>
      </div>
      <div class="col-md-2">
        <label class="form-label">Quantity</label>
        <input type="number" class="form-control quantity-input" min="1" value="1" required>
      </div>
      <div class="col-md-2">
        <label class="form-label">Price</label>
        <input type="number" class="form-control price-input" step="0.01" min="0" required>
      </div>
      <div class="col-md-2">
        <label class="form-label">&nbsp;</label>
        <button type="button" class="btn btn-danger w-100 remove-row">Remove</button>
      </div>
    `;
    container.appendChild(row);

    const sel = row.querySelector('.product-select');
    const priceInput = row.querySelector('.price-input');
    sel.addEventListener('change', function () {
      const opt = this.options[this.selectedIndex];
      if (opt && opt.value) priceInput.value = opt.dataset.price || '';
      updateTotal();
    });
    row.querySelector('.quantity-input').addEventListener('input', updateTotal);
    row.querySelector('.price-input').addEventListener('input', updateTotal);
    row.querySelector('.remove-row').addEventListener('click', function () {
      row.remove();
      updateTotal();
    });

    row.querySelector('.auto-desc-btn').addEventListener('click', function () {
      const opt = sel.options[sel.selectedIndex];
      if (!opt || !opt.value) {
        alert('Select a product first.');
        return;
      }
      const productName = opt.textContent.split(' (')[0];
      const category = opt.dataset.category || 'General';
      const descEl = row.querySelector('.ai-description');
      descEl.textContent = 'Generating...';
      api.post('/ai/product-description', { product_name: productName, category: category })
        .then(function (r) {
          descEl.textContent = r.description || '';
        })
        .catch(function (err) {
          descEl.textContent = 'Error: ' + (err.message || 'Failed');
        });
    });

    if (sel.options.length > 1) {
      sel.selectedIndex = 1;
      priceInput.value = sel.options[1].dataset.price || '';
    }
    updateTotal();
  }

  function escapeHtml(s) {
    const div = document.createElement('div');
    div.textContent = s;
    return div.innerHTML;
  }

  function getItemRows(container) {
    return container.querySelectorAll('.po-item-row');
  }

  function updateTotal() {
    let subtotal = 0;
    getItemRows(document.getElementById('po-items-container')).forEach(function (row) {
      const q = parseInt(row.querySelector('.quantity-input').value, 10) || 0;
      const p = parseFloat(row.querySelector('.price-input').value) || 0;
      subtotal += q * p;
    });
    const tax = subtotal * TAX_RATE;
    const total = subtotal + tax;
    document.getElementById('subtotal').textContent = subtotal.toFixed(2);
    document.getElementById('tax').textContent = tax.toFixed(2);
    document.getElementById('total').textContent = total.toFixed(2);
  }

  function initCreatePO() {
    if (typeof requireAuth === 'function' && !requireAuth()) return;

    const vendorSelect = document.getElementById('vendor-select');
    const addRowBtn = document.getElementById('add-product-row');
    const form = document.getElementById('create-po-form');
    const container = document.getElementById('po-items-container');

    if (!container || !form) return;

    Promise.all([getVendors(), getProducts()])
      .then(function ([vendors, products]) {
        (vendors || []).forEach(function (v) {
          const opt = document.createElement('option');
          opt.value = v.id;
          opt.textContent = v.name;
          vendorSelect.appendChild(opt);
        });
        addProductRow(products, container);
      })
      .catch(function (err) {
        alert('Failed to load data: ' + (err.message || err));
      });

    addRowBtn.addEventListener('click', function () {
      getProducts().then(function (products) {
        addProductRow(products, container);
      }).catch(function () { addProductRow([], container); });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      const ref = document.getElementById('reference-no').value.trim();
      if (!ref) {
        alert('Reference number is required.');
        return;
      }
      const items = [];
      getItemRows(container).forEach(function (row) {
        const productId = row.querySelector('.product-select').value;
        const q = row.querySelector('.quantity-input').value;
        const p = row.querySelector('.price-input').value;
        if (productId && q && p) {
          items.push({ product_id: parseInt(productId, 10), quantity: parseInt(q, 10), price: parseFloat(p) });
        }
      });
      if (items.length === 0) {
        alert('Add at least one product line.');
        return;
      }
      const payload = {
        reference_no: ref,
        vendor_id: parseInt(vendorSelect.value, 10),
        status: 'draft',
        items: items,
      };
      api.post('/purchase-orders', payload)
        .then(function () {
          window.location.href = 'index.html';
        })
        .catch(function (err) {
          alert('Error: ' + (err.message || 'Could not create PO'));
        });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initCreatePO);
  } else {
    initCreatePO();
  }
})();
