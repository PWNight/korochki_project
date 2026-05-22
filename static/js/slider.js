let currentSlide = 0;
const slides = document.querySelectorAll('.slide');

function showSlide(index) {
    if (index >= slides.length) currentSlide = 0;
    else if (index < 0) currentSlide = slides.length - 1;
    else currentSlide = index;

    slides.forEach((slide, i) => {
        slide.classList.remove('active');
        if (i === currentSlide) slide.classList.add('active');
    });
}

function moveSlide(step) {
    showSlide(currentSlide + step);
}

// Автопереключение каждые 3 секунды (Модуль 2)
setInterval(() => {
    moveSlide(1);
}, 3000);