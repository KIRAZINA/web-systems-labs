// Невеличкий скрипт для ручного розкриття мобільного меню (доступний при ?nav=open).
(function () {
    var params = new URLSearchParams(window.location.search);
    if (params.get('nav') !== 'open') {
        return;
    }
    var toggle = document.querySelector('.navbar-toggler');
    var target = document.getElementById('mainNav');
    if (toggle && target && !target.classList.contains('show')) {
        if (window.bootstrap) {
            window.bootstrap.Collapse.getOrCreateInstance(target).show();
        } else {
            target.classList.add('show');
        }
    }
})();
