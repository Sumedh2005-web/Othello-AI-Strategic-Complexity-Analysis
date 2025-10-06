"""
Othello Web Application
Flask backend for the web-based Othello game with AI analysis.
"""

from flask import Flask, render_template, jsonify, request, session
from flask_socketio import SocketIO, emit, join_room, leave_room
import uuid
import json
import time
from datetime import datetime

# Import our Othello modules
from board import OthelloBoard
from evaluation import OthelloEvaluator
from greedy import GreedyPlayer
from minimax import MinimaxPlayer
from alphabeta import AlphaBetaPlayer
from mcts import MCTSPlayer
from analysis import OthelloAnalyzer
from play import GameManager

app = Flask(__name__)
app.config['SECRET_KEY'] = 'othello_ai_secret_key_2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global game storage
games = {}
game_manager = GameManager()
analyzer = OthelloAnalyzer()

class WebGame:
    """Web-based game wrapper for Othello."""
    
    def __init__(self, game_id, player1_type='human', player2_type='alphabeta', **kwargs):
        self.game_id = game_id
        self.board = OthelloBoard()
        self.move_history = []
        self.evaluations = []
        self.start_time = time.time()
        self.status = 'active'
        self.spectators = set()
        
        # Create players
        self.player1_type = player1_type
        self.player2_type = player2_type
        
        # Analysis data (initialize before creating players)
        self.evaluator = OthelloEvaluator()
        
        self.player1 = self._create_player(player1_type, 1, **kwargs.get('player1_config', {}))
        self.player2 = self._create_player(player2_type, 2, **kwargs.get('player2_config', {}))
        
        # Game state
        self.current_player_id = 1
        self.players = {1: None, 2: None}  # Socket IDs for human players
        self.last_move_time = time.time()
    
    def _create_player(self, player_type, player_num, **config):
        """Create a player instance."""
        if player_type == 'human':
            return None  # Human players handled by web interface
        elif player_type == 'greedy':
            return GreedyPlayer(player_num, self.evaluator)
        elif player_type == 'minimax':
            depth = config.get('depth', 3)  # Reduced from 4 for faster play
            return MinimaxPlayer(player_num, depth, self.evaluator)
        elif player_type == 'alphabeta':
            depth = config.get('depth', 4)  # Reduced from 6 for faster play
            return AlphaBetaPlayer(player_num, depth, self.evaluator)
        elif player_type == 'mcts':
            simulations = config.get('simulations', 500)  # Reduced from 1000 for faster play
            return MCTSPlayer(player_num, simulations, evaluator=self.evaluator)
        else:
            return GreedyPlayer(player_num, self.evaluator)
    
    def get_game_state(self):
        """Get current game state for web interface."""
        valid_moves = self.board.get_valid_moves()
        current_eval = self.evaluator.evaluate_position(self.board, 1) if not self.board.game_over else 0
        
        return {
            'game_id': self.game_id,
            'board': self.board.get_board_state(),
            'current_player': self.board.current_player,
            'valid_moves': valid_moves,
            'score': self.board.get_score(),
            'game_over': self.board.game_over,
            'winner': self.board.get_winner(),
            'move_count': len(self.move_history),
            'player1_type': self.player1_type,
            'player2_type': self.player2_type,
            'evaluation': current_eval,
            'last_move': self.move_history[-1] if self.move_history else None,
            'game_duration': time.time() - self.start_time
        }
    
    def make_move(self, row, col, player_id=None):
        """Make a move on the board."""
        if self.board.game_over:
            return False, "Game is over"
        
        if not self.board.is_valid_move(row, col):
            return False, "Invalid move"
        
        # Record move
        move_start_time = time.time()
        old_score = self.board.get_score()
        
        success = self.board.make_move(row, col)
        if not success:
            return False, "Move failed"
        
        # Record move data
        move_time = time.time() - move_start_time
        evaluation = self.evaluator.evaluate_position(self.board, 1)
        
        move_data = {
            'move_number': len(self.move_history) + 1,
            'player': 3 - self.board.current_player,  # Player who just moved
            'move': (row, col),
            'time_taken': move_time,
            'evaluation': evaluation,
            'score_before': old_score,
            'score_after': self.board.get_score(),
            'timestamp': datetime.now().isoformat()
        }
        
        self.move_history.append(move_data)
        self.evaluations.append(evaluation)
        self.last_move_time = time.time()
        
        # Check if game is over
        if self.board.game_over:
            self.status = 'completed'
        
        return True, "Move successful"
    
    def get_ai_move(self):
        """Get AI move for current player."""
        current_player_num = self.board.current_player
        
        if current_player_num == 1 and self.player1:
            player = self.player1
        elif current_player_num == 2 and self.player2:
            player = self.player2
        else:
            return None, None  # Human player
        
        move, stats = player.get_move(self.board)
        return move, stats
    
    def get_analysis(self):
        """Get game analysis."""
        if not self.move_history:
            return None
        
        # Create game data in format expected by analyzer
        game_data = {
            'status': self.status,
            'players': {
                1: {'name': f'Player 1 ({self.player1_type})', 'stats': {'algorithm': self.player1_type}},
                2: {'name': f'Player 2 ({self.player2_type})', 'stats': {'algorithm': self.player2_type}}
            },
            'winner': self.board.get_winner(),
            'final_score': self.board.get_score(),
            'moves': len(self.move_history),
            'duration': time.time() - self.start_time,
            'move_history': self.move_history,
            'evaluations': self.evaluations
        }
        
        try:
            return analyzer.analyze_strategic_performance(game_data)
        except Exception as e:
            print(f"Analysis error: {e}")
            return None

