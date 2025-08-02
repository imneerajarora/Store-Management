document.getElementById('addItemForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = {
        item_name: document.getElementById('item_name').value,
        price: document.getElementById('price').value,
        item_type_id: document.getElementById('item_type_id').value,
        initial_quantity: document.getElementById('initial_quantity').value,
        item_id: document.getElementById('item_id').value || null
    };
    
    const url = '/additem/' + (formData.item_id ? formData.item_id + '/' : '');
    
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('input[name="csrfmiddlewaretoken"]').value
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        const responseDiv = document.getElementById('responseMessage');
        if (data.success) {
            responseDiv.innerHTML = `<div class="alert alert-success">${data.message}</div>`;

             setTimeout(() => {
                window.location.href = "/item-list/";
            });
            
            // If it was an add operation, update the URL with the new item ID
            if (!formData.item_id && data.item_id) {
                window.history.pushState({}, '', `/additem/${data.item_id}/`);
                document.getElementById('item_id').value = data.item_id;
                document.querySelector('.card-header h2').textContent = 'Edit Item';
                document.querySelector('button[type="submit"]').textContent = 'Update Item';
                document.title = 'Edit Item';
            }
        } else {
            responseDiv.innerHTML = `<div class="alert alert-danger">Error: ${data.error}</div>`;
        }
    })
    .catch(error => {
        document.getElementById('responseMessage').innerHTML = 
            `<div class="alert alert-danger">Error: ${error.message}</div>`;
    });
});