"""
Alpha-Beta Pruning Algorithm for Othello
Optimized Minimax with branch pruning for better performance.
"""

import time
import math
from typing import Tuple, Optional, Dict, Any, List
from board import OthelloBoard
from evaluation import OthelloEvaluator

class AlphaBetaPlayer:
    """
    Alpha-Beta pruning player that searches the game tree efficiently.
    
    Time Complexity: O(b^(d/2)) in best case, O(b^d) in worst case
    Space Complexity: O(d * board_size)
    """
    
    def __init__(self, player: int, depth: int = 6, evaluator: OthelloEvaluator = None):
        """
        Initialize the Alpha-Beta player.
        
        Args:
            player: Player number (1 for Black, 2 for White)
            depth: Maximum search depth
            evaluator: Position evaluator instance
        """
        self.player = player
        self.depth = depth
        self.evaluator = evaluator if evaluator else OthelloEvaluator()
        
        # Statistics tracking
        self.nodes_explored = 0
        self.nodes_pruned = 0
        self.total_time = 0.0
        self.move_count = 0
        self.max_depth_reached = 0
        
        self.name = f"Alpha-Beta Player {player} (depth {depth})"
    
    def get_move(self, board: OthelloBoard) -> Tuple[Optional[Tuple[int, int]], Dict[str, Any]]:
        """
        Get the best move using alpha-beta pruning.
        
        Args:
            board: Current board state
            
        Returns:
            Tuple of (best_move, statistics)
            best_move: (row, col) tuple or None if no moves available
            statistics: Dictionary containing search statistics
        """
        start_time = time.time()
        self.nodes_explored = 0
        self.nodes_pruned = 0
        self.max_depth_reached = 0
        
        valid_moves = board.get_valid_moves(self.player)
        
        if not valid_moves:
            end_time = time.time()
            stats = {
                'algorithm': 'Alpha-Beta',
                'nodes_explored': self.nodes_explored,
                'nodes_pruned': self.nodes_pruned,
                'time_taken': end_time - start_time,
                'moves_evaluated': 0,
                'best_evaluation': None,
                'depth': self.depth,
                'max_depth_reached': 0,
                'pruning_efficiency': 0.0
            }
            return None, stats
        
        best_move = None
        best_value = float('-inf')
        move_evaluations = []
        alpha = float('-inf')
        beta = float('inf')
        
        # Sort moves for better pruning (heuristic move ordering)
        ordered_moves = self._order_moves(board, valid_moves)
        
        # Evaluate each possible move using alpha-beta pruning
        for move in ordered_moves:
            # Create a copy of the board and make the move
            test_board = board.copy()
            test_board.make_move(move[0], move[1], self.player)
            
            # Run alpha-beta from opponent's perspective
            value = self._alpha_beta(test_board, self.depth - 1, alpha, beta, False)
            move_evaluations.append((move, value))
            
            # Update best move
            if value > best_value:
                best_value = value
                best_move = move
            
            # Update alpha for root level
            alpha = max(alpha, value)
        
        end_time = time.time()
        time_taken = end_time - start_time
        
        # Update statistics
        self.total_time += time_taken
        self.move_count += 1
        
        # Calculate pruning efficiency
        total_possible_nodes = self._estimate_total_nodes(len(valid_moves), self.depth)
        pruning_efficiency = self.nodes_pruned / max(1, total_possible_nodes) * 100
        
        # Prepare statistics
        stats = {
            'algorithm': 'Alpha-Beta',
            'nodes_explored': self.nodes_explored,
            'nodes_pruned': self.nodes_pruned,
            'time_taken': time_taken,
            'moves_evaluated': len(valid_moves),
            'best_evaluation': best_value,
            'depth': self.depth,
            'max_depth_reached': self.max_depth_reached,
            'pruning_efficiency': pruning_efficiency,
            'move_evaluations': move_evaluations
        }
        
        return best_move, stats
    
    def _alpha_beta(self, board: OthelloBoard, depth: int, alpha: float, beta: float, maximizing: bool) -> float:
        """
        Recursive alpha-beta pruning algorithm.
        
        Args:
            board: Current board state
            depth: Remaining search depth
            alpha: Alpha value (best maximizing score)
            beta: Beta value (best minimizing score)
            maximizing: True if maximizing player's turn, False if minimizing
            
        Returns:
            Best evaluation value for this position
        """
        self.nodes_explored += 1
        self.max_depth_reached = max(self.max_depth_reached, self.depth - depth)
        
        # Base case: depth 0 or game over
        if depth == 0 or board.game_over:
            if board.game_over:
                # Terminal node evaluation
                winner = board.get_winner()
                if winner == self.player:
                    return 10000 + depth  # Prefer faster wins
                elif winner == (3 - self.player):
                    return -10000 - depth  # Delay losses
                else:
                    return 0  # Tie
            else:
                # Leaf node evaluation
                return self.evaluator.evaluate_position(board, self.player)
        
        current_player = self.player if maximizing else (3 - self.player)
        valid_moves = board.get_valid_moves(current_player)
        
        # Handle pass (no valid moves)
        if not valid_moves:
            # Switch player and continue
            next_board = board.copy()
            next_board.current_player = 3 - current_player
            return self._alpha_beta(next_board, depth, alpha, beta, not maximizing)
        
        # Order moves for better pruning
        ordered_moves = self._order_moves(board, valid_moves)
        
        if maximizing:
            max_value = float('-inf')
            for move in ordered_moves:
                test_board = board.copy()
                test_board.make_move(move[0], move[1], current_player)
                value = self._alpha_beta(test_board, depth - 1, alpha, beta, False)
                max_value = max(max_value, value)
                alpha = max(alpha, value)
                
                # Alpha-beta pruning
                if beta <= alpha:
                    self.nodes_pruned += len(ordered_moves) - ordered_moves.index(move) - 1
                    break
            return max_value
        else:
            min_value = float('inf')
            for move in ordered_moves:
                test_board = board.copy()
                test_board.make_move(move[0], move[1], current_player)
                value = self._alpha_beta(test_board, depth - 1, alpha, beta, True)
                min_value = min(min_value, value)
                beta = min(beta, value)
                
                # Alpha-beta pruning
                if beta <= alpha:
                    self.nodes_pruned += len(ordered_moves) - ordered_moves.index(move) - 1
                    break
            return min_value
    
    def _order_moves(self, board: OthelloBoard, moves: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Order moves for better alpha-beta pruning efficiency.
        
        Args:
            board: Current board state
            moves: List of valid moves
            
        Returns:
            Ordered list of moves (best moves first)
        """
        if len(moves) <= 1:
            return moves
        
        # Heuristic ordering: corners first, edges second, then by quick evaluation
        def move_priority(move):
            row, col = move
            priority = 0
            
            # Highest priority: corners
            if board.is_corner(row, col):
                priority += 1000
            
            # Medium priority: edges
            elif board.is_edge(row, col):
                priority += 500
            
            # Low priority: avoid X-squares (adjacent to corners)
            x_squares = [(1, 1), (1, board.size-2), (board.size-2, 1), (board.size-2, board.size-2)]
            if (row, col) in x_squares:
                priority -= 300
            
            # Quick evaluation bonus
            test_board = board.copy()
            if test_board.make_move(row, col, board.current_player):
                pieces_gained = len([dr for dr, dc in board.directions
                                   if board._can_capture_in_direction(row, col, dr, dc, board.current_player)])
                priority += pieces_gained * 10
            
            return priority
        
        return sorted(moves, key=move_priority, reverse=True)
    
    def _estimate_total_nodes(self, branching_factor: int, depth: int) -> int:
        """Estimate total nodes that would be explored without pruning."""
        if depth <= 0:
            return 1
        return sum(branching_factor ** d for d in range(depth + 1))
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall player statistics."""
        avg_time = self.total_time / max(1, self.move_count)
        avg_nodes = self.nodes_explored / max(1, self.move_count) if self.move_count > 0 else 0
        avg_pruned = self.nodes_pruned / max(1, self.move_count) if self.move_count > 0 else 0
        
        return {
            'player': self.player,
            'algorithm': 'Alpha-Beta',
            'depth': self.depth,
            'total_moves': self.move_count,
            'total_time': self.total_time,
            'avg_time_per_move': avg_time,
            'avg_nodes_per_move': avg_nodes,
            'avg_nodes_pruned': avg_pruned,
            'max_depth_reached': self.max_depth_reached,
            'time_complexity': f'O(b^{self.depth//2}) best case',
            'space_complexity': f'O({self.depth} * board_size)'
        }
    
    def reset_statistics(self):
        """Reset all statistics counters."""
        self.nodes_explored = 0
        self.nodes_pruned = 0
        self.total_time = 0.0
        self.move_count = 0
        self.max_depth_reached = 0
    
    def get_move_explanation(self, board: OthelloBoard, move: Tuple[int, int]) -> str:
        """
        Get a human-readable explanation of why this move was chosen.
        
        Args:
            board: Current board state
            move: The move that was chosen
            
        Returns:
            Explanation string
        """
        if move is None:
            return "No valid moves available."
        
        # Get the evaluation after making this move
        test_board = board.copy()
        test_board.make_move(move[0], move[1], self.player)
        
        # Run a shallow search to get evaluation
        evaluation = self._alpha_beta(test_board, min(3, self.depth - 1), float('-inf'), float('inf'), False)
        
        # Get strategic features
        features = self.evaluator.get_strategic_features(test_board, self.player)
        
        # Build explanation
        explanation = f"Alpha-Beta (depth {self.depth}) chose move ({move[0]}, {move[1]}) with evaluation {evaluation:.1f}\n"
        explanation += f"Search explored {self.nodes_explored} nodes, pruned {self.nodes_pruned} nodes\n"
        
        # Highlight key features
        if board.is_corner(move[0], move[1]):
            explanation += "✓ Secured a valuable corner - excellent strategic choice!\n"
        elif board.is_edge(move[0], move[1]):
            explanation += "✓ Gained edge position - solid positional play.\n"
        
        explanation += f"Position after move: {features['piece_count']} pieces, {features['mobility']} mobility\n"
        
        if features['corners_controlled'] > 0:
            explanation += f"✓ Controls {features['corners_controlled']} corner(s)\n"
        
        return explanation
    
    def get_principal_variation(self, board: OthelloBoard, depth: int = None) -> List[Tuple[int, int]]:
        """
        Get the principal variation (best line of play) from current position.
        
        Args:
            board: Current board state
            depth: Search depth (uses self.depth if None)
            
        Returns:
            List of moves representing the principal variation
        """
        if depth is None:
            depth = self.depth
        
        pv = []
        current_board = board.copy()
        maximizing = True
        
        for d in range(depth):
            if current_board.game_over:
                break
                
            current_player = self.player if maximizing else (3 - self.player)
            valid_moves = current_board.get_valid_moves(current_player)
            
            if not valid_moves:
                # Pass
                current_board.current_player = 3 - current_player
                maximizing = not maximizing
                continue
            
            best_move = None
            best_value = float('-inf') if maximizing else float('inf')
            
            # Order moves for better search
            ordered_moves = self._order_moves(current_board, valid_moves)
            
            for move in ordered_moves:
                test_board = current_board.copy()
                test_board.make_move(move[0], move[1], current_player)
                value = self._alpha_beta(test_board, depth - d - 1, 
                                       float('-inf'), float('inf'), not maximizing)
                
                if maximizing and value > best_value:
                    best_value = value
                    best_move = move
                elif not maximizing and value < best_value:
                    best_value = value
                    best_move = move
            
            if best_move:
                pv.append(best_move)
                current_board.make_move(best_move[0], best_move[1], current_player)
            
            maximizing = not maximizing
        
        return pv

def demo_alphabeta_player():
    """Demonstration of the Alpha-Beta player."""
    print("=== Alpha-Beta Player Demo ===")
    
    # Create a board and players
    board = OthelloBoard()
    evaluator = OthelloEvaluator()
    
    player1 = AlphaBetaPlayer(1, depth=5, evaluator=evaluator)  # Black
    player2 = AlphaBetaPlayer(2, depth=4, evaluator=evaluator)  # White
    
    print("Initial board:")
    print(board)
    
    move_count = 0
    max_moves = 4  # Limit demo to first 4 moves
    
    while not board.game_over and move_count < max_moves:
        current_player = player1 if board.current_player == 1 else player2
        
        print(f"\n--- Move {move_count + 1}: {current_player.name} ---")
        
        move, stats = current_player.get_move(board)
        
        if move is None:
            print("No valid moves available.")
            break
        
        print(f"Chosen move: ({move[0]}, {move[1]})")
        print(f"Evaluation: {stats['best_evaluation']:.2f}")
        print(f"Nodes explored: {stats['nodes_explored']}")
        print(f"Nodes pruned: {stats['nodes_pruned']}")
        print(f"Pruning efficiency: {stats['pruning_efficiency']:.1f}%")
        print(f"Time taken: {stats['time_taken']:.4f}s")
        print(f"Max depth reached: {stats['max_depth_reached']}")
        
        # Show principal variation
        pv = current_player.get_principal_variation(board, depth=4)
        print(f"Principal variation: {pv[:3]}")  # Show first 3 moves
        
        # Get explanation
        explanation = current_player.get_move_explanation(board, move)
        print(f"Explanation: {explanation}")
        
        board.make_move(move[0], move[1])
        print(board)
        
        move_count += 1
    
    print("\n=== Final Statistics ===")
    print("Player 1 (Black):", player1.get_statistics())
    print("Player 2 (White):", player2.get_statistics())

if __name__ == "__main__":
    demo_alphabeta_player()
