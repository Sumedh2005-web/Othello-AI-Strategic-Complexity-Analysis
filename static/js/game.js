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
        this.applySettings();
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
        
        // Analysis tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const targetTab = e.target.dataset.tab;
                this.switchAnalysisTab(targetTab);
            });
        });
        
        // Settings button handler
        document.getElementById('settingsBtn').addEventListener('click', () => {
            this.showSettingsModal();
        });
        
        // Settings modal handlers
        document.getElementById('saveSettings').addEventListener('click', () => {
            this.saveSettings();
        });
        
        document.getElementById('aiDelaySlider').addEventListener('input', (e) => {
            document.getElementById('aiDelayValue').textContent = e.target.value + 's';
        });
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
        // Auto-request AI move after a configurable delay
        if (this.isCurrentPlayerAI() && !this.gameState.game_over && !this.pendingAIMove) {
            const aiDelay = parseFloat(localStorage.getItem('aiDelay')) || 0.5;
            setTimeout(() => {
                this.requestAIMove();
            }, aiDelay * 1000);  // Convert seconds to milliseconds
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
        
        // Check if auto-analysis is enabled and show analysis
        const autoAnalysis = localStorage.getItem('autoAnalysis');
        if (autoAnalysis === 'true') {
            setTimeout(() => {
                this.hideGameOverOverlay();
                this.showAnalysisModal();
            }, 2000);
        }
        
        // Make the analyze button more prominent
        const analyzeBtn = document.getElementById('analyzeGameBtn');
        analyzeBtn.style.animation = 'pulse 2s infinite';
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
    
    switchAnalysisTab(tabName) {
        // Remove active class from all tabs and content
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
        
        // Add active class to selected tab and content
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        document.getElementById(`${tabName}Tab`).classList.add('active');
    }
    
    showSettingsModal() {
        this.loadSettingsToModal();
        document.getElementById('settingsModal').style.display = 'flex';
    }
    
    loadSettingsToModal() {
        // Load saved settings from localStorage
        const aiDelay = localStorage.getItem('aiDelay') || '0.5';
        const animationSpeed = localStorage.getItem('animationSpeed') || 'normal';
        const showValidMoves = localStorage.getItem('showValidMoves') !== 'false';
        const showEvaluation = localStorage.getItem('showEvaluation') !== 'false';
        const autoAnalysis = localStorage.getItem('autoAnalysis') === 'true';
        const soundEffects = localStorage.getItem('soundEffects') !== 'false';
        
        document.getElementById('aiDelaySlider').value = aiDelay;
        document.getElementById('aiDelayValue').textContent = aiDelay + 's';
        document.getElementById('animationSpeed').value = animationSpeed;
        document.getElementById('showValidMoves').checked = showValidMoves;
        document.getElementById('showEvaluation').checked = showEvaluation;
        document.getElementById('autoAnalysis').checked = autoAnalysis;
        document.getElementById('soundEffects').checked = soundEffects;
    }
    
    saveSettings() {
        // Save settings to localStorage
        const aiDelay = document.getElementById('aiDelaySlider').value;
        const animationSpeed = document.getElementById('animationSpeed').value;
        const showValidMoves = document.getElementById('showValidMoves').checked;
        const showEvaluation = document.getElementById('showEvaluation').checked;
        const autoAnalysis = document.getElementById('autoAnalysis').checked;
        const soundEffects = document.getElementById('soundEffects').checked;
        
        localStorage.setItem('aiDelay', aiDelay);
        localStorage.setItem('animationSpeed', animationSpeed);
        localStorage.setItem('showValidMoves', showValidMoves);
        localStorage.setItem('showEvaluation', showEvaluation);
        localStorage.setItem('autoAnalysis', autoAnalysis);
        localStorage.setItem('soundEffects', soundEffects);
        
        this.hideAllModals();
        this.showToast('Settings saved!', 'success');
        
        // Apply settings immediately
        this.applySettings();
    }
    
    applySettings() {
        const showEvaluation = localStorage.getItem('showEvaluation') !== 'false';
        const evaluationDisplay = document.querySelector('.evaluation-display');
        if (evaluationDisplay) {
            evaluationDisplay.style.display = showEvaluation ? 'block' : 'none';
        }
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
        console.log('renderAnalysis called with:', analysis);
        
        // Simple fallback display if OthelloAnalysis class fails
        if (!window.OthelloAnalysis) {
            console.error('OthelloAnalysis class not found, using simple display');
            this.renderSimpleAnalysis(analysis);
            return;
        }
        
        // Initialize analysis renderer if not already done
        if (!this.analysisRenderer) {
            try {
                this.analysisRenderer = new OthelloAnalysis();
                console.log('OthelloAnalysis renderer created');
            } catch (error) {
                console.error('Failed to create OthelloAnalysis:', error);
                this.renderSimpleAnalysis(analysis);
                return;
            }
        }
        
        try {
            // Render the analysis in the modal
            this.analysisRenderer.render(analysis);
            console.log('Analysis rendered successfully');
        } catch (error) {
            console.error('Error rendering analysis:', error);
            this.renderSimpleAnalysis(analysis);
        }
    }
    
    renderSimpleAnalysis(analysis) {
        console.log('Using simple analysis display');
        
        // Simple analysis display as fallback
        const gameSummary = document.getElementById('gameSummary');
        const gameInsights = document.getElementById('gameInsights');
        
        if (gameSummary && analysis.game_summary) {
            const summary = analysis.game_summary;
            gameSummary.innerHTML = `
                <div class="analysis-overview">
                    <h3>Game Results</h3>
                    <div class="summary-grid">
                        <div class="summary-item">
                            <strong>Winner:</strong> ${summary.winner === 1 ? 'Black' : summary.winner === 2 ? 'White' : 'Tie'}
                        </div>
                        <div class="summary-item">
                            <strong>Final Score:</strong> ${summary.final_score[0]} - ${summary.final_score[1]}
                        </div>
                        <div class="summary-item">
                            <strong>Total Moves:</strong> ${summary.total_moves}
                        </div>
                        <div class="summary-item">
                            <strong>Game Duration:</strong> ${summary.game_duration.toFixed(1)}s
                        </div>
                        <div class="summary-item">
                            <strong>Average Move Time:</strong> ${(summary.avg_move_time * 1000).toFixed(0)}ms
                        </div>
                    </div>
                </div>
            `;
        }
        
        if (gameInsights && analysis.insights) {
            let html = '<div class="insights-list"><h3>Key Insights</h3>';
            
            analysis.insights.forEach(insight => {
                html += `
                    <div class="insight-item">
                        <h4>${insight.title}</h4>
                        <p>${insight.description}</p>
                        ${insight.move_reference ? `<small>Move ${insight.move_reference}</small>` : ''}
                    </div>
                `;
            });
            
            html += '</div>';
            gameInsights.innerHTML = html;
        }
        
        // Show move evaluations in the moves tab
        const moveBreakdown = document.getElementById('moveBreakdown');
        if (moveBreakdown && analysis.move_evaluations) {
            let html = '<div class="moves-list"><h3>Move Analysis</h3>';
            
            analysis.move_evaluations.slice(-10).forEach(move => {
                const playerName = move.player === 1 ? 'Black' : 'White';
                const playerClass = move.player === 1 ? 'black' : 'white';
                
                html += `
                    <div class="move-item">
                        <div class="move-header">
                            <span class="move-number">#${move.move_number}</span>
                            <span class="move-player ${playerClass}">${playerName}</span>
                            <span class="move-position">${this.formatMove(move.move)}</span>
                        </div>
                        <div class="move-stats">
                            <span>Eval: ${move.evaluation.toFixed(1)}</span>
                            <span>Time: ${(move.time_taken * 1000).toFixed(0)}ms</span>
                            <span>Change: ${move.evaluation_change > 0 ? '+' : ''}${move.evaluation_change.toFixed(1)}</span>
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
            moveBreakdown.innerHTML = html;
        }
        
        // Add evaluation trend data (simple text-based version)
        const evaluationChart = document.getElementById('evaluationChart');
        if (evaluationChart && analysis.move_evaluations) {
            // Replace canvas with simple evaluation data since Chart.js might not be available
            const evaluationContainer = evaluationChart.parentElement;
            evaluationContainer.innerHTML = `
                <div class="evaluation-trend-simple">
                    <h3>Position Evaluation Trend</h3>
                    <div class="evaluation-data">
                        <p><strong>Game Progression Analysis:</strong></p>
                        <div class="evaluation-points">
                            ${this.createEvaluationPoints(analysis.move_evaluations)}
                        </div>
                    </div>
                </div>
            `;
        }
        
        // Add strategic patterns content
        const positionalAnalysis = document.getElementById('positionalAnalysis');
        const playerComparison = document.getElementById('playerComparison');
        
        if (positionalAnalysis && analysis.positional_analysis) {
            const pos = analysis.positional_analysis;
            positionalAnalysis.innerHTML = `
                <div class="positional-data">
                    <h3>Positional Analysis</h3>
                    <div class="position-grid">
                        <div class="position-item">
                            <h4>Corner Control</h4>
                            <div>Black: ${pos.corner_control.black} | White: ${pos.corner_control.white}</div>
                            <small>Corners provide stable positions</small>
                        </div>
                        <div class="position-item">
                            <h4>Edge Stability</h4>
                            <div>Black: ${pos.edge_stability.black.toFixed(1)}% | White: ${pos.edge_stability.white.toFixed(1)}%</div>
                            <small>Stable edge pieces are hard to flip</small>
                        </div>
                        <div class="position-item">
                            <h4>Mobility</h4>
                            <div>Black: ${pos.mobility.black} | White: ${pos.mobility.white}</div>
                            <small>Number of available moves</small>
                        </div>
                    </div>
                </div>
            `;
        }
        
        if (playerComparison && analysis.player_comparison) {
            const comp = analysis.player_comparison;
            playerComparison.innerHTML = `
                <div class="player-comparison-data">
                    <h3>Player Performance Comparison</h3>
                    <div class="comparison-grid">
                        <div class="comparison-header">
                            <div class="player-col"><strong>Black Player</strong></div>
                            <div class="metric-col"><strong>Metric</strong></div>
                            <div class="player-col"><strong>White Player</strong></div>
                        </div>
                        
                        <div class="comparison-row">
                            <div class="player-data">${comp.black.algorithm}</div>
                            <div class="metric-name">Algorithm</div>
                            <div class="player-data">${comp.white.algorithm}</div>
                        </div>
                        
                        <div class="comparison-row">
                            <div class="player-data">${(comp.black.avg_move_time * 1000).toFixed(0)}ms</div>
                            <div class="metric-name">Avg Move Time</div>
                            <div class="player-data">${(comp.white.avg_move_time * 1000).toFixed(0)}ms</div>
                        </div>
                        
                        <div class="comparison-row">
                            <div class="player-data">${comp.black.decision_quality.toFixed(1)}%</div>
                            <div class="metric-name">Decision Quality</div>
                            <div class="player-data">${comp.white.decision_quality.toFixed(1)}%</div>
                        </div>
                        
                        <div class="comparison-row">
                            <div class="player-data">${comp.black.blunders}</div>
                            <div class="metric-name">Blunders</div>
                            <div class="player-data">${comp.white.blunders}</div>
                        </div>
                    </div>
                </div>
            `;
        }
        
        this.showToast('Analysis displayed successfully!', 'success');
    }
    
    createEvaluationPoints(moveEvaluations) {
        if (!moveEvaluations || moveEvaluations.length === 0) {
            return '<p>No evaluation data available</p>';
        }
        
        // Show key evaluation points throughout the game
        const keyPoints = [];
        const interval = Math.max(1, Math.floor(moveEvaluations.length / 8));
        
        for (let i = 0; i < moveEvaluations.length; i += interval) {
            const move = moveEvaluations[i];
            const evaluation = move.evaluation;
            const advantage = evaluation > 0 ? 'Black' : evaluation < 0 ? 'White' : 'Even';
            const strength = Math.abs(evaluation);
            
            keyPoints.push(`
                <div class="eval-point">
                    <strong>Move ${move.move_number}:</strong> 
                    ${evaluation > 0 ? '+' : ''}${evaluation.toFixed(1)} 
                    (<em>${advantage} ${strength > 50 ? 'strong' : strength > 20 ? 'slight' : 'minimal'} advantage</em>)
                </div>
            `);
        }
        
        return keyPoints.join('');
    }
    
    formatMove(move) {
        if (!move || move.length < 2) return 'Pass';
        const letters = 'ABCDEFGH';
        return `${letters[move[1]]}${move[0] + 1}`;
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
