"""
Othello Analysis System
Comprehensive strategic and complexity analysis for Othello games.
"""

import json
import time
import statistics
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass
from board import OthelloBoard
from evaluation import OthelloEvaluator
from play import GameManager

@dataclass
class ComplexityMetrics:
    """Dataclass for algorithm complexity metrics."""
    algorithm: str
    avg_time_per_move: float
    avg_nodes_per_move: Optional[float] = None
    avg_simulations_per_move: Optional[int] = None
    time_complexity: str = "N/A"
    space_complexity: str = "N/A"
    total_moves: int = 0
    pruning_efficiency: Optional[float] = None

@dataclass
class StrategicInsight:
    """Dataclass for strategic insights."""
    move_number: int
    player: int
    move: Tuple[int, int]
    quality: str
    evaluation_change: float
    insight: str

class OthelloAnalyzer:
    """
    Comprehensive analyzer for Othello games providing strategic and complexity analysis.
    """
    
    def __init__(self):
        """Initialize the analyzer."""
        self.evaluator = OthelloEvaluator()
        self.quality_thresholds = {
            'Optimal': 5,
            'Good': 15,
            'Inaccuracy': 30,
            'Mistake': 60,
            'Blunder': float('inf')
        }
    
    def analyze_strategic_performance(self, game_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive strategic analysis of a game.
        
        Args:
            game_data: Complete game data from WebGame
            
        Returns:
            Detailed strategic analysis
        """
        if game_data['status'] != 'completed':
            return {'error': 'Game not completed'}
        
        move_history = game_data['move_history']
        evaluations = game_data['evaluations']
        
        # For WebGame, we need to create a simplified analysis
        try:
            # Basic game summary
            game_summary = self._create_game_summary(game_data)
            
            # Find critical moments based on evaluation changes
            turning_points = self._find_turning_points_simple(evaluations, move_history)
            
            # Analyze strategic patterns
            strategic_patterns = self._analyze_strategic_patterns_simple(move_history)
            
            # Create move evaluations for frontend
            move_evaluations = self._create_move_evaluations(move_history, evaluations)
            
            # Positional analysis
            positional_analysis = self._create_positional_analysis(game_data)
            
            # Player comparison
            player_comparison = self._create_player_comparison(game_data, move_history)
            
            # Generate insights
            insights = self._generate_simple_insights(move_history, evaluations, game_data)
            
            return {
                'game_summary': game_summary,
                'move_evaluations': move_evaluations,
                'positional_analysis': positional_analysis,
                'player_comparison': player_comparison,
                'insights': insights,
                'turning_points': turning_points,
                'strategic_patterns': strategic_patterns
            }
            
        except Exception as e:
            print(f"Analysis error: {e}")
            return {
                'error': f'Analysis failed: {str(e)}',
                'game_summary': {'winner': game_data.get('winner', 0), 'final_score': game_data.get('final_score', [0, 0])}
            }
    
    def analyze_complexity_performance(self, games_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze computational complexity across multiple games.
        
        Args:
            games_data: List of game data from multiple games
            
        Returns:
            Complexity comparison analysis
        """
        algorithm_metrics = {}
        
        for game_data in games_data:
            if game_data['status'] != 'completed':
                continue
            
            for player_num, player_data in game_data['players'].items():
                stats = player_data['stats']
                algorithm = stats.get('algorithm', 'Unknown')
                
                if algorithm not in algorithm_metrics:
                    algorithm_metrics[algorithm] = {
                        'times': [],
                        'nodes': [],
                        'simulations': [],
                        'games': 0,
                        'wins': 0,
                        'total_moves': 0
                    }
                
                metrics = algorithm_metrics[algorithm]
                metrics['times'].append(stats.get('avg_time_per_move', 0))
                metrics['games'] += 1
                metrics['total_moves'] += stats.get('total_moves', 0)
                
                if 'avg_nodes_per_move' in stats:
                    metrics['nodes'].append(stats['avg_nodes_per_move'])
                
                if 'simulations_per_move' in stats:
                    metrics['simulations'].append(stats['simulations_per_move'])
                
                # Check if this player won
                if game_data['winner'] == int(player_num):
                    metrics['wins'] += 1
        
        # Calculate summary statistics
        complexity_summary = {}
        for algorithm, data in algorithm_metrics.items():
            if data['games'] == 0:
                continue
            
            complexity_summary[algorithm] = ComplexityMetrics(
                algorithm=algorithm,
                avg_time_per_move=statistics.mean(data['times']) if data['times'] else 0,
                avg_nodes_per_move=statistics.mean(data['nodes']) if data['nodes'] else None,
                avg_simulations_per_move=int(statistics.mean(data['simulations'])) if data['simulations'] else None,
                total_moves=data['total_moves'],
                time_complexity=self._get_time_complexity(algorithm),
                space_complexity=self._get_space_complexity(algorithm)
            )
        
        # Generate complexity comparison
        comparison = self._generate_complexity_comparison(complexity_summary)
        
        # Calculate win rates
        win_rates = {}
        for algorithm, data in algorithm_metrics.items():
            if data['games'] > 0:
                win_rates[algorithm] = data['wins'] / data['games']
        
        return {
            'algorithm_metrics': complexity_summary,
            'complexity_comparison': comparison,
            'win_rates': win_rates,
            'performance_ranking': self._rank_algorithms(complexity_summary, win_rates),
            'scalability_analysis': self._analyze_scalability(algorithm_metrics)
        }
    
    def _analyze_move_qualities(self, move_history: List[Dict]) -> Dict[str, Any]:
        """Analyze the quality distribution of moves."""
        quality_counts = {'Optimal': 0, 'Good': 0, 'Inaccuracy': 0, 'Mistake': 0, 'Blunder': 0}
        player_qualities = {1: quality_counts.copy(), 2: quality_counts.copy()}
        critical_mistakes = []
        
        for move_data in move_history:
            if 'quality' in move_data and move_data['move']:
                quality = move_data['quality']
                player = move_data['player']
                
                # Skip invalid quality classifications
                if quality not in quality_counts:
                    continue
                    
                quality_counts[quality] += 1
                player_qualities[player][quality] += 1
                
                # Record critical mistakes
                if quality in ['Mistake', 'Blunder']:
                    critical_mistakes.append({
                        'move_number': move_data['move_number'],
                        'player': player,
                        'move': move_data['move'],
                        'quality': quality,
                        'evaluation': move_data.get('evaluation', 0)
                    })
        
        total_moves = sum(quality_counts.values())
        accuracy = (quality_counts['Optimal'] + quality_counts['Good']) / max(1, total_moves)
        
        return {
            'overall_distribution': quality_counts,
            'player_distributions': player_qualities,
            'critical_mistakes': critical_mistakes,
            'accuracy_rate': accuracy,
            'mistake_rate': (quality_counts['Mistake'] + quality_counts['Blunder']) / max(1, total_moves)
        }
    
    def _find_turning_points(self, evaluations: List[float], move_history: List[Dict]) -> List[Dict]:
        """Identify critical turning points in the game."""
        turning_points = []
        
        if len(evaluations) < 2:
            return turning_points
        
        # Find significant evaluation swings
        for i in range(1, len(evaluations)):
            eval_change = abs(evaluations[i] - evaluations[i-1])
            
            if eval_change > 50:  # Significant swing threshold
                # Find the corresponding move
                move_data = None
                if i < len(move_history):
                    move_data = move_history[i]
                
                turning_point = {
                    'move_number': i + 1,
                    'evaluation_change': evaluations[i] - evaluations[i-1],
                    'new_evaluation': evaluations[i],
                    'previous_evaluation': evaluations[i-1],
                    'magnitude': eval_change,
                    'move': move_data['move'] if move_data else None,
                    'player': move_data['player'] if move_data else None,
                    'description': self._describe_turning_point(evaluations[i] - evaluations[i-1], eval_change)
                }
                turning_points.append(turning_point)
        
        # Sort by magnitude (most significant first)
        turning_points.sort(key=lambda x: x['magnitude'], reverse=True)
        
        return turning_points[:5]  # Return top 5 turning points
    
    def _describe_turning_point(self, change: float, magnitude: float) -> str:
        """Generate description for a turning point."""
        direction = "gained" if change > 0 else "lost"
        intensity = "massive" if magnitude > 150 else "significant" if magnitude > 100 else "notable"
        
        return f"Black {direction} {intensity} advantage ({change:+.0f} points)"
    
    def _analyze_strategic_patterns(self, move_history: List[Dict]) -> Dict[str, Any]:
        """Analyze strategic patterns in the game."""
        patterns = {
            'corner_captures': {'Black': 0, 'White': 0},
            'edge_plays': {'Black': 0, 'White': 0},
            'x_square_plays': {'Black': 0, 'White': 0},
            'mobility_sacrifice': {'Black': 0, 'White': 0}
        }
        
        board = OthelloBoard()
        
        for move_data in move_history:
            if not move_data['move']:
                continue
            
            move = move_data['move']
            player = move_data['player']
            player_name = 'Black' if player == 1 else 'White'
            
            row, col = move
            
            # Check for corner captures
            if board.is_corner(row, col):
                patterns['corner_captures'][player_name] += 1
            
            # Check for edge plays
            elif board.is_edge(row, col):
                patterns['edge_plays'][player_name] += 1
            
            # Check for X-square plays (generally bad)
            x_squares = [(1, 1), (1, 6), (6, 1), (6, 6)]
            if (row, col) in x_squares:
                patterns['x_square_plays'][player_name] += 1
            
            # Make the move for next iteration
            board.make_move(row, col)
        
        return patterns
    
    def _generate_coaching_insights(self, move_history: List[Dict], evaluations: List[float]) -> List[StrategicInsight]:
        """Generate coaching insights based on game analysis."""
        insights = []
        
        # Look for patterns in mistakes
        mistakes = [m for m in move_history if m.get('quality') in ['Mistake', 'Blunder']]
        
        for mistake in mistakes:
            insight_text = self._generate_mistake_insight(mistake)
            
            insight = StrategicInsight(
                move_number=mistake['move_number'],
                player=mistake['player'],
                move=mistake['move'],
                quality=mistake['quality'],
                evaluation_change=mistake.get('evaluation', 0),
                insight=insight_text
            )
            insights.append(insight)
        
        # Add strategic insights
        insights.extend(self._generate_strategic_coaching(move_history))
        
        return insights[:10]  # Return top 10 insights
    
    def _generate_mistake_insight(self, mistake: Dict) -> str:
        """Generate specific insight for a mistake."""
        move = mistake['move']
        quality = mistake['quality']
        
        if quality == 'Blunder':
            return f"Critical blunder at {move} - this move likely cost the game. Consider corner access and mobility."
        else:
            return f"Mistake at {move} - missed a better opportunity. Review position evaluation."
    
    def _generate_strategic_coaching(self, move_history: List[Dict]) -> List[StrategicInsight]:
        """Generate general strategic coaching insights."""
        insights = []
        
        # Check for corner opportunity misses
        board = OthelloBoard()
        for move_data in move_history:
            if not move_data['move']:
                continue
            
            move = move_data['move']
            player = move_data['player']
            
            # Check if corner was available but not taken
            corners = [(0, 0), (0, 7), (7, 0), (7, 7)]
            available_corners = [c for c in corners if board.is_valid_move(c[0], c[1], player)]
            
            if available_corners and not board.is_corner(move[0], move[1]):
                insight = StrategicInsight(
                    move_number=move_data['move_number'],
                    player=player,
                    move=move,
                    quality='Strategic',
                    evaluation_change=0,
                    insight=f"Corner {available_corners[0]} was available - corners are extremely valuable!"
                )
                insights.append(insight)
            
            board.make_move(move[0], move[1])
        
        return insights
    
    def _analyze_game_phases(self, move_history: List[Dict], evaluations: List[float]) -> Dict[str, Any]:
        """Analyze performance in different game phases."""
        total_moves = len(move_history)
        
        phases = {
            'opening': {
                'moves': move_history[:min(10, total_moves//3)],
                'evaluations': evaluations[:min(10, total_moves//3)]
            },
            'midgame': {
                'moves': move_history[min(10, total_moves//3):max(10, 2*total_moves//3)],
                'evaluations': evaluations[min(10, total_moves//3):max(10, 2*total_moves//3)]
            },
            'endgame': {
                'moves': move_history[max(10, 2*total_moves//3):],
                'evaluations': evaluations[max(10, 2*total_moves//3):]
            }
        }
        
        phase_analysis = {}
        for phase_name, phase_data in phases.items():
            if not phase_data['moves']:
                continue
            
            phase_moves = phase_data['moves']
            phase_evals = phase_data['evaluations']
            
            # Calculate metrics for this phase
            avg_time = statistics.mean([m.get('time_taken', 0) for m in phase_moves])
            mistakes = [m for m in phase_moves if m.get('quality') in ['Mistake', 'Blunder']]
            
            eval_variance = statistics.variance(phase_evals) if len(phase_evals) > 1 else 0
            
            phase_analysis[phase_name] = {
                'move_count': len(phase_moves),
                'avg_time_per_move': avg_time,
                'mistake_count': len(mistakes),
                'evaluation_variance': eval_variance,
                'stability': 'High' if eval_variance < 100 else 'Medium' if eval_variance < 400 else 'Low'
            }
        
        return phase_analysis
    
    def _generate_final_assessment(self, game_data: Dict, quality_analysis: Dict) -> Dict[str, Any]:
        """Generate final assessment and recommendations."""
        winner = game_data['winner']
        final_score = game_data['final_score']
        
        # Determine game outcome description
        score_diff = abs(final_score[0] - final_score[1])
        if score_diff > 30:
            outcome = "decisive victory"
        elif score_diff > 15:
            outcome = "clear victory"
        else:
            outcome = "close game"
        
        # Generate recommendations based on mistakes
        recommendations = []
        critical_mistakes = quality_analysis['critical_mistakes']
        
        if len(critical_mistakes) > 3:
            recommendations.append("Focus on tactical awareness - too many critical mistakes.")
        
        if quality_analysis['accuracy_rate'] < 0.6:
            recommendations.append("Work on position evaluation and move selection.")
        
        recommendations.append("Study corner control and mobility principles.")
        
        return {
            'outcome_description': outcome,
            'winner': 'Black' if winner == 1 else 'White' if winner == 2 else 'Tie',
            'score_difference': score_diff,
            'overall_accuracy': quality_analysis['accuracy_rate'],
            'critical_mistake_count': len(critical_mistakes),
            'recommendations': recommendations
        }
    
    def _get_time_complexity(self, algorithm: str) -> str:
        """Get time complexity for an algorithm."""
        complexities = {
            'Greedy': 'O(b)',
            'Minimax': 'O(b^d)',
            'Alpha-Beta': 'O(b^(d/2))',
            'MCTS': 'O(N * L)'
        }
        return complexities.get(algorithm, 'N/A')
    
    def _get_space_complexity(self, algorithm: str) -> str:
        """Get space complexity for an algorithm."""
        complexities = {
            'Greedy': 'O(1)',
            'Minimax': 'O(d)',
            'Alpha-Beta': 'O(d)',
            'MCTS': 'O(N)'
        }
        return complexities.get(algorithm, 'N/A')
    
    def _generate_complexity_comparison(self, metrics: Dict[str, ComplexityMetrics]) -> Dict[str, Any]:
        """Generate complexity comparison analysis."""
        if not metrics:
            return {}
        
        # Find fastest and slowest
        algorithms = list(metrics.keys())
        times = [metrics[alg].avg_time_per_move for alg in algorithms]
        
        fastest_idx = times.index(min(times))
        slowest_idx = times.index(max(times))
        
        fastest = algorithms[fastest_idx]
        slowest = algorithms[slowest_idx]
        
        # Calculate efficiency ratios
        efficiency_ratios = {}
        base_time = min(times)
        
        for alg in algorithms:
            efficiency_ratios[alg] = metrics[alg].avg_time_per_move / base_time
        
        return {
            'fastest_algorithm': fastest,
            'slowest_algorithm': slowest,
            'speed_difference_factor': max(times) / min(times),
            'efficiency_ratios': efficiency_ratios,
            'recommendation': f"{fastest} offers best performance, {slowest} provides deepest analysis"
        }
    
    def _rank_algorithms(self, metrics: Dict[str, ComplexityMetrics], win_rates: Dict[str, float]) -> List[Dict]:
        """Rank algorithms by overall performance."""
        rankings = []
        
        for algorithm in metrics.keys():
            metric = metrics[algorithm]
            win_rate = win_rates.get(algorithm, 0)
            
            # Calculate composite score (win rate weighted more heavily)
            time_score = 1.0 / (metric.avg_time_per_move + 0.001)  # Inverse time (higher is better)
            composite_score = win_rate * 0.7 + min(time_score, 1.0) * 0.3
            
            rankings.append({
                'algorithm': algorithm,
                'win_rate': win_rate,
                'avg_time': metric.avg_time_per_move,
                'composite_score': composite_score,
                'time_complexity': metric.time_complexity,
                'space_complexity': metric.space_complexity
            })
        
        rankings.sort(key=lambda x: x['composite_score'], reverse=True)
        
        return rankings
    
    def _analyze_scalability(self, algorithm_data: Dict) -> Dict[str, Any]:
        """Analyze scalability characteristics of algorithms."""
        scalability = {}
        
        for algorithm, data in algorithm_data.items():
            if data['games'] == 0:
                continue
            
            avg_time = statistics.mean(data['times']) if data['times'] else 0
            
            # Predict scalability based on known complexity
            if algorithm == 'Greedy':
                scalability[algorithm] = {
                    'scalability_rating': 'Excellent',
                    'predicted_10x_slowdown': 10,  # Linear with moves
                    'memory_usage': 'Constant'
                }
            elif algorithm == 'MCTS':
                scalability[algorithm] = {
                    'scalability_rating': 'Good',
                    'predicted_10x_slowdown': 10,  # Linear with simulations
                    'memory_usage': 'Linear with simulations'
                }
            elif algorithm == 'Alpha-Beta':
                scalability[algorithm] = {
                    'scalability_rating': 'Fair',
                    'predicted_10x_slowdown': 50,  # Better than minimax
                    'memory_usage': 'Linear with depth'
                }
            elif algorithm == 'Minimax':
                scalability[algorithm] = {
                    'scalability_rating': 'Poor',
                    'predicted_10x_slowdown': 100,  # Exponential
                    'memory_usage': 'Linear with depth'
                }
        
        return scalability
    
    # Simplified analysis functions for WebGame
    def _create_game_summary(self, game_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create game summary from WebGame data."""
        final_score = game_data.get('final_score', [0, 0])
        winner = game_data.get('winner', 0)
        duration = game_data.get('duration', 0)
        total_moves = len(game_data.get('move_history', []))
        
        # Calculate average move time
        move_times = [m.get('time_taken', 0) for m in game_data.get('move_history', [])]
        avg_move_time = statistics.mean(move_times) if move_times else 0
        
        # Calculate score margin
        score_diff = abs(final_score[0] - final_score[1])
        
        return {
            'winner': winner,
            'final_score': final_score,
            'total_moves': total_moves,
            'game_duration': duration,
            'avg_move_time': avg_move_time,
            'largest_lead': score_diff,
            'lead_changes': self._count_lead_changes(game_data.get('evaluations', [])),
            'turning_point': self._find_biggest_swing(game_data.get('evaluations', []))
        }
    
    def _create_move_evaluations(self, move_history: List[Dict], evaluations: List[float]) -> List[Dict]:
        """Create move evaluations for the frontend."""
        move_evals = []
        
        for i, move_data in enumerate(move_history):
            eval_change = 0
            if i < len(evaluations) - 1:
                eval_change = evaluations[i + 1] - evaluations[i]
            
            move_eval = {
                'move_number': move_data.get('move_number', i + 1),
                'player': move_data.get('player', 1),
                'move': move_data.get('move'),
                'time_taken': move_data.get('time_taken', 0),
                'evaluation': evaluations[i] if i < len(evaluations) else 0,
                'evaluation_change': eval_change,
                'nodes_explored': 0,  # Not available in WebGame
                'score_before': move_data.get('score_before', [0, 0]),
                'score_after': move_data.get('score_after', [0, 0])
            }
            move_evals.append(move_eval)
        
        return move_evals
    
    def _create_positional_analysis(self, game_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create positional analysis."""
        # Simplified positional analysis
        final_score = game_data.get('final_score', [0, 0])
        black_score, white_score = final_score
        
        return {
            'corner_control': {'black': 0, 'white': 0},  # Would need board state
            'edge_stability': {'black': 50.0, 'white': 50.0},  # Simplified
            'mobility': {'black': black_score, 'white': white_score},
            'frontier_discs': {'black': 0, 'white': 0}  # Simplified
        }
    
    def _create_player_comparison(self, game_data: Dict[str, Any], move_history: List[Dict]) -> Dict[str, Any]:
        """Create player comparison."""
        players = game_data.get('players', {})
        print(f"DEBUG: Players data: {players}")  # Debug logging
        
        # Calculate stats for each player
        player_stats = {}
        for player_num in [1, 2]:
            player_moves = [m for m in move_history if m.get('player') == player_num]
            move_times = [m.get('time_taken', 0) for m in player_moves]
            
            # Try different ways to access player info
            player_info = players.get(player_num, players.get(str(player_num), {}))
            print(f"DEBUG: Player {player_num} info: {player_info}")  # Debug logging
            
            # Extract algorithm name with fallback
            algorithm = 'unknown'
            if 'stats' in player_info and 'algorithm' in player_info['stats']:
                algorithm = player_info['stats']['algorithm']
            elif 'algorithm' in player_info:
                algorithm = player_info['algorithm']
            elif 'name' in player_info:
                # Extract from name if available: "Player 1 (alphabeta)"
                name = player_info['name']
                if '(' in name and ')' in name:
                    algorithm = name.split('(')[1].split(')')[0]
            
            print(f"DEBUG: Player {player_num} algorithm: {algorithm}")  # Debug logging
            
            # Calculate more realistic decision quality based on move consistency
            decision_quality = 75.0  # Base quality
            if move_times:
                # Better decision quality for consistent timing (less variation)
                time_variance = statistics.variance(move_times) if len(move_times) > 1 else 0
                if time_variance < 0.5:  # Very consistent timing
                    decision_quality = 85.0
                elif time_variance > 2.0:  # Very inconsistent timing
                    decision_quality = 65.0
            
            # Estimate blunders based on very long thinking times (potential mistakes)
            blunders = sum(1 for t in move_times if t > 3.0)  # Moves that took over 3 seconds
            
            stats = {
                'algorithm': algorithm,
                'avg_move_time': statistics.mean(move_times) if move_times else 0,
                'avg_nodes_explored': self._estimate_nodes_explored(algorithm, statistics.mean(move_times) if move_times else 0),
                'decision_quality': decision_quality,
                'blunders': blunders
            }
            
            player_name = 'black' if player_num == 1 else 'white'
            player_stats[player_name] = stats
        
        print(f"DEBUG: Final player stats: {player_stats}")  # Debug logging
        return player_stats
    
    def _estimate_nodes_explored(self, algorithm: str, avg_time: float) -> int:
        """Estimate nodes explored based on algorithm and time taken."""
        base_nodes = {
            'human': 0,
            'greedy': 64,  # Just evaluate all possible moves
            'minimax': int(1000 * avg_time),  # Rough estimate
            'alphabeta': int(500 * avg_time),  # More efficient than minimax
            'mcts': int(100 * avg_time * 10),  # Simulations
            'unknown': 0
        }
        return base_nodes.get(algorithm, 0)
    
    def _generate_simple_insights(self, move_history: List[Dict], evaluations: List[float], game_data: Dict[str, Any]) -> List[Dict]:
        """Generate simple insights."""
        insights = []
        
        # Game outcome insight
        winner = game_data.get('winner', 0)
        final_score = game_data.get('final_score', [0, 0])
        score_diff = abs(final_score[0] - final_score[1])
        
        if winner != 0:
            winner_name = 'Black' if winner == 1 else 'White'
            if score_diff > 30:
                insights.append({
                    'type': 'strategic',
                    'importance': 'High',
                    'title': 'Decisive Victory',
                    'description': f'{winner_name} won by a large margin ({score_diff} points). This indicates strong strategic play.',
                    'move_reference': None
                })
            else:
                insights.append({
                    'type': 'strategic',
                    'importance': 'Medium',
                    'title': 'Close Game',
                    'description': f'{winner_name} won by a narrow margin ({score_diff} points). Both players showed competitive play.',
                    'move_reference': None
                })
        
        # Find big evaluation swings
        if len(evaluations) > 1:
            max_swing = 0
            swing_move = 0
            for i in range(1, len(evaluations)):
                swing = abs(evaluations[i] - evaluations[i-1])
                if swing > max_swing:
                    max_swing = swing
                    swing_move = i
            
            if max_swing > 50:
                insights.append({
                    'type': 'tactical',
                    'importance': 'High',
                    'title': 'Critical Turning Point',
                    'description': f'Move {swing_move + 1} caused a major evaluation swing of {max_swing:.1f} points.',
                    'move_reference': swing_move + 1
                })
        
        # Algorithm performance insight
        players = game_data.get('players', {})
        algorithms = [p.get('stats', {}).get('algorithm', 'unknown') for p in players.values()]
        
        if 'human' in algorithms and winner != 0:
            human_player = None
            for num, player in players.items():
                if player.get('stats', {}).get('algorithm') == 'human':
                    human_player = int(num)
                    break
            
            if human_player == winner:
                insights.append({
                    'type': 'strategic',
                    'importance': 'Medium',
                    'title': 'Human Victory',
                    'description': 'The human player successfully defeated the AI opponent!',
                    'move_reference': None
                })
        
        return insights
    
    def _find_turning_points_simple(self, evaluations: List[float], move_history: List[Dict]) -> List[Dict]:
        """Find turning points with simplified logic."""
        turning_points = []
        
        if len(evaluations) < 2:
            return turning_points
        
        for i in range(1, len(evaluations)):
            change = evaluations[i] - evaluations[i-1]
            if abs(change) > 30:  # Significant change threshold
                turning_points.append({
                    'move_number': i + 1,
                    'evaluation_change': change,
                    'magnitude': abs(change),
                    'description': f"Move {i + 1}: {'+' if change > 0 else ''}{change:.1f} point swing"
                })
        
        return sorted(turning_points, key=lambda x: x['magnitude'], reverse=True)[:3]
    
    def _analyze_strategic_patterns_simple(self, move_history: List[Dict]) -> Dict[str, Any]:
        """Simple strategic pattern analysis."""
        return {
            'total_moves': len(move_history),
            'avg_time_per_move': statistics.mean([m.get('time_taken', 0) for m in move_history]) if move_history else 0,
            'longest_think': max([m.get('time_taken', 0) for m in move_history]) if move_history else 0
        }
    
    def _count_lead_changes(self, evaluations: List[float]) -> int:
        """Count how many times the lead changed."""
        if len(evaluations) < 2:
            return 0
        
        changes = 0
        for i in range(1, len(evaluations)):
            prev_leader = 1 if evaluations[i-1] > 0 else 2
            curr_leader = 1 if evaluations[i] > 0 else 2
            if prev_leader != curr_leader:
                changes += 1
        
        return changes
    
    def _find_biggest_swing(self, evaluations: List[float]) -> Optional[int]:
        """Find the move with the biggest evaluation swing."""
        if len(evaluations) < 2:
            return None
        
        max_swing = 0
        swing_move = None
        
        for i in range(1, len(evaluations)):
            swing = abs(evaluations[i] - evaluations[i-1])
            if swing > max_swing:
                max_swing = swing
                swing_move = i + 1
        
        return swing_move if max_swing > 20 else None
    
    def generate_report(self, strategic_analysis: Dict, complexity_analysis: Dict) -> str:
        """Generate a comprehensive analysis report."""
        report = []
        report.append("=== OTHELLO GAME ANALYSIS REPORT ===\n")
        
        # Strategic Analysis Section
        if strategic_analysis:
            report.append("🎯 STRATEGIC ANALYSIS")
            report.append("=" * 30)
            
            # Final assessment
            final = strategic_analysis.get('final_assessment', {})
            report.append(f"Game Outcome: {final.get('outcome_description', 'Unknown')}")
            report.append(f"Winner: {final.get('winner', 'Unknown')}")
            report.append(f"Overall Accuracy: {final.get('overall_accuracy', 0):.1%}")
            report.append(f"Critical Mistakes: {final.get('critical_mistake_count', 0)}")
            
            # Move quality distribution
            quality_dist = strategic_analysis.get('move_quality_analysis', {}).get('overall_distribution', {})
            report.append("\n📊 Move Quality Distribution:")
            for quality, count in quality_dist.items():
                report.append(f"  {quality}: {count}")
            
            # Turning points
            turning_points = strategic_analysis.get('turning_points', [])
            if turning_points:
                report.append("\n🔄 Key Turning Points:")
                for tp in turning_points[:3]:
                    report.append(f"  Move {tp['move_number']}: {tp['description']}")
            
            # Recommendations
            recommendations = final.get('recommendations', [])
            if recommendations:
                report.append("\n💡 Recommendations:")
                for rec in recommendations:
                    report.append(f"  • {rec}")
        
        # Complexity Analysis Section
        if complexity_analysis:
            report.append("\n\n⚡ COMPLEXITY ANALYSIS")
            report.append("=" * 30)
            
            # Performance ranking
            rankings = complexity_analysis.get('performance_ranking', [])
            if rankings:
                report.append("🏆 Algorithm Performance Ranking:")
                for i, rank in enumerate(rankings, 1):
                    report.append(f"  {i}. {rank['algorithm']}: {rank['win_rate']:.1%} win rate, {rank['avg_time']:.4f}s avg")
            
            # Efficiency comparison
            comparison = complexity_analysis.get('complexity_comparison', {})
            if comparison:
                fastest = comparison.get('fastest_algorithm')
                slowest = comparison.get('slowest_algorithm')
                factor = comparison.get('speed_difference_factor', 1)
                report.append(f"\n⚡ Speed Analysis:")
                report.append(f"  Fastest: {fastest}")
                report.append(f"  Slowest: {slowest}")
                report.append(f"  Speed difference: {factor:.1f}x")
            
            # Scalability
            scalability = complexity_analysis.get('scalability_analysis', {})
            if scalability:
                report.append("\n📈 Scalability Assessment:")
                for alg, data in scalability.items():
                    rating = data.get('scalability_rating', 'Unknown')
                    report.append(f"  {alg}: {rating}")
        
        return "\n".join(report)

def demo_analysis():
    """Demonstration of the analysis system."""
    print("=== Othello Analysis System Demo ===")
    
    # Create sample games for analysis
    game_manager = GameManager()
    analyzer = OthelloAnalyzer()
    
    # Run a few sample games
    print("Running sample games for analysis...")
    
    # Game 1: Greedy vs Minimax
    player1 = game_manager.create_player('greedy', 1)
    player2 = game_manager.create_player('minimax', 2, depth=3)
    game1 = game_manager.play_game(player1, player2, verbose=False)
    
    # Game 2: Alpha-Beta vs MCTS
    player3 = game_manager.create_player('alphabeta', 1, depth=4)
    player4 = game_manager.create_player('mcts', 2, simulations=500)
    game2 = game_manager.play_game(player3, player4, verbose=False)
    
    games = [game1, game2]
    
    # Analyze strategic performance for first game
    strategic_analysis = analyzer.analyze_strategic_performance(game1)
    
    # Analyze complexity across all games
    complexity_analysis = analyzer.analyze_complexity_performance(games)
    
    # Generate comprehensive report
    report = analyzer.generate_report(strategic_analysis, complexity_analysis)
    print("\n" + report)

if __name__ == "__main__":
    demo_analysis()
