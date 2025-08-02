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

    function fetchcustomer(){
        fetch('/customers/', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest',
                'X-CSRFToken': getCookie('csrftoken')  
            },
            credentials: 'include'  
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            console.log('Received data:', data);  
            displaycustomer(data.customers);
        })
        .catch(error => {
            console.error('Error loading customers:', error);
            alert('Error loading customers: ' + error.message);
        });
    }

    function displaycustomer(customers){
        const tableBody = document.getElementById('customer-table-body');
        tableBody.innerHTML = '';

        if (!customers || customers.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center py-4">No customers found</td>
                </tr>
            `;
            return;
        }
        
        customers.forEach((customer, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${index + 1}</td>
                <td>${customer.name}</td>
                <td>${customer.phone}</td>
                <td>${customer.address}</td>
                <td>
                    <a href="/edit-customer/${customer.id}/" class="btn btn-sm btn-primary me-2">Edit</a>
                    <button class="btn btn-sm btn-danger delete-customer" data-id="${customer.id}">Delete</button>
                </td>
            `;
            tableBody.appendChild(row);
        });
    }

    
    document.addEventListener('DOMContentLoaded', function() {
        fetchcustomer();
    });


    
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('delete-customer')) {
        const customerId = e.target.getAttribute('data-id');
        if (confirm('Are you sure you want to delete this customer?')) {
            deleteCustomer(customerId);
        }
    }
});

function deleteCustomer(customerId) {
    fetch('/delete-customer/', {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: JSON.stringify({
            'customer_id': customerId
        })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
           
            fetchcustomer();
           
            alert('Customer deleted successfully!');
        } else {
            throw new Error(data.error || 'Failed to delete customer');
        }
    })
    .catch(error => {
        console.error('Error deleting customer:', error);
        alert('Error deleting customer: ' + error.message);
    });
}