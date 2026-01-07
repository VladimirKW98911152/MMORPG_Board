document.addEventListener('DOMContentLoaded', function() {
    const slides = document.querySelectorAll('#background-slider .slide');
    const dotsContainer = document.createElement('div');
    dotsContainer.className = 'slider-dots';
    
    let currentSlide = 0;
    let slideInterval;
    const slideDuration = 5000;
    
    slides.forEach((slide, index) => {
        const dot = document.createElement('div');
        dot.className = 'slider-dot';
        if (index === 0) dot.classList.add('active');
        
        dot.addEventListener('click', () => {
            goToSlide(index);
            resetInterval();
        });
        
        dotsContainer.appendChild(dot);
    });
    
    document.body.appendChild(dotsContainer);
    
    function goToSlide(n) {
        slides[currentSlide].classList.remove('active');
        dotsContainer.children[currentSlide].classList.remove('active');
        
        currentSlide = (n + slides.length) % slides.length;
        
        slides[currentSlide].classList.add('active');
        dotsContainer.children[currentSlide].classList.add('active');
    }
    
    function nextSlide() {
        goToSlide(currentSlide + 1);
    }
    
    function prevSlide() {
        goToSlide(currentSlide - 1);
    }
    
    function resetInterval() {
        clearInterval(slideInterval);
        slideInterval = setInterval(nextSlide, slideDuration);
    }
    
    function initSlider() {
        slides[0].classList.add('active');
        
        slideInterval = setInterval(nextSlide, slideDuration);
        
        if (window.innerWidth > 992) {
            document.addEventListener('mousemove', parallaxEffect);
        }
    }
    
    function parallaxEffect(e) {
        const mouseX = e.clientX / window.innerWidth;
        const mouseY = e.clientY / window.innerHeight;
        
        slides.forEach(slide => {
            const x = (mouseX - 0.5) * 30;
            const y = (mouseY - 0.5) * 30;
            
            slide.style.transform = `translate(${x}px, ${y}px)`;
        });
    }
    
    dotsContainer.addEventListener('mouseenter', () => {
        clearInterval(slideInterval);
    });
    
    dotsContainer.addEventListener('mouseleave', () => {
        resetInterval();
    });
    
    document.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft') {
            prevSlide();
            resetInterval();
        } else if (e.key === 'ArrowRight') {
            nextSlide();
            resetInterval();
        } else if (e.key === ' ') {
            if (slideInterval) {
                clearInterval(slideInterval);
                slideInterval = null;
            } else {
                resetInterval();
            }
        }
    });
    
    initSlider();
    
    document.addEventListener('visibilitychange', function() {
        if (document.hidden) {
            clearInterval(slideInterval);
        } else {
            resetInterval();
        }
    });
    
    window.addEventListener('resize', function() {
        if (window.innerWidth <= 992) {
            document.removeEventListener('mousemove', parallaxEffect);
            slides.forEach(slide => {
                slide.style.transform = 'none';
            });
        } else {
            document.addEventListener('mousemove', parallaxEffect);
        }
    });
    
    function preloadImages() {
        slides.forEach(slide => {
            const img = new Image();
            img.src = slide.style.backgroundImage.slice(5, -2);
        });
    }
    
    preloadImages();
});
