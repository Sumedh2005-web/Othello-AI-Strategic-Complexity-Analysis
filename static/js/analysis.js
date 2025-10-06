/**
 * Othello Analysis Module
 * Handles rendering of comprehensive game analysis including charts, insights, and strategic breakdowns
 */

class OthelloAnalysis {
    constructor() {
        this.analysis = null;
        this.chartInstances = [];
    }

    render(analysis) {
        this.analysis = analysis;
        console.log('OthelloAnalysis.render called with:', analysis);
        
        try {
            this.clearCharts();
            
            this.renderGameSummary();
            this.renderGameInsights();
            this.renderMoveBreakdown();
            this.renderPositionalAnalysis();
            this.renderPlayerComparison();
            
            // Only render charts if Chart.js is available
            if (typeof Chart !== 'undefined') {
                this.renderEvaluationChart();
                this.renderMoveDifficultyChart();
            } else {
                console.warn('Chart.js not available, skipping charts');
            }
            
            console.log('Analysis rendered successfully');
        } catch (error) {
            console.error('Error in OthelloAnalysis.render:', error);
            throw error;
        }
    }

    clearCharts() {
        // Destroy existing Chart.js instances
        this.chartInstances.forEach(chart => {
            if (chart && typeof chart.destroy === 'function') {
                chart.destroy();
            }
        });
        this.chartInstances = [];
    }

