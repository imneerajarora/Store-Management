document.addEventListener('DOMContentLoaded', function() {
    const itemsBody = document.getElementById('itemsBody');
    const addItemBtn = document.getElementById('addItemBtn');
    const itemModal = new bootstrap.Modal(document.getElementById('itemModal'));
    const itemSearch = document.getElementById('itemSearch');
    const itemListBody = document.getElementById('itemListBody');
    const purchaseForm = document.getElementById('purchaseForm');
    const grandTotalElement = document.getElementById('grandTotal');
    
    addItemBtn.addEventListener('click', function() {
        itemSearch.value = '';
        fetchItems();
        itemModal.show();
    });
    
    itemSearch.addEventListener('keyup', function(e) {
        if (e.key === 'Enter') {
            fetchItems();
        }
    });
    
    document.getElementById('searchItemBtn').addEventListener('click', fetchItems);
    
    function fetchItems() {
        const searchTerm = itemSearch.value.trim();
        let url = '/api/items/';
        if (searchTerm) {
            url += `?search=${encodeURIComponent(searchTerm)}`;
        }
        
        fetch(url)
            .then(response => response.json())
            .then(data => {
                itemListBody.innerHTML = '';
                if (data.length === 0) {
                    itemListBody.innerHTML = '<tr><td colspan="4" class="text-center">No items found</td></tr>';
                    return;
                }
                
                data.forEach(item => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${item.name}</td>
                        <td>${item.current_stock || 0}</td>
                        <td>${item.last_purchase_price || 'N/A'}</td>
                        <td>
                            <button class="btn btn-sm btn-primary select-item" data-item-id="${item.id}" data-item-name="${item.name}">
                                Select
                            </button>
                        </td>
                    `;
                    itemListBody.appendChild(row);
                });
                
                document.querySelectorAll('.select-item').forEach(button => {
                    button.addEventListener('click', function() {
                        const itemId = this.getAttribute('data-item-id');
                        const itemName = this.getAttribute('data-item-name');
                        addItemToTable(itemId, itemName);
                        itemModal.hide();
                    });
                });
            })
            .catch(error => {
                console.error('Error fetching items:', error);
                itemListBody.innerHTML = '<tr><td colspan="4" class="text-center text-danger">Error loading items</td></tr>';
            });
    }
    
    function addItemToTable(itemId, itemName) {
        const existingRow = document.querySelector(`#itemsBody tr[data-item-id="${itemId}"]`);
        if (existingRow) {
            existingRow.querySelector('.quantity').focus();
            return;
        }
        
        const template = document.getElementById('itemRowTemplate');
        const newRow = template.content.cloneNode(true);
        const rowElement = newRow.querySelector('tr');
        
        rowElement.setAttribute('data-item-id', itemId);
        rowElement.querySelector('input[name="item_id"]').value = itemId;
        rowElement.querySelector('.item-name').textContent = itemName;
        rowElement.querySelector('.price').value = '0.00';
        
        const quantityInput = rowElement.querySelector('.quantity');
        const priceInput = rowElement.querySelector('.price');
        const totalCell = rowElement.querySelector('.item-total');
        
        function updateRowTotal() {
            const quantity = parseFloat(quantityInput.value) || 0;
            const price = parseFloat(priceInput.value) || 0;
            const total = quantity * price;
            totalCell.textContent = total.toFixed(2);
            updateGrandTotal();
        }
        
        quantityInput.addEventListener('change', updateRowTotal);
        priceInput.addEventListener('change', updateRowTotal);
        
        rowElement.querySelector('.remove-item').addEventListener('click', function() {
            rowElement.remove();
            updateGrandTotal();
        });
        
        itemsBody.appendChild(newRow);
        
        setTimeout(() => {
            quantityInput.focus();
        }, 100);
    }
    
    function updateGrandTotal() {
        let total = 0;
        document.querySelectorAll('#itemsBody tr').forEach(row => {
            const rowTotal = parseFloat(row.querySelector('.item-total').textContent) || 0;
            total += rowTotal;
        });
        grandTotalElement.textContent = total.toFixed(2);
    }
    
    purchaseForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const supplier = document.getElementById('supplier').value.trim();
        const purchaseDate = document.getElementById('purchaseDate').value;
        
        if (!supplier) {
            alert('Please enter supplier name');
            return;
        }
        
        const items = [];
        let isValid = true;
        
        document.querySelectorAll('#itemsBody tr').forEach(row => {
            const itemId = row.getAttribute('data-item-id');
            const quantity = parseFloat(row.querySelector('.quantity').value);
            const price = parseFloat(row.querySelector('.price').value);
            
            if (isNaN(price)) {
                alert('Please enter valid price for all items');
                isValid = false;
                return;
            }
            
            items.push({
                item_id: itemId,
                quantity: quantity,
                price: price
            });
        });
        
        if (!isValid) return;
        
        if (items.length === 0) {
            alert('Please add at least one item');
            return;
        }
        
        const data = {
            supplier: supplier,
            purchase_date: purchaseDate,
            items: items
        };
        
        fetch('/add-purchase/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
            },
            body: JSON.stringify(data)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                alert('Purchase saved successfully!');
                window.location.reload();
            } else {
                alert('Error: ' + (data.error || 'Failed to save purchase'));
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while saving the purchase');
        });
    });
});