"""
Greedy Algorithm for Othello
Simple algorithm that picks the move with the best immediate evaluation.
"""

import time
from typing import Tuple, Optional, Dict, Any
from board import OthelloBoard
from evaluation import OthelloEvaluator

class GreedyPlayer:
    """
    Greedy player that always picks the move with the best immediate evaluation.
    
    Time Complexity: O(b) where b is the branching factor
    Space Complexity: O(1)
    """
    
    def __init__(self, player: int, evaluator: OthelloEvaluator = None):
        """
        Initialize the Greedy player.
        
        Args:
            player: Player number (1 for Black, 2 for White)
            evaluator: Position evaluator instance
        """
        self.player = player
        self.evaluator = evaluator if evaluator else OthelloEvaluator()
        
        # Statistics tracking
        self.nodes_explored = 0
        self.total_time = 0.0
        self.move_count = 0
        
        self.name = f"Greedy Player {player}"
    
    def get_move(self, board: OthelloBoard) -> Tuple[Optional[Tuple[int, int]], Dict[str, Any]]:
        """
        Get the best move using greedy strategy.
        
        Args:
            board: Current board state
            
        Returns:
            Tuple of (best_move, statistics)
            best_move: (row, col) tuple or None if no moves available
            statistics: Dictionary containing search statistics
        """
        start_time = time.time()
        self.nodes_explored = 0
        
        valid_moves = board.get_valid_moves(self.player)
        
        if not valid_moves:
            end_time = time.time()
            stats = {
                'algorithm': 'Greedy',
                'nodes_explored': self.nodes_explored,
                'time_taken': end_time - start_time,
                'moves_evaluated': 0,
                'best_evaluation': None,
                'depth': 1
            }
            return None, stats
        
        best_move = None
        best_evaluation = float('-inf')
        move_evaluations = []
        
        # Evaluate each possible move
        for move in valid_moves:
            # Create a copy of the board and make the move
            test_board = board.copy()
            test_board.make_move(move[0], move[1], self.player)
            
            # Evaluate the resulting position
            evaluation = self.evaluator.evaluate_position(test_board, self.player)
            move_evaluations.append((move, evaluation))
            
            self.nodes_explored += 1
            
            # Update best move if this evaluation is better
            if evaluation > best_evaluation:
                best_evaluation = evaluation
                best_move = move
        
        end_time = time.time()
        time_taken = end_time - start_time
        
        # Update statistics
        self.total_time += time_taken
        self.move_count += 1
        
        # Prepare statistics
        stats = {
            'algorithm': 'Greedy',
            'nodes_explored': self.nodes_explored,
            'time_taken': time_taken,
            'moves_evaluated': len(valid_moves),
            'best_evaluation': best_evaluation,
            'depth': 1,
            'move_evaluations': move_evaluations
        }
        
        return best_move, stats
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall player statistics."""
        avg_time = self.total_time / max(1, self.move_count)
        avg_nodes = self.nodes_explored / max(1, self.move_count) if self.move_count > 0 else 0
        
        return {
            'player': self.player,
            'algorithm': 'Greedy',
            'total_moves': self.move_count,
            'total_time': self.total_time,
            'avg_time_per_move': avg_time,
            'avg_nodes_per_move': avg_nodes,
            'time_complexity': 'O(b)',
            'space_complexity': 'O(1)'
        }
    
    def reset_statistics(self):
        """Reset all statistics counters."""
        self.nodes_explored = 0
        self.total_time = 0.0
        self.move_count = 0
    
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
        
        # Make the move on a test board
        test_board = board.copy()
        test_board.make_move(move[0], move[1], self.player)
        
        # Get evaluation
        evaluation = self.evaluator.evaluate_position(test_board, self.player)
        
        # Get strategic features
        features = self.evaluator.get_strategic_features(test_board, self.player)
        
        # Build explanation
        explanation = f"Greedy chose move ({move[0]}, {move[1]}) with evaluation {evaluation:.1f}\n"
        
        # Highlight key features
        if board.is_corner(move[0], move[1]):
            explanation += "✓ Secured a valuable corner position!\n"
        elif board.is_edge(move[0], move[1]):
            explanation += "✓ Gained an edge position.\n"
        
        explanation += f"After move: {features['piece_count']} pieces, {features['mobility']} mobility\n"
        
        if features['corners_controlled'] > 0:
            explanation += f"✓ Controls {features['corners_controlled']} corner(s)\n"
        
        return explanation

class GreedyPlayerWithRandomTieBreaking(GreedyPlayer):
    """
    Variant of Greedy player that randomly chooses among equally good moves.
    """
    
    def __init__(self, player: int, evaluator: OthelloEvaluator = None, random_seed: int = None):
        super().__init__(player, evaluator)
        self.name = f"Greedy (Random Ties) Player {player}"
        
        import random
        if random_seed is not None:
            random.seed(random_seed)
        self.random = random
    
    def get_move(self, board: OthelloBoard) -> Tuple[Optional[Tuple[int, int]], Dict[str, Any]]:
        """Get the best move with random tie-breaking."""
        start_time = time.time()
        self.nodes_explored = 0
        
        valid_moves = board.get_valid_moves(self.player)
        
        if not valid_moves:
            end_time = time.time()
            stats = {
                'algorithm': 'Greedy (Random Ties)',
                'nodes_explored': self.nodes_explored,
                'time_taken': end_time - start_time,
                'moves_evaluated': 0,
                'best_evaluation': None,
                'depth': 1
            }
            return None, stats
        
        best_moves = []
        best_evaluation = float('-inf')
        move_evaluations = []
        
        # Evaluate each possible move
        for move in valid_moves:
            test_board = board.copy()
            test_board.make_move(move[0], move[1], self.player)
            evaluation = self.evaluator.evaluate_position(test_board, self.player)
            
            move_evaluations.append((move, evaluation))
            self.nodes_explored += 1
            
            if evaluation > best_evaluation:
                best_evaluation = evaluation
                best_moves = [move]
            elif evaluation == best_evaluation:
                best_moves.append(move)
        
        # Randomly choose among best moves
        best_move = self.random.choice(best_moves)
        
        end_time = time.time()
        time_taken = end_time - start_time
        self.total_time += time_taken
        self.move_count += 1
        
        stats = {
            'algorithm': 'Greedy (Random Ties)',
            'nodes_explored': self.nodes_explored,
            'time_taken': time_taken,
            'moves_evaluated': len(valid_moves),
            'best_evaluation': best_evaluation,
            'depth': 1,
            'move_evaluations': move_evaluations,
            'tied_moves': len(best_moves)
        }
        
        return best_move, stats

def demo_greedy_player():
    """Demonstration of the Greedy player."""
    print("=== Greedy Player Demo ===")
    
    # Create a board and players
    board = OthelloBoard()
    evaluator = OthelloEvaluator()
    
    player1 = GreedyPlayer(1, evaluator)  # Black
    player2 = GreedyPlayer(2, evaluator)  # White
    
    print("Initial board:")
    print(board)
    
    move_count = 0
    max_moves = 5  # Limit demo to first 5 moves
    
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
        print(f"Time taken: {stats['time_taken']:.4f}s")
        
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
    demo_greedy_player()
