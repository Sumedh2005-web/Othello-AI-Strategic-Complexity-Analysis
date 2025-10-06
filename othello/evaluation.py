"""
Othello Evaluation Heuristics
Implements various position evaluation functions for strategic analysis.
"""

import math
from typing import List, Tuple, Dict
from board import OthelloBoard

class OthelloEvaluator:
    """
    Evaluates Othello board positions using multiple heuristics.
    Higher scores favor the maximizing player.
    """
    
    def __init__(self, size: int = 8):
        self.size = size
        self.corner_positions = [(0, 0), (0, size-1), (size-1, 0), (size-1, size-1)]
        
        # Position weights for positional evaluation
        self.position_weights = self._create_position_weights()
        
        # X-squares (adjacent to corners) - generally bad positions
        self.x_squares = [
            (1, 1), (1, size-2), (size-2, 1), (size-2, size-2)
        ]
    
    def _create_position_weights(self) -> List[List[int]]:
        """Create position weight matrix for static evaluation."""
        weights = [[0 for _ in range(self.size)] for _ in range(self.size)]
        
        # Corners are most valuable
        for r, c in self.corner_positions:
            weights[r][c] = 100
        
        # Edges are valuable
        for i in range(self.size):
            if weights[0][i] == 0:  # Not corner
                weights[0][i] = 20
            if weights[self.size-1][i] == 0:
                weights[self.size-1][i] = 20
            if weights[i][0] == 0:
                weights[i][0] = 20
            if weights[i][self.size-1] == 0:
                weights[i][self.size-1] = 20
        
        # X-squares (next to corners) are dangerous
        x_squares = [(1, 1), (1, self.size-2), (self.size-2, 1), (self.size-2, self.size-2)]
        for r, c in x_squares:
            if 0 <= r < self.size and 0 <= c < self.size:
                weights[r][c] = -50
        
        # C-squares (next to X-squares on edges) are risky
        c_squares = [(0, 1), (0, self.size-2), (1, 0), (1, self.size-1),
                     (self.size-2, 0), (self.size-2, self.size-1),
                     (self.size-1, 1), (self.size-1, self.size-2)]
        
        for r, c in c_squares:
            if 0 <= r < self.size and 0 <= c < self.size and weights[r][c] == 0:
                weights[r][c] = -20
        
        # Center squares have neutral value
        for r in range(2, self.size-2):
            for c in range(2, self.size-2):
                if weights[r][c] == 0:
                    weights[r][c] = 1
        
        return weights
    
    def evaluate_position(self, board: OthelloBoard, player: int, 
                         weights: Dict[str, float] = None) -> float:
        """
        Comprehensive position evaluation using multiple heuristics.
        
        Args:
            board: Current board state
            player: Player to evaluate for (1 or 2)
            weights: Weights for different evaluation components
            
        Returns:
            Evaluation score (positive favors player, negative favors opponent)
        """
        if weights is None:
            weights = {
                'piece_count': 1.0,
                'mobility': 5.0,
                'corner': 25.0,
                'position': 3.0,
                'edge': 5.0,
                'stability': 10.0
            }
        
        score = 0.0
        opponent = 3 - player
        
        # 1. Piece Count Heuristic
        player_pieces = board.count_pieces(player)
        opponent_pieces = board.count_pieces(opponent)
        
        if player_pieces + opponent_pieces > 0:
            piece_ratio = (player_pieces - opponent_pieces) / (player_pieces + opponent_pieces)
            score += weights['piece_count'] * piece_ratio * 100
        
        # 2. Mobility Heuristic (very important in Othello)
        player_moves = len(board.get_valid_moves(player))
        opponent_moves = len(board.get_valid_moves(opponent))
        
        if player_moves + opponent_moves > 0:
            mobility_ratio = (player_moves - opponent_moves) / (player_moves + opponent_moves)
            score += weights['mobility'] * mobility_ratio * 100
        
        # 3. Corner Control
        corner_score = self._evaluate_corners(board, player, opponent)
        score += weights['corner'] * corner_score
        
        # 4. Positional Heuristic
        position_score = self._evaluate_positions(board, player, opponent)
        score += weights['position'] * position_score
        
        # 5. Edge Control
        edge_score = self._evaluate_edges(board, player, opponent)
        score += weights['edge'] * edge_score
        
        # 6. Stability (pieces that cannot be flipped)
        stability_score = self._evaluate_stability(board, player, opponent)
        score += weights['stability'] * stability_score
        
        return score
    
    def _evaluate_corners(self, board: OthelloBoard, player: int, opponent: int) -> float:
        """Evaluate corner control."""
        player_corners = sum(1 for r, c in self.corner_positions if board.board[r][c] == player)
        opponent_corners = sum(1 for r, c in self.corner_positions if board.board[r][c] == opponent)
        
        if player_corners + opponent_corners == 0:
            return 0
        
        return (player_corners - opponent_corners) / 4 * 100
    
    def _evaluate_positions(self, board: OthelloBoard, player: int, opponent: int) -> float:
        """Evaluate based on positional weights."""
        player_score = 0
        opponent_score = 0
        
        for r in range(self.size):
            for c in range(self.size):
                if board.board[r][c] == player:
                    player_score += self.position_weights[r][c]
                elif board.board[r][c] == opponent:
                    opponent_score += self.position_weights[r][c]
        
        max_possible_score = sum(max(0, self.position_weights[r][c]) 
                                for r in range(self.size) for c in range(self.size))
        
        if max_possible_score == 0:
            return 0
        
        return (player_score - opponent_score) / max_possible_score * 100
    
    def _evaluate_edges(self, board: OthelloBoard, player: int, opponent: int) -> float:
        """Evaluate edge control."""
        player_edges = 0
        opponent_edges = 0
        
        # Count edge pieces (excluding corners)
        for i in range(1, self.size - 1):
            # Top and bottom edges
            if board.board[0][i] == player:
                player_edges += 1
            elif board.board[0][i] == opponent:
                opponent_edges += 1
                
            if board.board[self.size-1][i] == player:
                player_edges += 1
            elif board.board[self.size-1][i] == opponent:
                opponent_edges += 1
            
            # Left and right edges
            if board.board[i][0] == player:
                player_edges += 1
            elif board.board[i][0] == opponent:
                opponent_edges += 1
                
            if board.board[i][self.size-1] == player:
                player_edges += 1
            elif board.board[i][self.size-1] == opponent:
                opponent_edges += 1
        
        total_edges = (self.size - 2) * 4
        if total_edges == 0:
            return 0
        
        return (player_edges - opponent_edges) / total_edges * 100
    
    def _evaluate_stability(self, board: OthelloBoard, player: int, opponent: int) -> float:
        """Evaluate piece stability (simplified version)."""
        player_stable = self._count_stable_pieces(board, player)
        opponent_stable = self._count_stable_pieces(board, opponent)
        
        total_pieces = board.count_pieces(player) + board.count_pieces(opponent)
        if total_pieces == 0:
            return 0
        
        return (player_stable - opponent_stable) / total_pieces * 100
    
    def _count_stable_pieces(self, board: OthelloBoard, player: int) -> int:
        """Count stable pieces (simplified: corners and edges next to corners)."""
        stable = 0
        
        # Corners are always stable once captured
        for r, c in self.corner_positions:
            if board.board[r][c] == player:
                stable += 1
        
        # Edge pieces next to captured corners are stable
        for r, c in self.corner_positions:
            if board.board[r][c] == player:
                # Check adjacent edge positions
                directions = []
                if r == 0:
                    directions.extend([(0, 1), (0, -1)] if c in [0, self.size-1] else [])
                if r == self.size-1:
                    directions.extend([(0, 1), (0, -1)] if c in [0, self.size-1] else [])
                if c == 0:
                    directions.extend([(1, 0), (-1, 0)] if r in [0, self.size-1] else [])
                if c == self.size-1:
                    directions.extend([(1, 0), (-1, 0)] if r in [0, self.size-1] else [])
                
                for dr, dc in directions:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < self.size and 0 <= nc < self.size and
                        board.board[nr][nc] == player and 
                        (nr == 0 or nr == self.size-1 or nc == 0 or nc == self.size-1)):
                        stable += 1
        
        return stable
    
    def get_move_quality(self, board: OthelloBoard, move: Tuple[int, int], 
                        player: int) -> str:
        """
        Classify move quality based on evaluation change.
        
        Args:
            board: Current board state
            move: Move to evaluate (row, col)
            player: Player making the move
            
        Returns:
            Move quality classification: 'Optimal', 'Good', 'Inaccuracy', 'Mistake', 'Blunder'
        """
        # Get current evaluation
        current_eval = self.evaluate_position(board, player)
        
        # Make move and get new evaluation
        test_board = board.copy()
        test_board.make_move(move[0], move[1], player)
        new_eval = self.evaluate_position(test_board, player)
        
        # Get all possible moves and their evaluations
        valid_moves = board.get_valid_moves(player)
        if not valid_moves:
            return 'No moves'
        
        best_eval = float('-inf')
        move_evals = []
        
        for test_move in valid_moves:
            temp_board = board.copy()
            temp_board.make_move(test_move[0], test_move[1], player)
            eval_score = self.evaluate_position(temp_board, player)
            move_evals.append(eval_score)
            best_eval = max(best_eval, eval_score)
        
        # Calculate evaluation loss
        eval_loss = best_eval - new_eval
        
        # Classify based on evaluation loss
        if eval_loss <= 5:
            return 'Optimal'
        elif eval_loss <= 15:
            return 'Good'
        elif eval_loss <= 30:
            return 'Inaccuracy'
        elif eval_loss <= 60:
            return 'Mistake'
        else:
            return 'Blunder'
    
    def get_strategic_features(self, board: OthelloBoard, player: int) -> Dict[str, float]:
        """
        Get detailed strategic features for analysis.
        
        Args:
            board: Current board state
            player: Player to analyze
            
        Returns:
            Dictionary of strategic features
        """
        opponent = 3 - player
        
        features = {}
        
        # Basic counts
        features['piece_count'] = board.count_pieces(player)
        features['opponent_pieces'] = board.count_pieces(opponent)
        features['mobility'] = len(board.get_valid_moves(player))
        features['opponent_mobility'] = len(board.get_valid_moves(opponent))
        
        # Corner and edge control
        corners_controlled = sum(1 for r, c in self.corner_positions if board.board[r][c] == player)
        features['corners_controlled'] = corners_controlled
        
        edges_controlled = 0
        for i in range(self.size):
            for j in [0, self.size-1]:
                if board.board[i][j] == player:
                    edges_controlled += 1
                if board.board[j][i] == player and j != i:  # Avoid double counting corners
                    edges_controlled += 1
        features['edges_controlled'] = edges_controlled
        
        # Stability
        features['stable_pieces'] = self._count_stable_pieces(board, player)
        
        # Position quality
        position_score = 0
        for r in range(self.size):
            for c in range(self.size):
                if board.board[r][c] == player:
                    position_score += self.position_weights[r][c]
        features['position_quality'] = position_score
        
        return features
