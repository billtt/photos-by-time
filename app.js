/**
 * Marathon Event Photos Viewer
 * Loads photos from a JSON config and provides time-based navigation
 */

(function() {
    'use strict';

    // Configuration
    const CONFIG = {
        photosJsonPath: 'photos.json',
        smallPhotosDir: 'photos-small',
        fullPhotosDir: 'photos'
    };

    // State
    let state = {
        photos: [],
        currentIndex: 0,
        totalPhotos: 0,
        isLoading: false,
        isDragging: false
    };

    // DOM Elements
    const elements = {};

    /**
     * Initialize the application
     */
    async function init() {
        cacheElements();
        bindEvents();
        await loadPhotosData();
    }

    /**
     * Cache DOM elements for performance
     */
    function cacheElements() {
        elements.mainPhoto = document.getElementById('mainPhoto');
        elements.photoWrapper = document.getElementById('photoWrapper');
        elements.loadingSpinner = document.getElementById('loadingSpinner');
        elements.captureTime = document.getElementById('captureTime');
        elements.captureDate = document.getElementById('captureDate');
        elements.currentIndex = document.getElementById('currentIndex');
        elements.totalPhotos = document.getElementById('totalPhotos');
        elements.timeSlider = document.getElementById('timeSlider');
        elements.startTime = document.getElementById('startTime');
        elements.endTime = document.getElementById('endTime');
        elements.prevOne = document.getElementById('prevOne');
        elements.nextOne = document.getElementById('nextOne');
    }

    /**
     * Bind event listeners
     */
    function bindEvents() {
        // Navigation buttons
        elements.prevOne.addEventListener('click', () => navigate(-1));
        elements.nextOne.addEventListener('click', () => navigate(1));

        // Slider - track dragging state
        elements.timeSlider.addEventListener('mousedown', () => { state.isDragging = true; });
        elements.timeSlider.addEventListener('touchstart', () => { state.isDragging = true; });
        elements.timeSlider.addEventListener('input', handleSliderInput);
        elements.timeSlider.addEventListener('mouseup', handleSliderRelease);
        elements.timeSlider.addEventListener('touchend', handleSliderRelease);
        elements.timeSlider.addEventListener('change', handleSliderRelease);

        // Photo click to open full resolution
        elements.photoWrapper.addEventListener('click', openFullResolution);

        // Keyboard navigation
        document.addEventListener('keydown', handleKeydown);
    }

    /**
     * Load photos data from JSON
     */
    async function loadPhotosData() {
        try {
            const response = await fetch(CONFIG.photosJsonPath);

            if (!response.ok) {
                throw new Error(`Failed to load photos.json: ${response.status}`);
            }

            const data = await response.json();

            state.photos = data.photos || [];
            state.totalPhotos = data.totalPhotos || state.photos.length;

            if (state.totalPhotos === 0) {
                showError('No photos found', 'Run the scripts to generate photos.json');
                return;
            }

            // Update UI with data
            elements.totalPhotos.textContent = state.totalPhotos;
            elements.timeSlider.max = state.totalPhotos - 1;

            // Set time labels
            if (state.photos.length > 0) {
                elements.startTime.textContent = state.photos[0].time;
                elements.endTime.textContent = state.photos[state.photos.length - 1].time;
            }

            // Load first photo
            showPhoto(0);

        } catch (error) {
            console.error('Error loading photos data:', error);
            showError('Could not load photos', 'Make sure photos.json exists in the project root');
        }
    }

    /**
     * Show error message
     */
    function showError(title, message) {
        const mainContent = document.querySelector('.main-content');
        mainContent.innerHTML = `
            <div class="error-message">
                <h2>${title}</h2>
                <p>${message}</p>
            </div>
        `;
    }

    /**
     * Navigate by offset
     */
    function navigate(offset) {
        const newIndex = Math.max(0, Math.min(state.totalPhotos - 1, state.currentIndex + offset));
        if (newIndex !== state.currentIndex) {
            showPhoto(newIndex);
        }
    }

    /**
     * Handle slider input (while dragging)
     * Only updates the info display, doesn't load the photo
     */
    function handleSliderInput(e) {
        const index = parseInt(e.target.value, 10);
        const photo = state.photos[index];
        if (!photo) return;

        // Update info display only (no photo loading while dragging)
        elements.captureTime.textContent = photo.time;
        elements.captureDate.textContent = photo.date;
        elements.currentIndex.textContent = index + 1;
    }

    /**
     * Handle slider release (when done dragging)
     * Loads the photo at the final position
     */
    function handleSliderRelease(e) {
        if (!state.isDragging) return;
        state.isDragging = false;

        const index = parseInt(elements.timeSlider.value, 10);
        if (index !== state.currentIndex) {
            showPhoto(index);
        }
    }

    /**
     * Handle keyboard navigation
     */
    function handleKeydown(e) {
        switch (e.key) {
            case 'ArrowLeft':
                e.preventDefault();
                navigate(e.shiftKey ? -5 : -1);
                break;
            case 'ArrowRight':
                e.preventDefault();
                navigate(e.shiftKey ? 5 : 1);
                break;
            case 'Home':
                e.preventDefault();
                showPhoto(0);
                break;
            case 'End':
                e.preventDefault();
                showPhoto(state.totalPhotos - 1);
                break;
        }
    }

    /**
     * Show photo at index
     */
    function showPhoto(index) {
        if (index < 0 || index >= state.totalPhotos) return;

        const photo = state.photos[index];
        if (!photo) return;

        state.currentIndex = index;

        // Show loading state
        setLoading(true);

        // Get small photo filename (same name but .jpg extension)
        const smallPhotoFilename = photo.filename.replace(/\.[^.]+$/, '.jpg');
        const smallPhotoPath = `${CONFIG.smallPhotosDir}/${smallPhotoFilename}`;

        // Preload image
        const img = new Image();
        img.onload = () => {
            elements.mainPhoto.src = smallPhotoPath;
            setLoading(false);
        };
        img.onerror = () => {
            // Try original filename if converted name fails
            const fallbackPath = `${CONFIG.smallPhotosDir}/${photo.filename}`;
            elements.mainPhoto.src = fallbackPath;
            setLoading(false);
        };
        img.src = smallPhotoPath;

        // Update info display
        elements.captureTime.textContent = photo.time;
        elements.captureDate.textContent = photo.date;
        elements.currentIndex.textContent = index + 1;

        // Update slider
        elements.timeSlider.value = index;

        // Update button states
        updateButtonStates();
    }

    /**
     * Set loading state
     */
    function setLoading(loading) {
        state.isLoading = loading;
        elements.mainPhoto.classList.toggle('loading', loading);
        elements.loadingSpinner.classList.toggle('active', loading);
    }

    /**
     * Update navigation button states
     */
    function updateButtonStates() {
        const atStart = state.currentIndex === 0;
        const atEnd = state.currentIndex === state.totalPhotos - 1;

        elements.prevOne.disabled = atStart;
        elements.nextOne.disabled = atEnd;
    }

    /**
     * Open full resolution photo in new tab
     */
    function openFullResolution() {
        const photo = state.photos[state.currentIndex];
        if (!photo) return;

        const fullPhotoPath = `${CONFIG.fullPhotosDir}/${photo.filename}`;
        window.open(fullPhotoPath, '_blank');
    }

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();
