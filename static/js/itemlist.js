let currentItemToDelete = null;

function fetchItems() {
    fetch('/items-data/', {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        displayItems(data.items);
    })
    .catch(error => {
        console.error('Error:', error);
        showAlert('Error loading items: ' + error.message, 'danger');
    });
}

function displayItems(items) {
    const tableBody = document.getElementById('items-table-body');
    tableBody.innerHTML = ''; // Clear existing rows
    
    if (items.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center py-4">No items found</td>
            </tr>
        `;
        return;
    }
    
    items.forEach((item, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${index+1}</td>
            <td>${item.item_name}</td>
            <td>${item.price}</td>
            <td>${item.quantity}</td>
            <td>${item.category}</td>
            <td>
                <a href="/additem/${item.id}/" class="btn btn-sm btn-primary edit-item">Edit</a>
                <button class="btn btn-sm btn-danger delete-item" data-id="${item.id}">Delete</button>
            </td>
        `;
        tableBody.appendChild(row);
    });
    
    document.getElementById('items-table-body').addEventListener('click', function(e) {
        if (e.target.classList.contains('delete-item') || e.target.closest('.delete-item')) {
            const deleteBtn = e.target.classList.contains('delete-item') ? 
                e.target : e.target.closest('.delete-item');
            currentItemToDelete = deleteBtn.dataset.id;
            
            // Show confirmation modal
            const deleteModal = new bootstrap.Modal(document.getElementById('deleteModal'));
            deleteModal.show();
        }
    });
}

// Confirm deletion handler
document.getElementById('confirmDelete').addEventListener('click', function() {
    if (!currentItemToDelete) return;
    
    deleteItem(currentItemToDelete);
});

function deleteItem(itemId) {
    const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteModal'));
    deleteModal.hide();
    
    fetch('/item-delete/', {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: JSON.stringify({
            item_id: itemId
        })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.error || 'Deletion failed'); });
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            showAlert('Item deleted successfully!', 'success');
            fetchItems();
        }
    })
    .catch(error => {
        console.error('Error deleting item:', error);
        showAlert('Failed to delete item: ' + error.message, 'danger');
    });
}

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

function showAlert(message, type) {
    const existingAlert = document.querySelector('.alert');
    if (existingAlert) {
        existingAlert.remove();
    }
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    const container = document.querySelector('.container');
    container.prepend(alertDiv);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        const alert = bootstrap.Alert.getOrCreateInstance(alertDiv);
        alert.close();
    }, 5000);
}

document.addEventListener('DOMContentLoaded', function() {
    fetchItems();
});