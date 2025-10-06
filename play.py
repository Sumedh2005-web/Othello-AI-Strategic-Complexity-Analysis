"""
Othello Gameplay System
Main game loop supporting Human vs AI and AI vs AI matches.
"""

import time
import json
from typing import Dict, Any, List, Tuple, Optional, Union
from board import OthelloBoard
from evaluation import OthelloEvaluator
from greedy import GreedyPlayer
from minimax import MinimaxPlayer
from alphabeta import AlphaBetaPlayer
from mcts import MCTSPlayer

class HumanPlayer:
    """Human player that gets input from console."""
    
    def __init__(self, player: int):
        """
        Initialize human player.
        
        Args:
            player: Player number (1 for Black, 2 for White)
        """
        self.player = player
        self.name = f"Human Player {player}"
        
        # Statistics tracking
        self.total_time = 0.0
        self.move_count = 0
    
    def get_move(self, board: OthelloBoard) -> Tuple[Optional[Tuple[int, int]], Dict[str, Any]]:
        """
        Get move from human player.
        
        Args:
            board: Current board state
            
        Returns:
            Tuple of (move, statistics)
        """
        start_time = time.time()
        
        valid_moves = board.get_valid_moves(self.player)
        
        if not valid_moves:
            print("No valid moves available - passing turn.")
            end_time = time.time()
            stats = {
                'algorithm': 'Human',
                'time_taken': end_time - start_time,
                'moves_evaluated': 0
            }
            return None, stats
        
        print(f"\nValid moves: {valid_moves}")
        print("Current board:")
        print(board)
        
        while True:
            try:
                move_input = input(f"Player {self.player} ({'Black' if self.player == 1 else 'White'}), enter your move (row,col) or 'q' to quit: ").strip()
                
                if move_input.lower() == 'q':
                    return None, {'algorithm': 'Human', 'time_taken': 0, 'quit': True}
                
                # Parse input
                parts = move_input.replace('(', '').replace(')', '').split(',')
                if len(parts) != 2:
                    print("Invalid format. Please enter row,col (e.g., 3,4)")
                    continue
                
                row, col = int(parts[0].strip()), int(parts[1].strip())
                move = (row, col)
                
                if move in valid_moves:
                    end_time = time.time()
                    time_taken = end_time - start_time
                    self.total_time += time_taken
                    self.move_count += 1
                    
                    stats = {
                        'algorithm': 'Human',
                        'time_taken': time_taken,
                        'moves_evaluated': len(valid_moves)
                    }
                    return move, stats
                else:
                    print(f"Invalid move {move}. Valid moves are: {valid_moves}")
            
            except (ValueError, IndexError):
                print("Invalid format. Please enter row,col (e.g., 3,4)")
            except KeyboardInterrupt:
                print("\nGame interrupted by user.")
                return None, {'algorithm': 'Human', 'time_taken': 0, 'quit': True}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get human player statistics."""
        avg_time = self.total_time / max(1, self.move_count)
        return {
            'player': self.player,
            'algorithm': 'Human',
            'total_moves': self.move_count,
            'total_time': self.total_time,
            'avg_time_per_move': avg_time
        }
    
    def reset_statistics(self):
        """Reset statistics."""
        self.total_time = 0.0
        self.move_count = 0

class GameManager:
    """Manages Othello games and collects statistics."""
    
    def __init__(self):
        """Initialize game manager."""
        self.evaluator = OthelloEvaluator()
        self.game_history = []
    
    def create_player(self, player_type: str, player_num: int, **kwargs) -> Union[HumanPlayer, GreedyPlayer, MinimaxPlayer, AlphaBetaPlayer, MCTSPlayer]:
        """
        Create a player instance.
        
        Args:
            player_type: Type of player ('human', 'greedy', 'minimax', 'alphabeta', 'mcts')
            player_num: Player number (1 or 2)
            **kwargs: Additional arguments for AI players
            
        Returns:
            Player instance
        """
        if player_type.lower() == 'human':
            return HumanPlayer(player_num)
        elif player_type.lower() == 'greedy':
            return GreedyPlayer(player_num, self.evaluator)
        elif player_type.lower() == 'minimax':
            depth = kwargs.get('depth', 4)
            return MinimaxPlayer(player_num, depth, self.evaluator)
        elif player_type.lower() == 'alphabeta':
            depth = kwargs.get('depth', 6)
            return AlphaBetaPlayer(player_num, depth, self.evaluator)
        elif player_type.lower() == 'mcts':
            simulations = kwargs.get('simulations', 1000)
            return MCTSPlayer(player_num, simulations, evaluator=self.evaluator)
        else:
            raise ValueError(f"Unknown player type: {player_type}")
    
    def play_game(self, player1, player2, verbose: bool = True, 
                  save_game: bool = True) -> Dict[str, Any]:
        """
        Play a complete game between two players.
        
        Args:
            player1: First player (Black)
            player2: Second player (White)
            verbose: Whether to print game progress
            save_game: Whether to save game data
            
        Returns:
            Game results and statistics
        """
        board = OthelloBoard()
        move_history = []
        evaluations = []
        
        if verbose:
            print(f"\n=== New Game: {player1.name} vs {player2.name} ===")
            print(board)
        
        game_start_time = time.time()
        move_number = 0
        
        while not board.game_over:
            current_player = player1 if board.current_player == 1 else player2
            move_number += 1
            
            if verbose:
                print(f"\nMove {move_number}: {current_player.name}")
            
            # Get move from current player
            move, stats = current_player.get_move(board)
            
            # Handle quit
            if stats.get('quit', False):
                if verbose:
                    print("Game quit by player.")
                return {
                    'status': 'quit',
                    'winner': None,
                    'final_score': board.get_score(),
                    'moves': move_number - 1
                }
            
            # Handle pass
            if move is None:
                if verbose:
                    print(f"{current_player.name} passes (no valid moves)")
                move_history.append({
                    'move_number': move_number,
                    'player': board.current_player,
                    'move': None,
                    'stats': stats,
                    'board_state': board.get_board_state(),
                    'score': board.get_score()
                })
                
                # Switch players manually for pass
                board.current_player = 3 - board.current_player
                continue
            
            if verbose:
                print(f"Move: {move}")
                if 'best_evaluation' in stats:
                    print(f"Evaluation: {stats['best_evaluation']:.2f}")
                print(f"Time: {stats['time_taken']:.4f}s")
            
            # Make the move
            board.make_move(move[0], move[1])
            
            # Get evaluation after move
            evaluation = self.evaluator.evaluate_position(board, 1)  # Always from Black's perspective
            evaluations.append(evaluation)
            
            # Record move
            move_data = {
                'move_number': move_number,
                'player': 3 - board.current_player,  # Player who just moved
                'move': move,
                'stats': stats,
                'evaluation': evaluation,
                'board_state': board.get_board_state(),
                'score': board.get_score()
            }
            
            # Add move quality assessment
            if hasattr(current_player, 'evaluator'):
                # Create board state before this move for quality assessment
                prev_board = OthelloBoard()
                for prev_move in move_history:
                    if prev_move['move']:
                        prev_board.make_move(prev_move['move'][0], prev_move['move'][1])
                
                quality = self.evaluator.get_move_quality(prev_board, move, move_data['player'])
                move_data['quality'] = quality
            
            move_history.append(move_data)
            
            if verbose:
                print(board)
                if move_number > 50:  # Limit output for long games
                    verbose = False
                    print("(Switching to quiet mode for remainder of game)")
        
        game_end_time = time.time()
        game_duration = game_end_time - game_start_time
        
        # Game results
        winner = board.get_winner()
        final_score = board.get_score()
        
        if verbose or True:  # Always show final results
            print(f"\n=== Game Over ===")
            print(f"Final Score: Black {final_score[0]} - White {final_score[1]}")
            if winner:
                winner_name = "Black" if winner == 1 else "White"
                print(f"Winner: {winner_name}")
            else:
                print("Game ended in a tie!")
            print(f"Game duration: {game_duration:.2f}s")
            print(f"Total moves: {len(move_history)}")
        
        # Compile game results
        game_data = {
            'status': 'completed',
            'players': {
                1: {'name': player1.name, 'stats': player1.get_statistics()},
                2: {'name': player2.name, 'stats': player2.get_statistics()}
            },
            'winner': winner,
            'final_score': final_score,
            'moves': len(move_history),
            'duration': game_duration,
            'move_history': move_history,
            'evaluations': evaluations
        }
        
        if save_game:
            self.game_history.append(game_data)
        
        return game_data
    
    def analyze_game(self, game_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a completed game for strategic insights.
        
        Args:
            game_data: Game results from play_game
            
        Returns:
            Strategic analysis
        """
        if game_data['status'] != 'completed':
            return {'error': 'Game not completed'}
        
        move_history = game_data['move_history']
        evaluations = game_data['evaluations']
        
        # Analyze move qualities
        move_qualities = {'Optimal': 0, 'Good': 0, 'Inaccuracy': 0, 'Mistake': 0, 'Blunder': 0}
        player_mistakes = {1: [], 2: []}
        
        for move_data in move_history:
            if 'quality' in move_data and move_data['move']:
                quality = move_data['quality']
                move_qualities[quality] += 1
                
                if quality in ['Mistake', 'Blunder']:
                    player_mistakes[move_data['player']].append({
                        'move_number': move_data['move_number'],
                        'move': move_data['move'],
                        'quality': quality
                    })
        
        # Find turning points (large evaluation swings)
        turning_points = []
        if len(evaluations) > 1:
            for i in range(1, len(evaluations)):
                eval_change = abs(evaluations[i] - evaluations[i-1])
                if eval_change > 50:  # Significant swing threshold
                    turning_points.append({
                        'move_number': i + 1,
                        'evaluation_change': evaluations[i] - evaluations[i-1],
                        'new_evaluation': evaluations[i]
                    })
        
        # Strategic summary
        final_board = OthelloBoard()
        for move_data in move_history:
            if move_data['move']:
                final_board.make_move(move_data['move'][0], move_data['move'][1])
        
        # Get final strategic features for both players
        black_features = self.evaluator.get_strategic_features(final_board, 1)
        white_features = self.evaluator.get_strategic_features(final_board, 2)
        
        analysis = {
            'move_quality_distribution': move_qualities,
            'player_mistakes': player_mistakes,
            'turning_points': turning_points,
            'strategic_summary': {
                'black': black_features,
                'white': white_features
            },
            'evaluation_trend': evaluations,
            'game_phases': self._analyze_game_phases(move_history),
            'complexity_analysis': self._analyze_complexity(game_data)
        }
        
        return analysis
    
    def _analyze_game_phases(self, move_history: List[Dict]) -> Dict[str, Any]:
        """Analyze different phases of the game."""
        total_moves = len(move_history)
        
        phases = {
            'opening': move_history[:min(10, total_moves//3)],
            'midgame': move_history[min(10, total_moves//3):max(10, 2*total_moves//3)],
            'endgame': move_history[max(10, 2*total_moves//3):]
        }
        
        phase_analysis = {}
        for phase_name, phase_moves in phases.items():
            if phase_moves:
                avg_time = sum(m['stats']['time_taken'] for m in phase_moves) / len(phase_moves)
                phase_analysis[phase_name] = {
                    'moves': len(phase_moves),
                    'avg_time_per_move': avg_time,
                    'total_time': sum(m['stats']['time_taken'] for m in phase_moves)
                }
        
        return phase_analysis
    
    def _analyze_complexity(self, game_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze computational complexity of the game."""
        player_stats = game_data['players']
        
        complexity_data = {}
        for player_num, player_data in player_stats.items():
            stats = player_data['stats']
            algorithm = stats.get('algorithm', 'Unknown')
            
            complexity_data[f'player_{player_num}'] = {
                'algorithm': algorithm,
                'total_time': stats.get('total_time', 0),
                'avg_time_per_move': stats.get('avg_time_per_move', 0),
                'time_complexity': stats.get('time_complexity', 'N/A'),
                'space_complexity': stats.get('space_complexity', 'N/A')
            }
            
            # Add algorithm-specific metrics
            if 'avg_nodes_per_move' in stats:
                complexity_data[f'player_{player_num}']['avg_nodes_per_move'] = stats['avg_nodes_per_move']
            if 'simulations_per_move' in stats:
                complexity_data[f'player_{player_num}']['simulations_per_move'] = stats['simulations_per_move']
        
        return complexity_data
    
    def save_game_data(self, filename: str):
        """Save game history to file."""
        with open(filename, 'w') as f:
            json.dump(self.game_history, f, indent=2, default=str)
        print(f"Game data saved to {filename}")
    
    def load_game_data(self, filename: str):
        """Load game history from file."""
        with open(filename, 'r') as f:
            self.game_history = json.load(f)
        print(f"Game data loaded from {filename}")

def main():
    """Main function to run interactive Othello games."""
    print("=== Othello AI Analysis System ===")
    print("Available players: human, greedy, minimax, alphabeta, mcts")
    
    game_manager = GameManager()
    
    while True:
        print("\n" + "="*50)
        print("1. Human vs AI")
        print("2. AI vs AI")
        print("3. Tournament mode")
        print("4. Quit")
        
        try:
            choice = input("Choose an option (1-4): ").strip()
            
            if choice == '4':
                break
            
            elif choice == '1':
                # Human vs AI
                print("\nAvailable AI types: greedy, minimax, alphabeta, mcts")
                ai_type = input("Choose AI opponent: ").strip().lower()
                
                # Configure AI
                kwargs = {}
                if ai_type == 'minimax':
                    depth = input("Minimax depth (default 4): ").strip()
                    kwargs['depth'] = int(depth) if depth else 4
                elif ai_type == 'alphabeta':
                    depth = input("Alpha-beta depth (default 6): ").strip()
                    kwargs['depth'] = int(depth) if depth else 6
                elif ai_type == 'mcts':
                    sims = input("MCTS simulations (default 1000): ").strip()
                    kwargs['simulations'] = int(sims) if sims else 1000
                
                # Choose colors
                color_choice = input("Play as Black (1) or White (2)? (default 1): ").strip()
                human_player_num = int(color_choice) if color_choice in ['1', '2'] else 1
                ai_player_num = 3 - human_player_num
                
                # Create players
                human_player = game_manager.create_player('human', human_player_num)
                ai_player = game_manager.create_player(ai_type, ai_player_num, **kwargs)
                
                if human_player_num == 1:
                    player1, player2 = human_player, ai_player
                else:
                    player1, player2 = ai_player, human_player
                
                # Play game
                game_data = game_manager.play_game(player1, player2)
                
                # Analyze game
                if game_data['status'] == 'completed':
                    analysis = game_manager.analyze_game(game_data)
                    print("\n=== Game Analysis ===")
                    print(f"Move qualities: {analysis['move_quality_distribution']}")
                    if analysis['player_mistakes'][human_player_num]:
                        print(f"Your mistakes: {len(analysis['player_mistakes'][human_player_num])}")
            
            elif choice == '2':
                # AI vs AI
                print("\nConfigure Player 1 (Black):")
                p1_type = input("Type (greedy, minimax, alphabeta, mcts): ").strip().lower()
                p1_kwargs = {}
                
                if p1_type == 'minimax':
                    depth = input("Depth (default 4): ").strip()
                    p1_kwargs['depth'] = int(depth) if depth else 4
                elif p1_type == 'alphabeta':
                    depth = input("Depth (default 6): ").strip()
                    p1_kwargs['depth'] = int(depth) if depth else 6
                elif p1_type == 'mcts':
                    sims = input("Simulations (default 1000): ").strip()
                    p1_kwargs['simulations'] = int(sims) if sims else 1000
                
                print("\nConfigure Player 2 (White):")
                p2_type = input("Type (greedy, minimax, alphabeta, mcts): ").strip().lower()
                p2_kwargs = {}
                
                if p2_type == 'minimax':
                    depth = input("Depth (default 4): ").strip()
                    p2_kwargs['depth'] = int(depth) if depth else 4
                elif p2_type == 'alphabeta':
                    depth = input("Depth (default 6): ").strip()
                    p2_kwargs['depth'] = int(depth) if depth else 6
                elif p2_type == 'mcts':
                    sims = input("Simulations (default 1000): ").strip()
                    p2_kwargs['simulations'] = int(sims) if sims else 1000
                
                # Create players
                player1 = game_manager.create_player(p1_type, 1, **p1_kwargs)
                player2 = game_manager.create_player(p2_type, 2, **p2_kwargs)
                
                # Play game
                game_data = game_manager.play_game(player1, player2)
                
                # Analyze game
                if game_data['status'] == 'completed':
                    analysis = game_manager.analyze_game(game_data)
                    print("\n=== Game Analysis ===")
                    print("Complexity comparison:", analysis['complexity_analysis'])
            
            elif choice == '3':
                print("Tournament mode not implemented yet.")
                continue
            
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")
            continue

if __name__ == "__main__":
    main()