    renderGameSummary() {
        try {
            const summaryContainer = document.getElementById('gameSummary');
            if (!summaryContainer) {
                console.warn('gameSummary element not found');
                return;
            }
    
            const summary = this.analysis.game_summary;
            if (!summary) {
                console.warn('game_summary data not found');
                return;
            }
        const html = `
            <div class="summary-grid">
                <div class="summary-card">
                    <h4>Game Outcome</h4>
                    <div class="outcome-details">
                        <div class="winner ${summary.winner === 1 ? 'black' : summary.winner === 2 ? 'white' : 'tie'}">
                            ${summary.winner === 1 ? 'Black Wins' : summary.winner === 2 ? 'White Wins' : 'Tie Game'}
                        </div>
                        <div class="final-score">${summary.final_score[0]} - ${summary.final_score[1]}</div>
                        <div class="margin">Margin: ${Math.abs(summary.final_score[0] - summary.final_score[1])}</div>
                    </div>
                </div>
                
                <div class="summary-card">
                    <h4>Game Statistics</h4>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <span class="stat-label">Total Moves:</span>
                            <span class="stat-value">${summary.total_moves}</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-label">Duration:</span>
                            <span class="stat-value">${this.formatDuration(summary.game_duration)}</span>
                        </div>
                        <div class="stat-item">
                            <span class="stat-label">Avg Move Time:</span>
                            <span class="stat-value">${(summary.avg_move_time * 1000).toFixed(0)}ms</span>
                        </div>
                    </div>
                </div>
                
                <div class="summary-card">
                    <h4>Key Moments</h4>
                    <div class="key-moments">
                        <div class="moment-item">
                            <span class="moment-label">Largest Lead:</span>
                            <span class="moment-value">${summary.largest_lead}</span>
                        </div>
                        <div class="moment-item">
                            <span class="moment-label">Lead Changes:</span>
                            <span class="moment-value">${summary.lead_changes}</span>
                        </div>
                        <div class="moment-item">
                            <span class="moment-label">Turning Point:</span>
                            <span class="moment-value">Move ${summary.turning_point || 'N/A'}</span>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        summaryContainer.innerHTML = html;
            console.log('Game summary rendered successfully');
        } catch (error) {
            console.error('Error rendering game summary:', error);
        }
    }

    renderEvaluationChart() {
        const canvas = document.getElementById('evaluationChart');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const evaluations = this.analysis.move_evaluations;
        
        // Prepare data
        const labels = evaluations.map((_, index) => index + 1);
        const data = evaluations.map(eval => eval.evaluation);

        const chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Position Evaluation',
                    data: data,
                    borderColor: '#4CAF50',
                    backgroundColor: 'rgba(76, 175, 80, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Position Evaluation Over Time',
                        font: { size: 16 }
                    },
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Move Number'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Evaluation (+ favors Black)'
                        },
                        min: -100,
                        max: 100
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                }
            }
        });

        this.chartInstances.push(chart);
    }

    renderMoveDifficultyChart() {
        const canvas = document.getElementById('moveDifficultyChart');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const moves = this.analysis.move_evaluations;
        
        // Calculate move difficulties (time taken)
        const blackMoves = [];
        const whiteMoves = [];
        const labels = [];

        moves.forEach((move, index) => {
            labels.push(index + 1);
            const timeMs = move.time_taken * 1000;
            
            if (move.player === 1) {
                blackMoves.push(timeMs);
                whiteMoves.push(null);
            } else {
                whiteMoves.push(timeMs);
                blackMoves.push(null);
            }
        });

        const chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Black Move Time',
                        data: blackMoves,
                        backgroundColor: '#333',
                        borderColor: '#000',
                        borderWidth: 1
                    },
                    {
                        label: 'White Move Time',
                        data: whiteMoves,
                        backgroundColor: '#f5f5f5',
                        borderColor: '#ccc',
                        borderWidth: 1
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: 'Move Thinking Time',
                        font: { size: 16 }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Move Number'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Time (milliseconds)'
                        },
                        beginAtZero: true
                    }
                }
            }
        });

        this.chartInstances.push(chart);
    }

    renderPositionalAnalysis() {
        try {
            const container = document.getElementById('positionalAnalysis');
            if (!container) {
                console.warn('positionalAnalysis element not found');
                return;
            }
            
            if (!this.analysis.positional_analysis) {
                console.warn('positional_analysis data not found');
                return;
            }

        const positional = this.analysis.positional_analysis;
        
        const html = `
            <div class="positional-grid">
                <div class="positional-card">
                    <h4>Corner Control</h4>
                    <div class="corner-stats">
                        <div class="player-stat black">
                            <span class="player-name">Black:</span>
                            <span class="stat-value">${positional.corner_control.black}</span>
                        </div>
                        <div class="player-stat white">
                            <span class="player-name">White:</span>
                            <span class="stat-value">${positional.corner_control.white}</span>
                        </div>
                    </div>
                    <div class="corner-importance">
                        <small>Corners are crucial for late-game control</small>
                    </div>
                </div>
                
                <div class="positional-card">
                    <h4>Edge Stability</h4>
                    <div class="edge-stats">
                        <div class="player-stat black">
                            <span class="player-name">Black:</span>
                            <span class="stat-value">${positional.edge_stability.black.toFixed(1)}%</span>
                        </div>
                        <div class="player-stat white">
                            <span class="player-name">White:</span>
                            <span class="stat-value">${positional.edge_stability.white.toFixed(1)}%</span>
                        </div>
                    </div>
                </div>
                
                <div class="positional-card">
                    <h4>Mobility Advantage</h4>
                    <div class="mobility-chart">
                        <div class="mobility-bar">
                            <div class="mobility-fill black" style="width: ${this.calculateMobilityPercentage(positional.mobility.black, positional.mobility.white)}%"></div>
                        </div>
                        <div class="mobility-values">
                            <span class="black-mobility">Black: ${positional.mobility.black}</span>
                            <span class="white-mobility">White: ${positional.mobility.white}</span>
                        </div>
                    </div>
                </div>
                
                <div class="positional-card">
                    <h4>Frontier Discs</h4>
                    <div class="frontier-stats">
                        <div class="player-stat black">
                            <span class="player-name">Black:</span>
                            <span class="stat-value">${positional.frontier_discs.black}</span>
                        </div>
                        <div class="player-stat white">
                            <span class="player-name">White:</span>
                            <span class="stat-value">${positional.frontier_discs.white}</span>
                        </div>
                        <small>Fewer frontier discs = more stable position</small>
                    </div>
                </div>
            </div>
        `;
        
        container.innerHTML = html;
            console.log('Positional analysis rendered successfully');
        } catch (error) {
            console.error('Error rendering positional analysis:', error);
        }
    }

    renderPlayerComparison() {
        try {
            const container = document.getElementById('playerComparison');
            if (!container) {
                console.warn('playerComparison element not found');
                return;
            }
            
            if (!this.analysis.player_comparison) {
                console.warn('player_comparison data not found');
                return;
            }

        const comparison = this.analysis.player_comparison;
        
        const html = `
            <div class="comparison-grid">
                <div class="comparison-header">
                    <div class="player-header black">
                        <h4>Black Player</h4>
                        <div class="algorithm-info">
                            <span class="algorithm-name">${comparison.black.algorithm}</span>
                            <span class="algorithm-type">${this.getAlgorithmDescription(comparison.black.algorithm)}</span>
                        </div>
                    </div>
                    
                    <div class="vs-divider">VS</div>
                    
                    <div class="player-header white">
                        <h4>White Player</h4>
                        <div class="algorithm-info">
                            <span class="algorithm-name">${comparison.white.algorithm}</span>
                            <span class="algorithm-type">${this.getAlgorithmDescription(comparison.white.algorithm)}</span>
                        </div>
                    </div>
                </div>
                
                <div class="performance-metrics">
                    <div class="metric-row">
                        <div class="metric-label">Average Move Time</div>
                        <div class="metric-values">
                            <div class="metric-value black">${(comparison.black.avg_move_time * 1000).toFixed(0)}ms</div>
                            <div class="metric-value white">${(comparison.white.avg_move_time * 1000).toFixed(0)}ms</div>
                        </div>
                    </div>
                    
                    <div class="metric-row">
                        <div class="metric-label">Nodes Explored (Avg)</div>
                        <div class="metric-values">
                            <div class="metric-value black">${this.formatNumber(comparison.black.avg_nodes_explored)}</div>
                            <div class="metric-value white">${this.formatNumber(comparison.white.avg_nodes_explored)}</div>
                        </div>
                    </div>
                    
                    <div class="metric-row">
                        <div class="metric-label">Decision Quality</div>
                        <div class="metric-values">
                            <div class="metric-value black">${comparison.black.decision_quality.toFixed(1)}%</div>
                            <div class="metric-value white">${comparison.white.decision_quality.toFixed(1)}%</div>
                        </div>
                    </div>
                    
                    <div class="metric-row">
                        <div class="metric-label">Blunders</div>
                        <div class="metric-values">
                            <div class="metric-value black error">${comparison.black.blunders}</div>
                            <div class="metric-value white error">${comparison.white.blunders}</div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        container.innerHTML = html;
            console.log('Player comparison rendered successfully');
        } catch (error) {
            console.error('Error rendering player comparison:', error);
        }
    }

