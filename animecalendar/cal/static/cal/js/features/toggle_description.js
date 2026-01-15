function toggleDescription(id, btn) {
    const element = document.getElementById(id);
    if (element) {
        element.classList.toggle('description-clamped');
        if (element.classList.contains('description-clamped')) {
            btn.textContent = 'Read more';
        } else {
            btn.textContent = 'Show less';
        }
    }
}