@app.route('/')
def index():
    """Main game page."""
    return render_template('index.html')

@app.route('/api/games', methods=['POST'])
def create_game():
    """Create a new game."""
    data = request.json
    game_id = str(uuid.uuid4())
    
    player1_type = data.get('player1_type', 'human')
    player2_type = data.get('player2_type', 'alphabeta')
    player1_config = data.get('player1_config', {})
    player2_config = data.get('player2_config', {})
    
    game = WebGame(
        game_id, 
        player1_type, 
        player2_type,
        player1_config=player1_config,
        player2_config=player2_config
    )
    
    games[game_id] = game
    
    return jsonify({
        'success': True,
        'game_id': game_id,
        'game_state': game.get_game_state()
    })

@app.route('/api/games/<game_id>')
def get_game_state(game_id):
    """Get current game state."""
    if game_id not in games:
        return jsonify({'error': 'Game not found'}), 404
    
    game = games[game_id]
    return jsonify(game.get_game_state())

@app.route('/api/games/<game_id>/moves', methods=['POST'])
def make_move(game_id):
    """Make a move in the game."""
    if game_id not in games:
        return jsonify({'error': 'Game not found'}), 404
    
    game = games[game_id]
    data = request.json
    
    row = data.get('row')
    col = data.get('col')
    
    if row is None or col is None:
        return jsonify({'error': 'Missing row or col'}), 400
    
    success, message = game.make_move(row, col)
    
    if success:
        # Emit update to all connected clients
        socketio.emit('game_update', {
            'game_id': game_id,
            'game_state': game.get_game_state()
        }, room=game_id)
        
        return jsonify({
            'success': True,
            'message': message,
            'game_state': game.get_game_state()
        })
    else:
        return jsonify({'error': message}), 400

@app.route('/api/games/<game_id>/ai_move', methods=['POST'])
def get_ai_move(game_id):
    """Get AI move for current player."""
    if game_id not in games:
        return jsonify({'error': 'Game not found'}), 404
    
    game = games[game_id]
    
    move, stats = game.get_ai_move()
    
    if move is None:
        return jsonify({'error': 'No AI move available (human player or no valid moves)'}), 400
    
    # Make the AI move
    success, message = game.make_move(move[0], move[1])
    
    if success:
        # Emit update to all connected clients
        socketio.emit('game_update', {
            'game_id': game_id,
            'game_state': game.get_game_state(),
            'ai_stats': stats
        }, room=game_id)
        
        return jsonify({
            'success': True,
            'move': move,
            'stats': stats,
            'game_state': game.get_game_state()
        })
    else:
        return jsonify({'error': message}), 400

@app.route('/api/games/<game_id>/analysis')
def get_game_analysis(game_id):
    """Get game analysis."""
    if game_id not in games:
        return jsonify({'error': 'Game not found'}), 404
    
    game = games[game_id]
    analysis = game.get_analysis()
    
    if analysis:
        return jsonify(analysis)
    else:
        return jsonify({'error': 'Analysis not available'}), 400

@app.route('/api/algorithms')
def get_algorithms():
    """Get available AI algorithms and their configurations."""
    return jsonify({
        'algorithms': {
            'greedy': {
                'name': 'Greedy',
                'description': 'Fast algorithm that picks the best immediate move',
                'complexity': 'O(b)',
                'parameters': {}
            },
            'minimax': {
                'name': 'Minimax',
                'description': 'Classic game tree search with perfect play (optimized for speed)',
                'complexity': 'O(b^d)',
                'parameters': {
                    'depth': {
                        'type': 'int',
                        'default': 3,
                        'min': 2,
                        'max': 6,
                        'description': 'Search depth (lower = faster)'
                    }
                }
            },
            'alphabeta': {
                'name': 'Alpha-Beta',
                'description': 'Optimized minimax with branch pruning (fast and strong)',
                'complexity': 'O(b^(d/2))',
                'parameters': {
                    'depth': {
                        'type': 'int',
                        'default': 4,
                        'min': 2,
                        'max': 8,
                        'description': 'Search depth (lower = faster)'
                    }
                }
            },
            'mcts': {
                'name': 'MCTS',
                'description': 'Monte Carlo Tree Search with UCT (balanced speed/strength)',
                'complexity': 'O(N×L)',
                'parameters': {
                    'simulations': {
                        'type': 'int',
                        'default': 500,
                        'min': 100,
                        'max': 2000,
                        'description': 'Number of simulations (lower = faster)'
                    }
                }
            }
        }
    })

# WebSocket events for real-time game updates
@socketio.on('join_game')
def on_join_game(data):
    """Join a game room for real-time updates."""
    game_id = data['game_id']
    join_room(game_id)
    
    if game_id in games:
        emit('game_joined', {
            'game_id': game_id,
            'game_state': games[game_id].get_game_state()
        })
    else:
        emit('error', {'message': 'Game not found'})

@socketio.on('leave_game')
def on_leave_game(data):
    """Leave a game room."""
    game_id = data['game_id']
    leave_room(game_id)
    emit('game_left', {'game_id': game_id})

@socketio.on('request_game_state')
def on_request_game_state(data):
    """Request current game state."""
    game_id = data['game_id']
    
    if game_id in games:
        emit('game_update', {
            'game_id': game_id,
            'game_state': games[game_id].get_game_state()
        })

if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    import os
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)
    
    print("🎮 Starting Othello Web Server...")
    print("📡 Server will be available at: http://localhost:5000")
    print("🚀 Features: Real-time gameplay, AI opponents, Strategic analysis")
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
