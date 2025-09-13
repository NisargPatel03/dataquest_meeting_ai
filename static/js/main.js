/**
 * VibeNote - Main JavaScript functionality
 * Handles common UI interactions and utilities
 */

// Global VibeNote object
window.VibeNote = {
    // Configuration
    config: {
        socketUrl: window.location.origin,
        audioChunkSize: 1000, // milliseconds
        maxTranscriptLines: 100
    },

    // Utility functions
    utils: {
        /**
         * Format timestamp for display
         */
        formatTime: function(timestamp) {
            const date = new Date(timestamp);
            return date.toLocaleTimeString('en-US', {
                hour12: true,
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit'
            });
        },

        /**
         * Generate unique ID
         */
        generateId: function() {
            return Math.random().toString(36).substr(2, 9) + Date.now().toString(36);
        },

        /**
         * Debounce function calls
         */
        debounce: function(func, wait) {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    clearTimeout(timeout);
                    func(...args);
                };
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
            };
        },

        /**
         * Show notification
         */
        showNotification: function(message, type = 'info') {
            // Create notification element
            const notification = document.createElement('div');
            notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
            notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
            notification.innerHTML = `
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            `;

            document.body.appendChild(notification);

            // Auto-remove after 5 seconds
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.remove();
                }
            }, 5000);
        },

        /**
         * Copy text to clipboard
         */
        copyToClipboard: function(text) {
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text).then(() => {
                    this.showNotification('Copied to clipboard!', 'success');
                });
            } else {
                // Fallback for older browsers
                const textArea = document.createElement('textarea');
                textArea.value = text;
                document.body.appendChild(textArea);
                textArea.select();
                document.execCommand('copy');
                document.body.removeChild(textArea);
                this.showNotification('Copied to clipboard!', 'success');
            }
        },

        /**
         * Download text as file
         */
        downloadText: function(text, filename) {
            const blob = new Blob([text], { type: 'text/plain' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }
    },

    // Audio utilities
    audio: {
        /**
         * Check if browser supports required audio features
         */
        checkSupport: function() {
            const support = {
                mediaRecorder: typeof MediaRecorder !== 'undefined',
                getUserMedia: navigator.mediaDevices && navigator.mediaDevices.getUserMedia,
                webAudio: typeof AudioContext !== 'undefined' || typeof webkitAudioContext !== 'undefined'
            };

            if (!support.mediaRecorder) {
                VibeNote.utils.showNotification(
                    'Your browser does not support audio recording. Please use a modern browser like Chrome, Firefox, or Edge.',
                    'warning'
                );
            }

            return support;
        },

        /**
         * Get audio constraints
         */
        getAudioConstraints: function() {
            return {
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true,
                    sampleRate: 16000,
                    channelCount: 1
                }
            };
        },

        /**
         * Create audio visualizer
         */
        createVisualizer: function(audioContext, analyser) {
            const canvas = document.createElement('canvas');
            canvas.width = 300;
            canvas.height = 60;
            canvas.style.width = '100%';
            canvas.style.height = '60px';
            canvas.style.borderRadius = '8px';

            const ctx = canvas.getContext('2d');
            const bufferLength = analyser.frequencyBinCount;
            const dataArray = new Uint8Array(bufferLength);

            const draw = () => {
                requestAnimationFrame(draw);
                analyser.getByteFrequencyData(dataArray);

                ctx.fillStyle = '#f8f9fa';
                ctx.fillRect(0, 0, canvas.width, canvas.height);

                const barWidth = (canvas.width / bufferLength) * 2.5;
                let barHeight;
                let x = 0;

                for (let i = 0; i < bufferLength; i++) {
                    barHeight = (dataArray[i] / 255) * canvas.height;

                    const gradient = ctx.createLinearGradient(0, canvas.height, 0, canvas.height - barHeight);
                    gradient.addColorStop(0, '#007bff');
                    gradient.addColorStop(1, '#80bdff');

                    ctx.fillStyle = gradient;
                    ctx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);

                    x += barWidth + 1;
                }
            };

            draw();
            return canvas;
        }
    },

    // Socket.IO utilities
    socket: {
        connection: null,
        reconnectAttempts: 0,
        maxReconnectAttempts: 5,

        /**
         * Initialize socket connection
         */
        init: function(url = window.location.origin) {
            this.connection = io(url, {
                transports: ['websocket', 'polling'],
                timeout: 20000,
                forceNew: true
            });

            this.connection.on('connect', () => {
                console.log('Socket connected');
                this.reconnectAttempts = 0;
                VibeNote.utils.showNotification('Connected to server', 'success');
            });

            this.connection.on('disconnect', (reason) => {
                console.log('Socket disconnected:', reason);
                VibeNote.utils.showNotification('Disconnected from server', 'warning');
            });

            this.connection.on('connect_error', (error) => {
                console.error('Socket connection error:', error);
                this.handleReconnect();
            });

            return this.connection;
        },

        /**
         * Handle reconnection logic
         */
        handleReconnect: function() {
            if (this.reconnectAttempts < this.maxReconnectAttempts) {
                this.reconnectAttempts++;
                const delay = Math.pow(2, this.reconnectAttempts) * 1000;
                
                console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);
                
                setTimeout(() => {
                    this.connection.connect();
                }, delay);
            } else {
                VibeNote.utils.showNotification(
                    'Unable to connect to server. Please refresh the page.',
                    'danger'
                );
            }
        },

        /**
         * Emit event with error handling
         */
        emit: function(event, data, callback) {
            if (this.connection && this.connection.connected) {
                this.connection.emit(event, data, callback);
            } else {
                console.error('Socket not connected');
                VibeNote.utils.showNotification('Not connected to server', 'danger');
            }
        }
    },

    // UI components
    components: {
        /**
         * Create loading spinner
         */
        createSpinner: function(text = 'Loading...') {
            const spinner = document.createElement('div');
            spinner.className = 'd-flex align-items-center justify-content-center p-4';
            spinner.innerHTML = `
                <div class="spinner-border text-primary me-3" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <span>${text}</span>
            `;
            return spinner;
        },

        /**
         * Create progress bar
         */
        createProgressBar: function(progress = 0, label = '') {
            const progressBar = document.createElement('div');
            progressBar.className = 'progress mb-2';
            progressBar.innerHTML = `
                <div class="progress-bar" role="progressbar" style="width: ${progress}%">
                    ${label}
                </div>
            `;
            return progressBar;
        },

        /**
         * Create status badge
         */
        createStatusBadge: function(status, text) {
            const badge = document.createElement('span');
            badge.className = `badge bg-${status}`;
            badge.textContent = text;
            return badge;
        }
    },

    // Initialize application
    init: function() {
        console.log('Initializing VibeNote...');
        
        // Check browser support
        const support = this.audio.checkSupport();
        if (!support.mediaRecorder || !support.getUserMedia) {
            console.warn('Browser does not support required audio features');
        }

        // Initialize socket connection
        this.socket.init();

        // Set up global error handling
        window.addEventListener('error', (event) => {
            console.error('Global error:', event.error);
            this.utils.showNotification('An error occurred. Please try again.', 'danger');
        });

        // Set up unhandled promise rejection handling
        window.addEventListener('unhandledrejection', (event) => {
            console.error('Unhandled promise rejection:', event.reason);
            this.utils.showNotification('An error occurred. Please try again.', 'danger');
        });

        console.log('VibeNote initialized successfully');
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    VibeNote.init();
});

// Export for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = VibeNote;
}
