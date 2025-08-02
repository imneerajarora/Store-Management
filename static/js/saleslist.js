document.addEventListener('DOMContentLoaded', function() {
    const deleteButtons = document.querySelectorAll('.delete-sale');
    const confirmDeleteModal = new bootstrap.Modal(document.getElementById('confirmDeleteModal'));
    const confirmDeleteBtn = document.getElementById('confirmDeleteBtn');
    let currentSaleId = null;

    deleteButtons.forEach(button => {
        button.addEventListener('click', function() {
            currentSaleId = this.getAttribute('data-sale-id');
            confirmDeleteModal.show();
        });
    });

    confirmDeleteBtn.addEventListener('click', function() {
        if (currentSaleId) {
            fetch('/delete-sale/', {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': '{{ csrf_token }}'
                },
                body: JSON.stringify({
                    'sale_id': currentSaleId
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    location.reload();
                } else {
                    alert('Error: ' + (data.error || 'Failed to delete sale'));
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred while deleting the sale');
            })
            .finally(() => {
                confirmDeleteModal.hide();
            });
        }
    });
});