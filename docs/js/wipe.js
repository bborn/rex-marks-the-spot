/**
 * Draft / finished slider.
 * One video holds both pictures side by side, so they can never drift apart.
 * The still images underneath show until the video is ready, or if it can't play.
 */
document.querySelectorAll('.wipe').forEach((box) => {
    const range = box.querySelector('input');
    const button = box.querySelector('.wipe-toggle');
    const set = () => box.style.setProperty('--x', `${range.value}%`);
    range.addEventListener('input', set);
    set();

    const video = document.createElement('video');
    Object.assign(video, { muted: true, loop: true, playsInline: true, preload: 'none', src: box.dataset.video });
    const canvases = ['wipe-final', 'wipe-draft'].map((name) => {
        const canvas = document.createElement('canvas');
        canvas.width = 1280;
        canvas.height = 720;
        canvas.className = name;
        canvas.hidden = true;
        canvas.setAttribute('aria-hidden', 'true');
        box.insertBefore(canvas, range);
        return canvas;
    });
    const contexts = canvases.map((canvas) => canvas.getContext('2d'));

    const draw = () => {
        if (video.readyState >= 2) {
            const half = video.videoWidth / 2;
            contexts[0].drawImage(video, half, 0, half, video.videoHeight, 0, 0, 1280, 720);
            contexts[1].drawImage(video, 0, 0, half, video.videoHeight, 0, 0, 1280, 720);
            canvases.forEach((canvas) => { canvas.hidden = false; });
        }
        if (!video.paused) requestAnimationFrame(draw);
    };
    video.addEventListener('play', () => { button.textContent = 'Pause'; draw(); });
    video.addEventListener('pause', () => { button.textContent = 'Play'; });
    video.addEventListener('error', () => { button.hidden = true; });

    let wanted = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    const play = () => video.play().catch(() => {});
    button.addEventListener('click', () => { wanted = video.paused; wanted ? play() : video.pause(); });
    new IntersectionObserver(([entry]) => {
        if (entry.isIntersecting && wanted) play();
        else if (!entry.isIntersecting) video.pause();
    }).observe(box);
});