    renderGameInsights() {
        const container = document.getElementById('gameInsights');
        if (!container) return;

        const insights = this.analysis.insights;
        
        let html = '<div class="insights-list">';
        
        insights.forEach(insight => {
            const iconClass = this.getInsightIcon(insight.type);
            const importanceClass = insight.importance.toLowerCase();
            
            html += `
                <div class="insight-item ${importanceClass}">
                    <div class="insight-icon">
                        <i class="${iconClass}"></i>
                    </div>
                    <div class="insight-content">
                        <h4 class="insight-title">${insight.title}</h4>
                        <p class="insight-description">${insight.description}</p>
                        ${insight.move_reference ? `<small class="move-ref">Move ${insight.move_reference}</small>` : ''}
                    </div>
                    <div class="insight-importance ${importanceClass}">
                        ${insight.importance}
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        container.innerHTML = html;
    }

    renderMoveBreakdown() {
        const container = document.getElementById('moveBreakdown');
        if (!container) return;

        const moves = this.analysis.move_evaluations;
        const significantMoves = moves.filter(move => 
            Math.abs(move.evaluation_change) > 10 || 
            move.time_taken > 2 || 
            move.nodes_explored > 50000
        );

        let html = '<div class="moves-list">';
        
        significantMoves.slice(-10).forEach(move => {
            const playerClass = move.player === 1 ? 'black' : 'white';
            const playerName = move.player === 1 ? 'Black' : 'White';
            const evalChange = move.evaluation_change;
            const evalClass = evalChange > 0 ? 'positive' : evalChange < 0 ? 'negative' : 'neutral';
            
            html += `
                <div class="move-item">
                    <div class="move-header">
                        <div class="move-number">#${move.move_number}</div>
                        <div class="move-player ${playerClass}">${playerName}</div>
                        <div class="move-position">${this.formatPosition(move.move)}</div>
                    </div>
                    
                    <div class="move-details">
                        <div class="move-stat">
                            <span class="stat-label">Evaluation Change:</span>
                            <span class="stat-value ${evalClass}">${evalChange > 0 ? '+' : ''}${evalChange.toFixed(1)}</span>
                        </div>
                        
                        <div class="move-stat">
                            <span class="stat-label">Time Taken:</span>
                            <span class="stat-value">${(move.time_taken * 1000).toFixed(0)}ms</span>
                        </div>
                        
                        <div class="move-stat">
                            <span class="stat-label">Nodes Explored:</span>
                            <span class="stat-value">${this.formatNumber(move.nodes_explored)}</span>
                        </div>
                    </div>
                    
                    ${move.best_alternatives && move.best_alternatives.length > 0 ? `
                        <div class="move-alternatives">
                            <div class="alternatives-header">Best Alternatives:</div>
                            <div class="alternatives-list">
                                ${move.best_alternatives.slice(0, 3).map(alt => 
                                    `<span class="alternative">${this.formatPosition(alt.move)} (${alt.evaluation.toFixed(1)})</span>`
                                ).join('')}
                            </div>
                        </div>
                    ` : ''}
                </div>
            `;
        });
        
        html += '</div>';
        container.innerHTML = html;
    }

    // Helper methods
    calculateMobilityPercentage(blackMobility, whiteMobility) {
        const total = blackMobility + whiteMobility;
        return total > 0 ? (blackMobility / total) * 100 : 50;
    }

    formatDuration(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    }

    formatNumber(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    }

    formatPosition(move) {
        if (!move || move.length < 2) return 'Pass';
        const letters = 'ABCDEFGH';
        return `${letters[move[1]]}${move[0] + 1}`;
    }

    getAlgorithmDescription(algorithm) {
        const descriptions = {
            'human': 'Human Player',
            'greedy': 'Greedy Algorithm',
            'minimax': 'Minimax Algorithm',
            'alphabeta': 'Alpha-Beta Pruning',
            'mcts': 'Monte Carlo Tree Search'
        };
        return descriptions[algorithm] || algorithm;
    }

    getInsightIcon(type) {
        const icons = {
            'strategic': 'fas fa-chess',
            'tactical': 'fas fa-bolt',
            'positional': 'fas fa-shield-alt',
            'endgame': 'fas fa-flag-checkered',
            'blunder': 'fas fa-exclamation-triangle',
            'brilliant': 'fas fa-star'
        };
        return icons[type] || 'fas fa-info-circle';
    }
}

// Make OthelloAnalysis available globally
window.OthelloAnalysis = OthelloAnalysis;

// Export for standalone use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = OthelloAnalysis;
}

// Debug logging
console.log('OthelloAnalysis class loaded and available globally');

// Test the class
try {
    const testAnalyzer = new OthelloAnalysis();
    console.log('OthelloAnalysis test instance created successfully');
} catch (error) {
    console.error('Failed to create OthelloAnalysis test instance:', error);
}
