// static/js/enhanced.js
// Enhanced JavaScript for LiongTrack - Safe additions without breaking existing code

(function() {
    'use strict';
    
    // Namespace to avoid conflicts
    const LiongTrack = {
        
        // Configuration
        config: {
            debounceDelay: 300,
            toastDuration: 3000,
            animationDuration: 300
        },
        
        // Initialize all enhancements
        init: function() {
            this.setupLazyLoading();
            this.setupSmoothScroll();
            this.setupTableEnhancements();
            this.setupFormEnhancements();
            this.setupSearchHighlight();
            this.setupBackToTop();
            this.setupAutoSave();
            this.setupKeyboardShortcuts();
            console.log('✓ LiongTrack Enhanced Features Loaded');
        },
        
        // Lazy loading for images
        setupLazyLoading: function() {
            const images = document.querySelectorAll('img[data-src]');
            
            const imageObserver = new IntersectionObserver((entries, observer) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const img = entry.target;
                        img.src = img.dataset.src;
                        img.classList.add('img-lazy');
                        img.addEventListener('load', function() {
                            this.classList.add('loaded');
                        });
                        observer.unobserve(img);
                    }
                });
            });
            
            images.forEach(img => imageObserver.observe(img));
        },
        
        // Smooth scroll for anchor links
        setupSmoothScroll: function() {
            document.querySelectorAll('a[href^="#"]').forEach(anchor => {
                anchor.addEventListener('click', function(e) {
                    const target = document.querySelector(this.getAttribute('href'));
                    if (target) {
                        e.preventDefault();
                        target.scrollIntoView({
                            behavior: 'smooth',
                            block: 'start'
                        });
                    }
                });
            });
        },
        
        // Enhanced table features
        setupTableEnhancements: function() {
            const tables = document.querySelectorAll('.table-enhanced');
            
            tables.forEach(table => {
                // Add sorting to headers
                const headers = table.querySelectorAll('th[data-sortable]');
                headers.forEach((header, index) => {
                    header.style.cursor = 'pointer';
                    header.addEventListener('click', () => this.sortTable(table, index));
                });
                
                // Add row selection
                const rows = table.querySelectorAll('tbody tr[data-selectable]');
                rows.forEach(row => {
                    row.addEventListener('click', function() {
                        this.classList.toggle('table-active');
                    });
                });
            });
        },
        
        // Table sorting
        sortTable: function(table, columnIndex) {
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));
            const isAscending = table.dataset.sortOrder !== 'asc';
            
            rows.sort((a, b) => {
                const aText = a.cells[columnIndex].textContent.trim();
                const bText = b.cells[columnIndex].textContent.trim();
                
                // Try numeric comparison first
                const aNum = parseFloat(aText);
                const bNum = parseFloat(bText);
                
                if (!isNaN(aNum) && !isNaN(bNum)) {
                    return isAscending ? aNum - bNum : bNum - aNum;
                }
                
                // Fall back to string comparison
                return isAscending 
                    ? aText.localeCompare(bText)
                    : bText.localeCompare(aText);
            });
            
            rows.forEach(row => tbody.appendChild(row));
            table.dataset.sortOrder = isAscending ? 'asc' : 'desc';
        },
        
        // Form enhancements
        setupFormEnhancements: function() {
            // Real-time validation
            const forms = document.querySelectorAll('form[data-validate]');
            forms.forEach(form => {
                const inputs = form.querySelectorAll('input, select, textarea');
                inputs.forEach(input => {
                    input.addEventListener('blur', function() {
                        this.checkValidity();
                        this.classList.toggle('is-valid', this.validity.valid);
                        this.classList.toggle('is-invalid', !this.validity.valid);
                    });
                });
            });
            
            // Character counter
            const textareas = document.querySelectorAll('textarea[data-maxlength]');
            textareas.forEach(textarea => {
                const maxLength = textarea.dataset.maxlength;
                const counter = document.createElement('small');
                counter.className = 'form-text text-muted';
                textarea.parentNode.appendChild(counter);
                
                const updateCounter = () => {
                    const remaining = maxLength - textarea.value.length;
                    counter.textContent = `${remaining} characters remaining`;
                    counter.style.color = remaining < 20 ? '#e74c3c' : '#6c757d';
                };
                
                textarea.addEventListener('input', updateCounter);
                updateCounter();
            });
        },
        
        // Highlight search terms
        setupSearchHighlight: function() {
            const searchParams = new URLSearchParams(window.location.search);
            const searchTerm = searchParams.get('search');
            
            if (searchTerm) {
                const content = document.querySelector('.main-content');
                if (content) {
                    this.highlightText(content, searchTerm);
                }
            }
        },
        
        // Highlight text in element
        highlightText: function(element, searchTerm) {
            const regex = new RegExp(`(${searchTerm})`, 'gi');
            const walker = document.createTreeWalker(
                element,
                NodeFilter.SHOW_TEXT,
                null,
                false
            );
            
            const nodesToReplace = [];
            while (walker.nextNode()) {
                const node = walker.currentNode;
                if (regex.test(node.textContent)) {
                    nodesToReplace.push(node);
                }
            }
            
            nodesToReplace.forEach(node => {
                const span = document.createElement('span');
                span.innerHTML = node.textContent.replace(
                    regex,
                    '<span class="search-highlight">$1</span>'
                );
                node.parentNode.replaceChild(span, node);
            });
        },
        
        // Back to top button
        setupBackToTop: function() {
            const button = document.createElement('button');
            button.innerHTML = '<i class="fas fa-arrow-up"></i>';
            button.className = 'btn btn-primary btn-floating';
            button.id = 'backToTop';
            button.style.cssText = `
                position: fixed;
                bottom: 2rem;
                right: 2rem;
                width: 50px;
                height: 50px;
                border-radius: 50%;
                display: none;
                z-index: 1000;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            `;
            
            document.body.appendChild(button);
            
            window.addEventListener('scroll', () => {
                button.style.display = window.scrollY > 300 ? 'block' : 'none';
            });
            
            button.addEventListener('click', () => {
                window.scrollTo({ top: 0, behavior: 'smooth' });
            });
        },
        
        // Auto-save for forms
        setupAutoSave: function() {
            const forms = document.querySelectorAll('form[data-autosave]');
            
            forms.forEach(form => {
                const formId = form.id || 'form_' + Date.now();
                const inputs = form.querySelectorAll('input, select, textarea');
                
                // Load saved data
                const savedData = localStorage.getItem('autosave_' + formId);
                if (savedData) {
                    try {
                        const data = JSON.parse(savedData);
                        Object.keys(data).forEach(key => {
                            const input = form.querySelector(`[name="${key}"]`);
                            if (input) input.value = data[key];
                        });
                    } catch (e) {
                        console.error('Error loading autosave data:', e);
                    }
                }
                
                // Save on input
                const saveData = this.debounce(() => {
                    const data = {};
                    inputs.forEach(input => {
                        if (input.name) data[input.name] = input.value;
                    });
                    localStorage.setItem('autosave_' + formId, JSON.stringify(data));
                }, this.config.debounceDelay);
                
                inputs.forEach(input => {
                    input.addEventListener('input', saveData);
                });
                
                // Clear on submit
                form.addEventListener('submit', () => {
                    localStorage.removeItem('autosave_' + formId);
                });
            });
        },
        
        // Keyboard shortcuts
        setupKeyboardShortcuts: function() {
            document.addEventListener('keydown', (e) => {
                // Ctrl/Cmd + K for search
                if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                    e.preventDefault();
                    const searchInput = document.querySelector('input[type="search"]');
                    if (searchInput) searchInput.focus();
                }
                
                // Escape to close modals
                if (e.key === 'Escape') {
                    const modals = document.querySelectorAll('.modal.show');
                    modals.forEach(modal => {
                        const bsModal = bootstrap.Modal.getInstance(modal);
                        if (bsModal) bsModal.hide();
                    });
                }
            });
        },
        
        // Utility: Debounce
        debounce: function(func, wait) {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    clearTimeout(timeout);
                    func(...args);
                };
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            };
        },
        
        // Enhanced toast notification
        showToast: function(message, type = 'info', duration = this.config.toastDuration) {
            const toastContainer = document.querySelector('.toast-container') || 
                this.createToastContainer();
            
            const toast = document.createElement('div');
            toast.className = `toast align-items-center text-white bg-${type} border-0`;
            toast.setAttribute('role', 'alert');
            toast.innerHTML = `
                <div class="d-flex">
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" 
                            data-bs-dismiss="toast"></button>
                </div>
            `;
            
            toastContainer.appendChild(toast);
            const bsToast = new bootstrap.Toast(toast, { delay: duration });
            bsToast.show();
            
            toast.addEventListener('hidden.bs.toast', () => toast.remove());
        },
        
        // Create toast container
        createToastContainer: function() {
            const container = document.createElement('div');
            container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
            container.style.zIndex = '9999';
            document.body.appendChild(container);
            return container;
        },
        
        // Loading overlay
        showLoading: function(element) {
            if (!element) return;
            
            const overlay = document.createElement('div');
            overlay.className = 'loading-overlay';
            overlay.style.cssText = `
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(255,255,255,0.8);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 1000;
            `;
            overlay.innerHTML = '<div class="spinner-border text-primary"></div>';
            
            element.style.position = 'relative';
            element.appendChild(overlay);
            
            return overlay;
        },
        
        hideLoading: function(overlay) {
            if (overlay && overlay.parentNode) {
                overlay.remove();
            }
        },
        
        // Copy to clipboard with feedback
        copyToClipboard: function(text, successMessage = 'Copied!') {
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text)
                    .then(() => this.showToast(successMessage, 'success'))
                    .catch(() => this.showToast('Failed to copy', 'danger'));
            } else {
                // Fallback for older browsers
                const textarea = document.createElement('textarea');
                textarea.value = text;
                textarea.style.position = 'fixed';
                textarea.style.opacity = '0';
                document.body.appendChild(textarea);
                textarea.select();
                try {
                    document.execCommand('copy');
                    this.showToast(successMessage, 'success');
                } catch (err) {
                    this.showToast('Failed to copy', 'danger');
                }
                document.body.removeChild(textarea);
            }
        }
    };
    
    // Auto-initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => LiongTrack.init());
    } else {
        LiongTrack.init();
    }
    
    // Make globally available
    window.LiongTrack = LiongTrack;
    
})();
