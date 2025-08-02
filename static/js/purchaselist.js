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

    document.querySelectorAll('.delete-purchase').forEach(button => {
        button.addEventListener('click', function() {
            const purchaseId = this.getAttribute('data-id');
            if (confirm('Are you sure you want to delete this purchase?')) {
                deletePurchase(purchaseId);
            }
        });
    });

    function deletePurchase(purchaseId) {
        fetch('{% url "purchase-delete" %}', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                'purchase_id': purchaseId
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
                alert('Purchase deleted successfully!');
                window.location.reload();
            } else {
                throw new Error(data.error || 'Failed to delete purchase');
            }
        })
        .catch(error => {
            console.error('Error deleting purchase:', error);
            alert('Error deleting purchase: ' + error.message);
        });
    }