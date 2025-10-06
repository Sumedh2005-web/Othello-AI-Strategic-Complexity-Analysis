"""
Monte Carlo Tree Search with UCT for Othello
Simulation-based algorithm that balances exploration and exploitation.
"""

import time
import math
import random
from typing import Tuple, Optional, Dict, Any, List
from board import OthelloBoard
from evaluation import OthelloEvaluator

class MCTSNode:
    """
    Node in the MCTS tree.
    """
    
    def __init__(self, board: OthelloBoard, parent: 'MCTSNode' = None, move: Tuple[int, int] = None):
        """
        Initialize MCTS node.
        
        Args:
            board: Board state for this node
            parent: Parent node
            move: Move that led to this node
        """
        self.board = board.copy()
        self.parent = parent
        self.move = move
        
        self.children = {}  # Move -> MCTSNode
        self.visits = 0
        self.wins = 0.0
        self.untried_moves = board.get_valid_moves()
        
        # Remove move from parent's untried moves
        if parent and move in parent.untried_moves:
            parent.untried_moves.remove(move)
    
    def is_fully_expanded(self) -> bool:
        """Check if all children have been expanded."""
        return len(self.untried_moves) == 0
    
    def is_terminal(self) -> bool:
        """Check if this is a terminal node."""
        return self.board.game_over
    
    def select_child(self, exploration_param: float = 1.4) -> 'MCTSNode':
        """
        Select child using UCT (Upper Confidence Bound for Trees).
        
        Args:
            exploration_param: UCT exploration parameter (C)
            
        Returns:
            Selected child node
        """
        if not self.children:
            return self
        
        # UCT formula: wins/visits + C * sqrt(ln(parent_visits) / visits)
        def uct_value(child):
            if child.visits == 0:
                return float('inf')  # Unvisited nodes have highest priority
            
            exploitation = child.wins / child.visits
            exploration = exploration_param * math.sqrt(math.log(self.visits) / child.visits)
            return exploitation + exploration
        
        return max(self.children.values(), key=uct_value)
    
    def expand(self) -> 'MCTSNode':
        """
        Expand the tree by adding a new child node.
        
        Returns:
            New child node
        """
        if not self.untried_moves:
            return self
        
        # Select random untried move
        move = random.choice(self.untried_moves)
        
        # Create new board state
        new_board = self.board.copy()
        new_board.make_move(move[0], move[1])
        
        # Create child node
        child = MCTSNode(new_board, parent=self, move=move)
        self.children[move] = child
        
        return child
    
    def simulate(self, evaluator: OthelloEvaluator = None) -> float:
        """
        Run a random simulation from this node.
        
        Args:
            evaluator: Position evaluator for guided simulations
            
        Returns:
            Simulation result (0.0 for loss, 0.5 for tie, 1.0 for win)
        """
        sim_board = self.board.copy()
        original_player = self.board.current_player
        
        # Run simulation until game ends
        simulation_moves = 0
        max_simulation_moves = 100  # Prevent infinite simulations
        
        while not sim_board.game_over and simulation_moves < max_simulation_moves:
            moves = sim_board.get_valid_moves()
            
            if not moves:
                # No moves available, switch players
                sim_board.current_player = 3 - sim_board.current_player
                continue
            
            # Choose move (can be random or guided by heuristics)
            if evaluator and random.random() < 0.3:  # 30% chance for guided move
                move = self._guided_simulation_move(sim_board, moves, evaluator)
            else:
                move = random.choice(moves)  # Random move
            
            sim_board.make_move(move[0], move[1])
            simulation_moves += 1
        
        # Evaluate result from original player's perspective
        if sim_board.game_over:
            winner = sim_board.get_winner()
            if winner == original_player:
                return 1.0
            elif winner is None:
                return 0.5
            else:
                return 0.0
        else:
            # Game didn't finish, use heuristic evaluation
            if evaluator:
                eval_score = evaluator.evaluate_position(sim_board, original_player)
                # Convert evaluation to win probability
                return 1.0 / (1.0 + math.exp(-eval_score / 100.0))
            else:
                return 0.5
    
    def _guided_simulation_move(self, board: OthelloBoard, moves: List[Tuple[int, int]], 
                              evaluator: OthelloEvaluator) -> Tuple[int, int]:
        """
        Select a move using heuristic guidance for simulation.
        
        Args:
            board: Current board state
            moves: Available moves
            evaluator: Position evaluator
            
        Returns:
            Selected move
        """
        if len(moves) == 1:
            return moves[0]
        
        # Simple heuristic: prefer corners, avoid X-squares
        def move_score(move):
            row, col = move
            score = 0
            
            if board.is_corner(row, col):
                score += 10
            elif board.is_edge(row, col):
                score += 5
            
            # Avoid X-squares
            x_squares = [(1, 1), (1, board.size-2), (board.size-2, 1), (board.size-2, board.size-2)]
            if (row, col) in x_squares:
                score -= 5
            
            return score
        
        # Select best moves and choose randomly among them
        move_scores = [(move, move_score(move)) for move in moves]
        max_score = max(score for _, score in move_scores)
        best_moves = [move for move, score in move_scores if score == max_score]
        
        return random.choice(best_moves)
    
    def backpropagate(self, result: float):
        """
        Backpropagate simulation result up the tree.
        
        Args:
            result: Simulation result (0.0 to 1.0)
        """
        self.visits += 1
        self.wins += result
        
        if self.parent:
            # Flip result for parent (opponent's perspective)
            self.parent.backpropagate(1.0 - result)
    
    def best_move(self) -> Tuple[int, int]:
        """
        Get the best move based on visit counts.
        
        Returns:
            Best move (row, col)
        """
        if not self.children:
            return None
        
        # Select child with most visits
        return max(self.children.items(), key=lambda item: item[1].visits)[0]
    
    def get_move_statistics(self) -> Dict[Tuple[int, int], Dict[str, Any]]:
        """Get statistics for all children moves."""
        stats = {}
        for move, child in self.children.items():
            win_rate = child.wins / max(1, child.visits)
            stats[move] = {
                'visits': child.visits,
                'wins': child.wins,
                'win_rate': win_rate,
                'uct_value': child.wins / max(1, child.visits)
            }
        return stats

