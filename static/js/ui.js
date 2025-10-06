/**
 * UI Utilities and Enhancements
 * Additional UI functionality and improvements for the Othello game
 */

document.addEventListener('DOMContentLoaded', function() {
    // Remove animation from analyze button when clicked
    document.addEventListener('click', function(e) {
        if (e.target.id === 'analyzeGameBtn' || e.target.closest('#analyzeGameBtn')) {
            e.target.style.animation = 'none';
        }
    });
    
    // Add smooth scrolling for any in-page navigation
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Prevent shortcuts if user is typing in an input
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') {
            return;
        }
        
        switch(e.key.toLowerCase()) {
            case 'n':
                if (e.ctrlKey || e.metaKey) {
                    e.preventDefault();
                    document.getElementById('newGameBtn').click();
                }
                break;
            case 'a':
                if (e.ctrlKey || e.metaKey) {
                    e.preventDefault();
                    document.getElementById('analysisBtn').click();
                }
                break;
            case 'h':
                if (!e.ctrlKey && !e.metaKey) {
                    e.preventDefault();
                    document.getElementById('showHintsBtn').click();
                }
                break;
            case 'escape':
                // Close any open modals
                document.querySelectorAll('.modal').forEach(modal => {
                    if (modal.style.display === 'flex') {
                        modal.style.display = 'none';
                    }
                });
                break;
        }
    });
    
    // Add visual feedback for AI moves
    const observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.type === 'childList') {
                mutation.addedNodes.forEach(function(node) {
                    if (node.classList && node.classList.contains('game-piece')) {
                        // Add a subtle glow effect for newly placed pieces
                        node.style.animation = 'pieceGlow 0.6s ease-out';
                        setTimeout(() => {
                            node.style.animation = 'none';
                        }, 600);
                    }
                });
            }
        });
    });
    
    // Observe the game board for changes
    const gameBoard = document.getElementById('gameBoard');
    if (gameBoard) {
        observer.observe(gameBoard, { childList: true, subtree: true });
    }
    
    // Add CSS for piece glow animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes pieceGlow {
            0% {
                box-shadow: 0 0 0 0 rgba(79, 70, 229, 0.7);
                transform: scale(0.8);
            }
            50% {
                box-shadow: 0 0 0 8px rgba(79, 70, 229, 0);
                transform: scale(1.1);
            }
            100% {
                box-shadow: 0 0 0 0 rgba(79, 70, 229, 0);
                transform: scale(1);
            }
        }
        
        .settings-section {
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--border-color);
        }
        
        .settings-section:last-child {
            border-bottom: none;
        }
        
        .form-group {
            margin-bottom: 16px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 500;
            color: var(--text-primary);
        }
        
        .form-group input[type="range"] {
            width: 100%;
            margin: 8px 0;
        }
        
        .form-group small {
            color: var(--text-muted);
            font-size: 0.875rem;
        }
        
        .form-select {
            width: 100%;
            padding: 8px 12px;
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius);
            background: var(--bg-primary);
            color: var(--text-primary);
            font-size: 0.875rem;
        }
        
        .form-select:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
        }
        
        .form-group input[type="checkbox"] {
            margin-right: 8px;
        }
        
        /* Analysis Display Styles */
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-top: 16px;
        }
        
        .summary-item {
            padding: 12px;
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius);
            background: var(--bg-primary);
        }
        
        .insights-list {
            margin-top: 16px;
        }
        
        .insight-item {
            margin-bottom: 16px;
            padding: 16px;
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius);
            background: var(--bg-primary);
        }
        
        .insight-item h4 {
            margin: 0 0 8px 0;
            color: var(--primary-color);
        }
        
        .insight-item p {
            margin: 0;
            color: var(--text-secondary);
        }
        
        .moves-list {
            margin-top: 16px;
        }
        
        .move-item {
            margin-bottom: 12px;
            padding: 12px;
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius);
            background: var(--bg-primary);
        }
        
        .move-header {
            display: flex;
            gap: 12px;
            align-items: center;
            margin-bottom: 8px;
        }
        
        .move-number {
            font-weight: bold;
            color: var(--primary-color);
        }
        
        .move-player.black {
            color: #000;
            font-weight: 500;
        }
        
        .move-player.white {
            color: #666;
            font-weight: 500;
        }
        
        .move-stats {
            display: flex;
            gap: 16px;
            font-size: 0.875rem;
            color: var(--text-muted);
        }
        
        /* Evaluation Trend Styles */
        .evaluation-trend-simple {
            padding: 20px;
        }
        
        .evaluation-points {
            margin-top: 16px;
        }
        
        .eval-point {
            margin-bottom: 12px;
            padding: 10px;
            border-left: 3px solid var(--primary-color);
            background: var(--bg-hover);
            border-radius: 4px;
        }
        
        /* Strategic Patterns Styles */
        .positional-data, .player-comparison-data {
            padding: 20px;
        }
        
        .position-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 16px;
            margin-top: 16px;
        }
        
        .position-item {
            padding: 16px;
            border: 1px solid var(--border-color);
            border-radius: var(--border-radius);
            background: var(--bg-primary);
        }
        
        .position-item h4 {
            margin: 0 0 8px 0;
            color: var(--primary-color);
        }
        
        .position-item small {
            color: var(--text-muted);
            font-style: italic;
        }
        
        .comparison-grid {
            margin-top: 16px;
        }
        
        .comparison-header, .comparison-row {
            display: grid;
            grid-template-columns: 1fr auto 1fr;
            gap: 16px;
            padding: 12px;
            border-bottom: 1px solid var(--border-color);
            align-items: center;
        }
        
        .comparison-header {
            background: var(--bg-hover);
            font-weight: bold;
        }
        
        .player-col {
            text-align: center;
        }
        
        .metric-col, .metric-name {
            text-align: center;
            font-weight: 500;
        }
        
        .player-data {
            text-align: center;
            font-family: monospace;
        }
    `;
    document.head.appendChild(style);
});

// Utility functions
window.GameUI = {
    showNotification: function(message, type = 'info', duration = 4000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        const container = document.getElementById('toastContainer');
        container.appendChild(toast);
        
        setTimeout(() => {
            if (container.contains(toast)) {
                container.removeChild(toast);
            }
        }, duration);
    },
    
    formatTime: function(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    },
    
    formatNumber: function(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    }
};
