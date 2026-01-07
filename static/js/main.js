document.addEventListener('DOMContentLoaded', function() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    document.querySelectorAll('[data-confirm]').forEach(function(element) {
        element.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm || 'Вы уверены?')) {
                e.preventDefault();
            }
        });
    });
    
    document.querySelectorAll('form').forEach(function(form) {
        form.addEventListener('submit', function() {
            var submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="loading-spinner"></span> Обработка...';
            }
        });
    });
    
    document.querySelectorAll('textarea[data-maxlength]').forEach(function(textarea) {
        var maxLength = parseInt(textarea.dataset.maxlength);
        var counter = document.createElement('div');
        counter.className = 'form-text text-end mt-1';
        counter.innerHTML = '<span class="char-count">0</span>/' + maxLength;
        
        textarea.parentNode.appendChild(counter);
        
        textarea.addEventListener('input', function() {
            var count = this.value.length;
            var charCount = counter.querySelector('.char-count');
            charCount.textContent = count;
            
            if (count > maxLength * 0.9) {
                charCount.style.color = '#dc3545';
            } else if (count > maxLength * 0.7) {
                charCount.style.color = '#ffc107';
            } else {
                charCount.style.color = '#198754';
            }
        });
        
        textarea.dispatchEvent(new Event('input'));
    });
    
    setTimeout(function() {
        document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
    
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            var href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                var target = document.querySelector(href);
                if (target) {
                    window.scrollTo({
                        top: target.offsetTop - 70,
                        behavior: 'smooth'
                    });
                }
            }
        });
    });
    
    document.querySelectorAll('.notification-mark-read').forEach(function(button) {
        button.addEventListener('click', function() {
            var notificationId = this.dataset.id;
            if (notificationId) {
                fetch('/api/notifications/' + notificationId + '/mark-read/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': getCookie('csrftoken'),
                        'Content-Type': 'application/json'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        this.closest('.notification-item').remove();
                    }
                });
            }
        });
    });
    
    document.querySelectorAll('.category-filter').forEach(function(select) {
        select.addEventListener('change', function() {
            this.form.submit();
        });
    });
    
    var searchTimeout;
    document.querySelectorAll('.search-input').forEach(function(input) {
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(function() {
                input.form.submit();
            }, 500);
        });
    });
});

function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function showToast(message, type) {
    var toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    var toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
        document.body.appendChild(toastContainer);
    }
    
    toastContainer.innerHTML = toastHtml;
    var toast = new bootstrap.Toast(toastContainer.querySelector('.toast'));
    toast.show();
}

function submitFormAjax(form, successCallback, errorCallback) {
    var formData = new FormData(form);
    var xhr = new XMLHttpRequest();
    
    xhr.open('POST', form.action || window.location.href);
    xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
    xhr.setRequestHeader('X-CSRFToken', getCookie('csrftoken'));
    
    xhr.onload = function() {
        if (xhr.status === 200) {
            var response = JSON.parse(xhr.responseText);
            if (response.success) {
                if (successCallback) successCallback(response);
                showToast(response.message || 'Успешно!', 'success');
            } else {
                if (errorCallback) errorCallback(response);
                showToast(response.message || 'Ошибка!', 'danger');
            }
        } else {
            if (errorCallback) errorCallback(xhr);
            showToast('Ошибка сервера', 'danger');
        }
    };
    
    xhr.onerror = function() {
        if (errorCallback) errorCallback(xhr);
        showToast('Ошибка сети', 'danger');
    };
    
    xhr.send(formData);
}

function formatTimeAgo(dateString) {
    var date = new Date(dateString);
    var now = new Date();
    var diff = Math.floor((now - date) / 1000);
    
    if (diff < 60) return diff + ' сек. назад';
    if (diff < 3600) return Math.floor(diff / 60) + ' мин. назад';
    if (diff < 86400) return Math.floor(diff / 3600) + ' ч. назад';
    if (diff < 2592000) return Math.floor(diff / 86400) + ' дн. назад';
    if (diff < 31536000) return Math.floor(diff / 2592000) + ' мес. назад';
    return Math.floor(diff / 31536000) + ' г. назад';
}

document.querySelectorAll('.time-ago').forEach(function(element) {
    var timestamp = element.dataset.timestamp;
    if (timestamp) {
        element.textContent = formatTimeAgo(timestamp);
    }
});