class MCTSPlayer:
    """
    Monte Carlo Tree Search player with UCT selection.
    
    Time Complexity: O(N * game_length) where N is number of simulations
    Space Complexity: O(N) for the tree
    """
    
    def __init__(self, player: int, simulations: int = 1000, exploration_param: float = 1.4, 
                 evaluator: OthelloEvaluator = None, random_seed: int = None):
        """
        Initialize the MCTS player.
        
        Args:
            player: Player number (1 for Black, 2 for White)
            simulations: Number of MCTS simulations per move
            exploration_param: UCT exploration parameter
            evaluator: Position evaluator for guided simulations
            random_seed: Random seed for reproducibility
        """
        self.player = player
        self.simulations = simulations
        self.exploration_param = exploration_param
        self.evaluator = evaluator if evaluator else OthelloEvaluator()
        
        # Statistics tracking
        self.nodes_explored = 0
        self.total_time = 0.0
        self.move_count = 0
        self.tree_size = 0
        
        self.name = f"MCTS Player {player} ({simulations} sims)"
        
        if random_seed is not None:
            random.seed(random_seed)
    
    def get_move(self, board: OthelloBoard) -> Tuple[Optional[Tuple[int, int]], Dict[str, Any]]:
        """
        Get the best move using MCTS.
        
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
                'algorithm': 'MCTS',
                'simulations': 0,
                'nodes_explored': self.nodes_explored,
                'time_taken': end_time - start_time,
                'moves_evaluated': 0,
                'best_move_visits': 0,
                'tree_size': 0
            }
            return None, stats
        
        if len(valid_moves) == 1:
            # Only one move available
            end_time = time.time()
            stats = {
                'algorithm': 'MCTS',
                'simulations': 0,
                'nodes_explored': 1,
                'time_taken': end_time - start_time,
                'moves_evaluated': 1,
                'best_move_visits': 1,
                'tree_size': 1
            }
            return valid_moves[0], stats
        
        # Create root node
        root = MCTSNode(board)
        
        # Run MCTS simulations
        for simulation in range(self.simulations):
            # Selection: traverse tree using UCT
            node = root
            path = [node]
            
            while not node.is_terminal() and node.is_fully_expanded():
                node = node.select_child(self.exploration_param)
                path.append(node)
            
            # Expansion: add new node if possible
            if not node.is_terminal() and not node.is_fully_expanded():
                node = node.expand()
                path.append(node)
            
            self.nodes_explored += len(path)
            
            # Simulation: play random game
            result = node.simulate(self.evaluator)
            
            # Backpropagation: update statistics
            node.backpropagate(result)
        
        # Select best move
        best_move = root.best_move()
        
        end_time = time.time()
        time_taken = end_time - start_time
        
        # Update statistics
        self.total_time += time_taken
        self.move_count += 1
        self.tree_size = self._count_nodes(root)
        
        # Get move statistics
        move_stats = root.get_move_statistics()
        best_move_visits = move_stats.get(best_move, {}).get('visits', 0)
        
        # Prepare statistics
        stats = {
            'algorithm': 'MCTS',
            'simulations': self.simulations,
            'nodes_explored': self.nodes_explored,
            'time_taken': time_taken,
            'moves_evaluated': len(valid_moves),
            'best_move_visits': best_move_visits,
            'tree_size': self.tree_size,
            'move_statistics': move_stats
        }
        
        return best_move, stats
    
    def _count_nodes(self, node: MCTSNode) -> int:
        """Recursively count nodes in the tree."""
        count = 1
        for child in node.children.values():
            count += self._count_nodes(child)
        return count
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall player statistics."""
        avg_time = self.total_time / max(1, self.move_count)
        avg_nodes = self.nodes_explored / max(1, self.move_count) if self.move_count > 0 else 0
        
        return {
            'player': self.player,
            'algorithm': 'MCTS',
            'simulations_per_move': self.simulations,
            'exploration_param': self.exploration_param,
            'total_moves': self.move_count,
            'total_time': self.total_time,
            'avg_time_per_move': avg_time,
            'avg_nodes_per_move': avg_nodes,
            'avg_tree_size': self.tree_size,
            'time_complexity': f'O({self.simulations} * game_length)',
            'space_complexity': f'O({self.simulations})'
        }
    
    def reset_statistics(self):
        """Reset all statistics counters."""
        self.nodes_explored = 0
        self.total_time = 0.0
        self.move_count = 0
        self.tree_size = 0
    
    def get_move_explanation(self, board: OthelloBoard, move: Tuple[int, int], 
                           move_stats: Dict[Tuple[int, int], Dict[str, Any]]) -> str:
        """
        Get a human-readable explanation of why this move was chosen.
        
        Args:
            board: Current board state
            move: The move that was chosen
            move_stats: Statistics for all moves
            
        Returns:
            Explanation string
        """
        if move is None:
            return "No valid moves available."
        
        stats = move_stats.get(move, {})
        visits = stats.get('visits', 0)
        win_rate = stats.get('win_rate', 0.0)
        
        explanation = f"MCTS chose move ({move[0]}, {move[1]}) after {self.simulations} simulations\n"
        explanation += f"This move was visited {visits} times with {win_rate:.1%} win rate\n"
        
        # Get strategic features
        test_board = board.copy()
        test_board.make_move(move[0], move[1], self.player)
        features = self.evaluator.get_strategic_features(test_board, self.player)
        
        # Highlight key features
        if board.is_corner(move[0], move[1]):
            explanation += "✓ Secured a corner - strategically excellent!\n"
        elif board.is_edge(move[0], move[1]):
            explanation += "✓ Gained edge control - good positional play.\n"
        
        explanation += f"Position after move: {features['piece_count']} pieces, {features['mobility']} mobility\n"
        
        if features['corners_controlled'] > 0:
            explanation += f"✓ Controls {features['corners_controlled']} corner(s)\n"
        
        # Show comparison with other moves
        sorted_moves = sorted(move_stats.items(), key=lambda x: x[1]['visits'], reverse=True)
        if len(sorted_moves) > 1:
            explanation += f"Alternative: {sorted_moves[1][0]} had {sorted_moves[1][1]['visits']} visits\n"
        
        return explanation

