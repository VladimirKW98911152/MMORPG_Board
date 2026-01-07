document.addEventListener('DOMContentLoaded', function() {
   
    const deleteButtons = document.querySelectorAll('.btn-delete-confirm');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Вы уверены, что хотите удалить этот элемент?')) {
                e.preventDefault();
            }
        });
    });
    
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
    
    const textAreas = document.querySelectorAll('textarea[data-max-length]');
    textAreas.forEach(textarea => {
        const maxLength = textarea.dataset.maxLength;
        const counterId = textarea.id + '-counter';
        
        const counter = document.createElement('div');
        counter.id = counterId;
        counter.className = 'form-text text-end';
        counter.textContent = `0/${maxLength}`;
        
        textarea.parentNode.appendChild(counter);
        
        textarea.addEventListener('input', function() {
            const length = this.value.length;
            counter.textContent = `${length}/${maxLength}`;
            
            if (length > maxLength) {
                counter.classList.add('text-danger');
            } else {
                counter.classList.remove('text-danger');
            }
        });
        
        textarea.dispatchEvent(new Event('input'));
    });
    
    const currentPath = window.location.pathname;
    const categoryLinks = document.querySelectorAll('a[href*="category"]');
    categoryLinks.forEach(link => {
        if (currentPath.includes(link.getAttribute('href'))) {
            link.classList.add('active');
        }
    });
    
    const filterForms = document.querySelectorAll('.filter-form');
    filterForms.forEach(form => {
        const inputs = form.querySelectorAll('input, select');
        inputs.forEach(input => {
            input.addEventListener('change', function() {
                if (this.type !== 'text' && this.type !== 'search') {
                    form.submit();
                }
            });
        });
    });
   
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
   
    const imageUploads = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageUploads.forEach(input => {
        input.addEventListener('change', function(e) {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(event) {
                    const previewId = input.id + '-preview';
                    let preview = document.getElementById(previewId);
                    
                    if (!preview) {
                        preview = document.createElement('div');
                        preview.id = previewId;
                        preview.className = 'image-preview mt-2';
                        input.parentNode.appendChild(preview);
                    }
                    
                    preview.innerHTML = `
                        <img src="${event.target.result}" 
                             class="img-thumbnail" 
                             style="max-width: 200px; max-height: 200px;">
                        <button type="button" class="btn btn-sm btn-danger mt-1 remove-image">
                            <i class="bi bi-x-circle"></i> Удалить
                        </button>
                    `;
                    
                    preview.querySelector('.remove-image').addEventListener('click', function() {
                        preview.remove();
                        input.value = '';
                    });
                };
                reader.readAsDataURL(file);
            }
        });
    });
    
    function updateRealtimeCounters() {
    }
    
    updateRealtimeCounters();
    
    setInterval(updateRealtimeCounters, 60000);
    
    const confirmForms = document.querySelectorAll('form[data-confirm]');
    confirmForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const message = this.dataset.confirm || 'Вы уверены?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
});
