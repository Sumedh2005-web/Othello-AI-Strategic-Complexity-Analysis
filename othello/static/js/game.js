/**
 * Othello Web Game - Main Game Logic
 * Handles board interactions, real-time updates, and game state management
 */

class OthelloGame {
    constructor() {
        this.gameId = null;
        this.gameState = null;
        this.socket = null;
        this.algorithms = {};
        this.gameStartTime = null;
        this.gameTimer = null;
        this.showingHints = false;
        this.pendingAIMove = false;
        
        this.initializeSocket();
        this.bindEvents();
        this.loadAlgorithms();
    }
    
    initializeSocket() {
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('Connected to server');
        });
        
        this.socket.on('game_joined', (data) => {
            console.log('Joined game:', data.game_id);
            this.gameState = data.game_state;
            this.updateUI();
        });
        
        this.socket.on('game_update', (data) => {
            console.log('Game updated:', data);
            this.gameState = data.game_state;
            this.updateUI();
            
            // Show AI stats if available
            if (data.ai_stats) {
                this.showAIStats(data.ai_stats);
            }
            
            // Auto-trigger AI move if needed
            this.handleAITurn();
        });
        
        this.socket.on('error', (data) => {
            console.error('Socket error:', data);
            this.showToast(data.message, 'error');
        });
    }
    
    bindEvents() {
        // Header buttons
        document.getElementById('newGameBtn').addEventListener('click', () => {
            this.showNewGameModal();
        });
        
        document.getElementById('analysisBtn').addEventListener('click', () => {
            if (this.gameId) {
                this.showAnalysisModal();
            } else {
                this.showToast('No game to analyze', 'warning');
            }
        });
        
        // Game controls
        document.getElementById('showHintsBtn').addEventListener('click', () => {
            this.toggleHints();
        });
        
        document.getElementById('aiMoveBtn').addEventListener('click', () => {
            this.requestAIMove();
        });
        
        // Modal events
        this.bindModalEvents();
        
        // Game over events
        document.getElementById('newGameFromOverlay').addEventListener('click', () => {
            this.hideGameOverOverlay();
            this.showNewGameModal();
        });
        
        document.getElementById('analyzeGameBtn').addEventListener('click', () => {
            this.hideGameOverOverlay();
            this.showAnalysisModal();
        });
    }
    
    bindModalEvents() {
        // New Game Modal
        const newGameModal = document.getElementById('newGameModal');
        const newGameForm = document.getElementById('newGameForm');
        
        // Close modal events
        document.querySelectorAll('.modal-close').forEach(btn => {
            btn.addEventListener('click', () => {
                this.hideAllModals();
            });
        });
        
        // Modal backdrop clicks
        document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
            backdrop.addEventListener('click', () => {
                this.hideAllModals();
            });
        });
        
        // New game form submission
        newGameForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.createNewGame();
        });
        
        // Player type changes
        document.getElementById('player1Type').addEventListener('change', (e) => {
            this.updatePlayerConfig(1, e.target.value);
        });
        
        document.getElementById('player2Type').addEventListener('change', (e) => {
            this.updatePlayerConfig(2, e.target.value);
        });
        
        // Initialize player configs
        this.updatePlayerConfig(2, 'alphabeta');
    }
    
    async loadAlgorithms() {
        try {
            const response = await fetch('/api/algorithms');
            this.algorithms = await response.json();
        } catch (error) {
            console.error('Failed to load algorithms:', error);
        }
    }
    
    updatePlayerConfig(playerNum, algorithmType) {
        const configContainer = document.getElementById(`player${playerNum}Config`);
        
        if (algorithmType === 'human') {
            configContainer.style.display = 'none';
            return;
        }
        
        configContainer.style.display = 'block';
        
        if (!this.algorithms.algorithms || !this.algorithms.algorithms[algorithmType]) {
            return;
        }
        
        const algorithm = this.algorithms.algorithms[algorithmType];
        const parameters = algorithm.parameters;
        
        let html = `<h4>${algorithm.name} Configuration</h4>`;
        html += `<p class="algorithm-description">${algorithm.description}</p>`;
        html += `<p class="complexity-info">Complexity: ${algorithm.complexity}</p>`;
        
        for (const [paramName, paramConfig] of Object.entries(parameters)) {
            html += `
                <div class="form-group">
                    <label>${paramConfig.description}</label>
                    <input type="${paramConfig.type === 'int' ? 'number' : 'text'}" 
                           name="${paramName}" 
                           value="${paramConfig.default}"
                           min="${paramConfig.min || ''}"
                           max="${paramConfig.max || ''}"
                           class="form-select">
                    <small>Default: ${paramConfig.default}</small>
                </div>
            `;
        }
        
        configContainer.innerHTML = html;
    }
    
    async createNewGame() {
        const formData = new FormData(document.getElementById('newGameForm'));
        
        // Collect player configurations
        const player1Type = formData.get('player1_type');
        const player2Type = formData.get('player2_type');
        
        const gameConfig = {
            player1_type: player1Type,
            player2_type: player2Type,
            player1_config: this.collectPlayerConfig(1, player1Type),
            player2_config: this.collectPlayerConfig(2, player2Type)
        };
        
        console.log('Creating game with config:', gameConfig);
        this.showLoading('Creating new game...');
        
        try {
            const response = await fetch('/api/games', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(gameConfig)
            });
            
            console.log('Response status:', response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error('Server error:', errorText);
                throw new Error(`Server error: ${response.status} - ${errorText}`);
            }
            
            const data = await response.json();
            console.log('Response data:', data);
            
            if (data.success) {
                this.gameId = data.game_id;
                this.gameState = data.game_state;
                this.gameStartTime = Date.now();
                
                // Join the game room for real-time updates
                this.socket.emit('join_game', { game_id: this.gameId });
                
                this.hideAllModals();
                this.hideLoading();
                this.initializeBoard();
                this.updateUI();
                this.startGameTimer();
                
                // Handle AI turn if needed
                this.handleAITurn();
                
                this.showToast('New game started!', 'success');
            } else {
                throw new Error(data.error || 'Failed to create game');
            }
        } catch (error) {
            console.error('Error creating game:', error);
            this.hideLoading();
            this.showToast(error.message, 'error');
        }
    }
    
    collectPlayerConfig(playerNum, algorithmType) {
        if (algorithmType === 'human') {
            return {};
        }
        
        const configContainer = document.getElementById(`player${playerNum}Config`);
        const inputs = configContainer.querySelectorAll('input');
        const config = {};
        
        inputs.forEach(input => {
            const value = input.type === 'number' ? parseInt(input.value) : input.value;
            config[input.name] = value;
        });
        
        return config;
    }
    
    initializeBoard() {
        const board = document.getElementById('gameBoard');
        if (!board) {
            console.error('Game board element not found!');
            return;
        }
        
        console.log('Initializing board...');
        board.innerHTML = '';
        board.style.display = 'grid';
        board.style.visibility = 'visible';
        
        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const cell = document.createElement('div');
                cell.className = 'board-cell';
                cell.dataset.row = row;
                cell.dataset.col = col;
                cell.style.display = 'flex';
                cell.style.visibility = 'visible';
                
                // Add visual feedback
                cell.addEventListener('mouseenter', () => {
                    if (!this.gameState || this.gameState.game_over) return;
                    if (this.isCurrentPlayerAI()) return;
                    
                    const validMoves = this.gameState.valid_moves || [];
                    const isValid = validMoves.some(move => move[0] === row && move[1] === col);
                    if (isValid) {
                        cell.style.transform = 'scale(1.05)';
                    }
                });
                
                cell.addEventListener('mouseleave', () => {
                    cell.style.transform = 'scale(1)';
                });
                
                cell.addEventListener('click', () => {
                    this.handleCellClick(row, col);
                });
                
                board.appendChild(cell);
            }
        }
        
        console.log('Board initialized with 64 cells');
    }
    
    updateUI() {
        if (!this.gameState) return;
        
        this.updateBoard();
        this.updateScore();
        this.updateCurrentPlayer();
        this.updateEvaluation();
        this.updateMoveHistory();
        this.updateQuickAnalysis();
        this.updateGameControls();
        
        if (this.gameState.game_over) {
            this.showGameOverOverlay();
        }
    }
    
    updateBoard() {
        const boardData = this.gameState.board;
        const validMoves = this.gameState.valid_moves;
        
        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const cell = document.querySelector(`[data-row="${row}"][data-col="${col}"]`);
                if (!cell) continue;
                
                // Clear previous classes
                cell.className = 'board-cell';
                cell.innerHTML = '';
                
                // Add piece if present
                const piece = boardData[row][col];
                if (piece !== 0) {
                    const pieceEl = document.createElement('div');
                    pieceEl.className = `game-piece ${piece === 1 ? 'black' : 'white'}`;
                    cell.appendChild(pieceEl);
                }
                
                // Mark valid moves if showing hints
                if (this.showingHints && validMoves.some(move => move[0] === row && move[1] === col)) {
                    cell.classList.add('valid-move');
                }
                
                // Mark last move
                if (this.gameState.last_move && 
                    this.gameState.last_move.move && 
                    this.gameState.last_move.move[0] === row && 
                    this.gameState.last_move.move[1] === col) {
                    cell.classList.add('last-move');
                }
            }
        }
    }
    
    updateScore() {
        const [blackScore, whiteScore] = this.gameState.score;
        
        document.getElementById('blackScore').textContent = blackScore;
        document.getElementById('whiteScore').textContent = whiteScore;
        
        // Update score bar
        const total = blackScore + whiteScore;
        const blackPercentage = total > 0 ? (blackScore / total) * 100 : 50;
        document.getElementById('scoreBar').style.width = `${blackPercentage}%`;
    }
    
    updateCurrentPlayer() {
        const currentPlayerEl = document.getElementById('currentPlayer');
        const playerPiece = currentPlayerEl.querySelector('.player-piece');
        const playerName = currentPlayerEl.querySelector('.player-name');
        
        if (this.gameState.current_player === 1) {
            playerPiece.className = 'player-piece black';
            playerName.textContent = 'Black';
        } else {
            playerPiece.className = 'player-piece white';
            playerName.textContent = 'White';
        }
        
        // Update move count
        document.getElementById('moveCount').textContent = this.gameState.move_count;
    }
    
    updateEvaluation() {
        const evaluation = this.gameState.evaluation;
        const evaluationValue = document.getElementById('evaluationValue');
        const evaluationFill = document.getElementById('evaluationFill');
        
        evaluationValue.textContent = evaluation.toFixed(1);
        
        // Convert evaluation to position on bar (0-100%)
        // Clamp evaluation between -100 and +100 for display
        const clampedEval = Math.max(-100, Math.min(100, evaluation));
        const position = ((clampedEval + 100) / 200) * 100;
        
        evaluationFill.style.left = `calc(${position}% - 2px)`;
    }
    
    updateMoveHistory() {
        const moveHistoryList = document.getElementById('moveHistoryList');
        
        if (!this.gameState.last_move || this.gameState.move_count === 0) {
            moveHistoryList.innerHTML = '<div class="no-moves">No moves yet</div>';
            return;
        }
        
        // For simplicity, just show the last few moves
        // In a full implementation, you'd want to show all moves
        moveHistoryList.innerHTML = '';
        
        if (this.gameState.last_move && this.gameState.last_move.move) {
            const moveItem = document.createElement('div');
            moveItem.className = 'move-item';
            
            const moveNumber = document.createElement('span');
            moveNumber.className = 'move-number';
            moveNumber.textContent = this.gameState.move_count;
            
            const moveDetails = document.createElement('div');
            moveDetails.className = 'move-details';
            
            const movePiece = document.createElement('div');
            movePiece.className = `move-piece ${this.gameState.last_move.player === 1 ? 'black' : 'white'}`;
            
            const movePosition = document.createElement('span');
            movePosition.className = 'move-position';
            movePosition.textContent = `${this.gameState.last_move.move[0]},${this.gameState.last_move.move[1]}`;
            
            moveDetails.appendChild(movePiece);
            moveDetails.appendChild(movePosition);
            
            const moveTime = document.createElement('span');
            moveTime.className = 'move-time';
            moveTime.textContent = 'now';
            
            moveItem.appendChild(moveNumber);
            moveItem.appendChild(moveDetails);
            moveItem.appendChild(moveTime);
            
            moveHistoryList.appendChild(moveItem);
        }
    }
    
    updateQuickAnalysis() {
        // Update corner control
        let blackCorners = 0, whiteCorners = 0;
        const corners = [[0,0], [0,7], [7,0], [7,7]];
        
        corners.forEach(([row, col]) => {
            const piece = this.gameState.board[row][col];
            if (piece === 1) blackCorners++;
            else if (piece === 2) whiteCorners++;
        });
        
        document.querySelector('.black-corners').textContent = `Black: ${blackCorners}`;
        document.querySelector('.white-corners').textContent = `White: ${whiteCorners}`;
        
        // Update mobility
        const mobility = this.gameState.valid_moves.length;
        document.getElementById('currentMobility').textContent = `${mobility} moves available`;
    }
    
    updateGameControls() {
        const aiMoveBtn = document.getElementById('aiMoveBtn');
        const isCurrentPlayerAI = this.isCurrentPlayerAI();
        
        if (isCurrentPlayerAI && !this.gameState.game_over) {
            aiMoveBtn.style.display = 'inline-flex';
        } else {
            aiMoveBtn.style.display = 'none';
        }
    }
    
    isCurrentPlayerAI() {
        if (!this.gameState) return false;
        
        const currentPlayer = this.gameState.current_player;
        const playerType = currentPlayer === 1 ? this.gameState.player1_type : this.gameState.player2_type;
        
        return playerType !== 'human';
    }
    
    async handleCellClick(row, col) {
        if (!this.gameId || this.gameState.game_over || this.pendingAIMove) return;
        
        // Check if it's a human player's turn
        if (this.isCurrentPlayerAI()) {
            this.showToast('It\'s the AI\'s turn', 'warning');
            return;
        }
        
        // Check if move is valid
        const validMoves = this.gameState.valid_moves;
        const isValidMove = validMoves.some(move => move[0] === row && move[1] === col);
        
        if (!isValidMove) {
            this.showToast('Invalid move', 'error');
            return;
        }
        
        try {
            const response = await fetch(`/api/games/${this.gameId}/moves`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ row, col })
            });
            
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Move failed');
            }
            
            // Animate piece placement
            this.animatePiecePlacement(row, col);
            
        } catch (error) {
            console.error('Error making move:', error);
            this.showToast(error.message, 'error');
        }
    }
    
    animatePiecePlacement(row, col) {
        const cell = document.querySelector(`[data-row="${row}"][data-col="${col}"]`);
        const piece = cell.querySelector('.game-piece');
        
        if (piece) {
            piece.classList.add('placing');
            setTimeout(() => {
                piece.classList.remove('placing');
            }, 400);
        }
    }
    
    async requestAIMove() {
        if (!this.gameId || this.gameState.game_over || this.pendingAIMove) return;
        
        if (!this.isCurrentPlayerAI()) {
            this.showToast('It\'s not the AI\'s turn', 'warning');
            return;
        }
        
        this.pendingAIMove = true;
        this.showAIThinking();
        
        try {
            const response = await fetch(`/api/games/${this.gameId}/ai_move`, {
                method: 'POST'
            });
            
            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'AI move failed');
            }
            
            // Animate AI move
            if (data.move) {
                this.animatePiecePlacement(data.move[0], data.move[1]);
            }
            
        } catch (error) {
            console.error('Error getting AI move:', error);
            this.showToast(error.message, 'error');
        } finally {
            this.pendingAIMove = false;
            this.hideAIThinking();
        }
    }
    
    handleAITurn() {
        // Auto-request AI move after a short delay
        if (this.isCurrentPlayerAI() && !this.gameState.game_over && !this.pendingAIMove) {
            setTimeout(() => {
                this.requestAIMove();
            }, 1000);
        }
    }
    
    toggleHints() {
        this.showingHints = !this.showingHints;
        const btn = document.getElementById('showHintsBtn');
        
        if (this.showingHints) {
            btn.classList.add('active');
            btn.innerHTML = '<i class="fas fa-eye-slash"></i> Hide Valid Moves';
        } else {
            btn.classList.remove('active');
            btn.innerHTML = '<i class="fas fa-lightbulb"></i> Show Valid Moves';
        }
        
        this.updateBoard();
    }
    
    showAIThinking() {
        document.getElementById('aiStatus').style.display = 'block';
    }
    
    hideAIThinking() {
        document.getElementById('aiStatus').style.display = 'none';
    }
    
    showAIStats(stats) {
        const aiAlgorithm = document.getElementById('aiAlgorithm');
        const aiNodes = document.getElementById('aiNodes');
        const aiTime = document.getElementById('aiTime');
        
        aiAlgorithm.textContent = stats.algorithm || '-';
        aiNodes.textContent = stats.nodes_explored || '-';
        aiTime.textContent = stats.time_taken ? stats.time_taken.toFixed(3) : '-';
    }
    
    startGameTimer() {
        if (this.gameTimer) {
            clearInterval(this.gameTimer);
        }
        
        this.gameTimer = setInterval(() => {
            if (this.gameStartTime) {
                const elapsed = Math.floor((Date.now() - this.gameStartTime) / 1000);
                const minutes = Math.floor(elapsed / 60);
                const seconds = elapsed % 60;
                
                document.getElementById('gameTime').textContent = 
                    `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            }
        }, 1000);
    }
    
    showGameOverOverlay() {
        const overlay = document.getElementById('gameOverOverlay');
        const winnerText = document.getElementById('winnerText');
        const winnerPiece = document.getElementById('winnerPiece');
        const finalScore = document.getElementById('finalScore');
        
        const [blackScore, whiteScore] = this.gameState.score;
        const winner = this.gameState.winner;
        
        if (winner === 1) {
            winnerText.textContent = 'Black Wins!';
            winnerPiece.className = 'winner-piece black';
        } else if (winner === 2) {
            winnerText.textContent = 'White Wins!';
            winnerPiece.className = 'winner-piece white';
        } else {
            winnerText.textContent = 'It\'s a Tie!';
            winnerPiece.className = 'winner-piece';
        }
        
        finalScore.textContent = `${blackScore} - ${whiteScore}`;
        overlay.style.display = 'flex';
        
        // Stop game timer
        if (this.gameTimer) {
            clearInterval(this.gameTimer);
        }
    }
    
    hideGameOverOverlay() {
        document.getElementById('gameOverOverlay').style.display = 'none';
    }
    
    showNewGameModal() {
        document.getElementById('newGameModal').style.display = 'flex';
    }
    
    async showAnalysisModal() {
        if (!this.gameId) return;
        
        document.getElementById('analysisModal').style.display = 'flex';
        this.showLoading('Analyzing game...');
        
        try {
            const response = await fetch(`/api/games/${this.gameId}/analysis`);
            const analysis = await response.json();
            
            if (analysis.error) {
                throw new Error(analysis.error);
            }
            
            this.hideLoading();
            this.renderAnalysis(analysis);
            
        } catch (error) {
            console.error('Error loading analysis:', error);
            this.hideLoading();
            this.showToast('Analysis not available yet', 'warning');
        }
    }
    
    hideAllModals() {
        document.querySelectorAll('.modal').forEach(modal => {
            modal.style.display = 'none';
        });
    }
    
    showLoading(message = 'Loading...') {
        const overlay = document.getElementById('loadingOverlay');
        const text = overlay.querySelector('.loading-text');
        text.textContent = message;
        overlay.style.display = 'flex';
    }
    
    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }
    
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        
        container.appendChild(toast);
        
        // Auto remove after 4 seconds
        setTimeout(() => {
            if (container.contains(toast)) {
                container.removeChild(toast);
            }
        }, 4000);
    }
    
    renderAnalysis(analysis) {
        // This will be implemented in analysis.js
        console.log('Analysis data:', analysis);
    }
}

// Initialize game when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.othelloGame = new OthelloGame();
    
    // Initialize empty board for visual purposes
    window.othelloGame.initializeBoard();
    
    console.log('Othello game initialized');
});

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = OthelloGame;
}