def demo_mcts_player():
    """Demonstration of the MCTS player."""
    print("=== MCTS Player Demo ===")
    
    # Create a board and players
    board = OthelloBoard()
    evaluator = OthelloEvaluator()
    
    player1 = MCTSPlayer(1, simulations=500, evaluator=evaluator)  # Black
    player2 = MCTSPlayer(2, simulations=300, evaluator=evaluator)  # White
    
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
        print(f"Simulations: {stats['simulations']}")
        print(f"Best move visits: {stats['best_move_visits']}")
        print(f"Tree size: {stats['tree_size']}")
        print(f"Time taken: {stats['time_taken']:.4f}s")
        
        # Show move statistics
        move_statistics = stats.get('move_statistics', {})
        if move_statistics:
            print("Move analysis:")
            sorted_moves = sorted(move_statistics.items(), key=lambda x: x[1]['visits'], reverse=True)
            for i, (mv, mv_stats) in enumerate(sorted_moves[:3]):  # Show top 3 moves
                print(f"  {i+1}. {mv}: {mv_stats['visits']} visits, {mv_stats['win_rate']:.1%} win rate")
        
        # Get explanation
        explanation = current_player.get_move_explanation(board, move, move_statistics)
        print(f"Explanation: {explanation}")
        
        board.make_move(move[0], move[1])
        print(board)
        
        move_count += 1
    
    print("\n=== Final Statistics ===")
    print("Player 1 (Black):", player1.get_statistics())
    print("Player 2 (White):", player2.get_statistics())

if __name__ == "__main__":
    demo_mcts_player()
