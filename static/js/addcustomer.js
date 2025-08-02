document.getElementById('customerForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const messageDiv = document.getElementById('message');
    const submitBtn = document.getElementById('submitBtn');
    
    // Disable submit button and show loading
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> {% if customer_data and customer_data.is_edit %}Updating...{% else %}Adding...{% endif %}';
    
    // Convert FormData to JSON for consistency with your add_item function
    const data = {};
    formData.forEach((value, key) => {
        data[key] = value;
    });
    
    fetch(this.action, {
        method: 'POST',
        body: JSON.stringify(data),
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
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
        if (data.success) {
            messageDiv.innerHTML = '<div class="alert alert-success">' + data.message + '</div>';
            // Only reset form if it's an add operation
            if (!data.customer_id) {
                this.reset();
            }
            
            // Redirect after 2 seconds
            setTimeout(() => {
                window.location.href = "{% url 'customer_data' %}";
            });
        } else {
            messageDiv.innerHTML = '<div class="alert alert-danger">' + (data.error || 'An error occurred') + '</div>';
        }
    })
    .catch(error => {
        messageDiv.innerHTML = '<div class="alert alert-danger">An error occurred. Please try again.</div>';
        console.error('Error:', error);
    })
    .finally(() => {
        // Re-enable submit button
        submitBtn.disabled = false;
        submitBtn.textContent = '{% if customer_data and customer_data.is_edit %}Update{% else %}Add{% endif %} Customer';
    });
});