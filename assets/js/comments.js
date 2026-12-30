(() => {
  const button = document.getElementById('load-comments');
  const status = document.getElementById('comments-status');
  button.hidden = false;
  button.addEventListener('click', () => {
    button.disabled = true;
    status.textContent = 'Loading comments…';
    const script = document.createElement('script');
    script.src = button.dataset.src;
    script.referrerPolicy = 'no-referrer';
    script.onload = () => {
      button.remove();
      status.textContent = '';
    };
    script.onerror = () => {
      script.remove();
      button.disabled = false;
      status.textContent = 'Disqus could not load. You can try again.';
    };
    document.head.appendChild(script);
  });
})();
