/* PharmaLink Dashboard Logic */

document.addEventListener('DOMContentLoaded', function() {
    
    // 1. Sidebar Toggle Logic
    const sidebarToggle = document.getElementById('sidebar-toggle');
    const sidebar = document.getElementById('sidebar');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('active');
        });
    }

    // 2. Image Upload Preview (for Add Medicine page)
    const imageUpload = document.getElementById('imageUpload');
    if (imageUpload) {
        imageUpload.addEventListener('change', function() {
            if(this.files.length > 0) {
                const fileName = this.files[0].name;
                const parentDiv = this.parentElement;
                const previewText = parentDiv.querySelector('p');
                if (previewText) {
                    previewText.textContent = 'Selected: ' + fileName;
                }
            }
        });
    }

    // 3. Keep sub-menu open if sub-link is active
    const activeSubLink = document.querySelector('.sub-link.active');
    if (activeSubLink) {
        const parentCollapse = activeSubLink.closest('.collapse');
        if (parentCollapse) {
            const bsCollapse = new bootstrap.Collapse(parentCollapse, {
                toggle: true
            });
        }
    }

    // 4. Shop: Cart Button Animation
    const addCartButtons = document.querySelectorAll('.btn-add-cart');
    addCartButtons.forEach(button => {
        button.addEventListener('click', function() {
            const icon = this.querySelector('i');
            this.classList.add('added');
            if (icon) {
                icon.className = 'fas fa-check';
            }
            
            // Revert after 2 seconds
            setTimeout(() => {
                this.classList.remove('added');
                if (icon) {
                    icon.className = 'fas fa-plus px-1';
                }
            }, 2000);

            // Update cart badge (visual only for now)
            const cartBadge = document.querySelector('.cart-badge');
            if (cartBadge) {
                let count = parseInt(cartBadge.textContent);
                cartBadge.textContent = count + 1;
                
                // Pulse animation for badge
                cartBadge.style.transform = 'scale(1.5)';
                setTimeout(() => {
                    cartBadge.style.transform = 'scale(1)';
                }, 300);
            }
        });
    });
});
