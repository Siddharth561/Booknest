// Basic cart logic placeholder
console.log("Main JS loaded");

function updateCartCount() {
    const cart = JSON.parse(localStorage.getItem('cart')) || [];
    const count = cart.reduce((acc, item) => acc + item.quantity, 0);
    const badge = document.getElementById('cart-count');
    if (badge) badge.innerText = count;
}

function logoutUser() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    // Call server side logout if needed, but for now just redirect
    window.location.href = '/logout/';
}

document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();
    // Auth check is now handled server-side in base.html
});
