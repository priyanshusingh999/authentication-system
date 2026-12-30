
const scripts = [
    '/static/js/login.js',
    '/static/js/signup.js'
];

scripts.forEach(src => {
    const script = document.createElement('script');
    script.src = src;
    script.async = false; // Script load Order maintain rakhne ke liye
    document.head.appendChild(script);
});