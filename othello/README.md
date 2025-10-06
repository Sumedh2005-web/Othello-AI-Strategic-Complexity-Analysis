# Othello AI: Strategic & Complexity Analysis

A comprehensive implementation and analysis system for Othello (Reversi) featuring four decision-making algorithms with detailed strategic and computational complexity analysis.

## 🎯 Project Overview

This project implements and compares four AI algorithms for Othello:
- **Greedy Algorithm**: Fast, immediate evaluation
- **Minimax**: Classic game tree search
- **Alpha-Beta Pruning**: Optimized minimax with branch pruning
- **Monte Carlo Tree Search (MCTS)**: Simulation-based with UCT

**Dual Analysis Goals:**
1. **Complexity Analysis**: Measure computational costs (time, space, nodes explored)
2. **Strategic Analysis**: Evaluate move quality, detect mistakes, generate coaching insights

## 🚀 Features

### 🧠 AI Algorithms
- **Greedy**: O(b) complexity, instant moves
- **Minimax**: O(b^d) complexity, perfect foresight
- **Alpha-Beta**: O(b^(d/2)) complexity, efficient pruning  
- **MCTS**: O(N × game_length) complexity, adaptive strength

### 📊 Strategic Analysis
- Move quality classification (Optimal, Good, Inaccuracy, Mistake, Blunder)
- Turning point identification
- Strategic pattern analysis (corners, edges, mobility)
- Game phase analysis (opening, midgame, endgame)
- Human-readable coaching recommendations

### ⚡ Complexity Analysis
- Time and space complexity measurement
- Node exploration tracking
- Algorithm performance comparison
- Scalability assessment
- Win rate analysis

### 📈 Visualization
- Evaluation trend graphs
- Move quality distributions
- Algorithm performance comparisons
- Strategic pattern charts
- Comprehensive game reports

## 📁 Project Structure

```
Othello-AI-Analysis/
├── board.py              # Board representation + rules
├── evaluation.py         # Evaluation heuristics
├── greedy.py             # Greedy algorithm
├── minimax.py            # Minimax algorithm  
├── alphabeta.py          # Alpha-Beta pruning
├── mcts.py               # Monte Carlo Tree Search
├── play.py               # Human vs AI / AI vs AI gameplay
├── analysis.py           # Strategic + complexity analysis
├── visualize.ipynb       # Visualization notebook
└── README.md             # This documentation
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Required packages:

```bash
pip install matplotlib numpy pandas seaborn jupyter
```

### Quick Start

1. **Clone/Download** the project files
2. **Run a quick demo**:

```bash
python play.py
```

3. **Start analysis**:

```bash
python analysis.py
```

## 🎮 Usage Examples

### Basic Gameplay

```python
from play import GameManager

# Create game manager
game_manager = GameManager()

# Human vs AI
human = game_manager.create_player('human', 1)
ai = game_manager.create_player('alphabeta', 2, depth=6)
game_data = game_manager.play_game(human, ai)

# AI vs AI
player1 = game_manager.create_player('mcts', 1, simulations=1000)
player2 = game_manager.create_player('alphabeta', 2, depth=5)
game_data = game_manager.play_game(player1, player2)
```

### Strategic Analysis

```python
from analysis import OthelloAnalyzer

analyzer = OthelloAnalyzer()
strategic_analysis = analyzer.analyze_strategic_performance(game_data)

# View results
print("Move Quality:", strategic_analysis['move_quality_analysis'])
print("Turning Points:", strategic_analysis['turning_points'])
print("Final Assessment:", strategic_analysis['final_assessment'])
```

### Complexity Analysis

```python
# Analyze multiple games
games = [game1, game2, game3]  # List of game data
complexity_analysis = analyzer.analyze_complexity_performance(games)

print("Performance Ranking:", complexity_analysis['performance_ranking'])
print("Scalability:", complexity_analysis['scalability_analysis'])
```

### Algorithm Comparison

```python
# Create different AI players
players = {
    'greedy': game_manager.create_player('greedy', 1),
    'minimax': game_manager.create_player('minimax', 1, depth=4),
    'alphabeta': game_manager.create_player('alphabeta', 1, depth=6),
    'mcts': game_manager.create_player('mcts', 1, simulations=1000)
}

# Test each algorithm
for name, player in players.items():
    opponent = game_manager.create_player('minimax', 2, depth=3)
    result = game_manager.play_game(player, opponent, verbose=False)
    print(f"{name}: {result['final_score']} in {result['duration']:.2f}s")
```

## 🧪 Algorithm Details

### Greedy Algorithm
```python
from greedy import GreedyPlayer

player = GreedyPlayer(player_num=1)
move, stats = player.get_move(board)

print(f"Time: {stats['time_taken']:.4f}s")
print(f"Nodes: {stats['nodes_explored']}")
```

**Characteristics:**
- ✅ Fastest execution (O(b))
- ✅ Constant memory usage
- ❌ Myopic, misses tactics
- ❌ Weak against strategic opponents

### Minimax Algorithm
```python
from minimax import MinimaxPlayer

player = MinimaxPlayer(player_num=1, depth=5)
move, stats = player.get_move(board)

# Get principal variation
pv = player.get_principal_variation(board, depth=3)
print(f"Best line: {pv}")
```

**Characteristics:**
- ✅ Perfect play within search depth
- ✅ Strong tactical vision
- ❌ Exponential time complexity
- ❌ Limited depth due to performance

### Alpha-Beta Pruning
```python
from alphabeta import AlphaBetaPlayer

player = AlphaBetaPlayer(player_num=1, depth=7)
move, stats = player.get_move(board)

print(f"Nodes explored: {stats['nodes_explored']}")
print(f"Nodes pruned: {stats['nodes_pruned']}")
print(f"Pruning efficiency: {stats['pruning_efficiency']:.1f}%")
```

**Characteristics:**
- ✅ Same result as Minimax but faster
- ✅ Enables deeper search
- ✅ Excellent pruning efficiency
- ❌ Still exponential in worst case

### Monte Carlo Tree Search
```python
from mcts import MCTSPlayer

player = MCTSPlayer(player_num=1, simulations=2000, exploration_param=1.4)
move, stats = player.get_move(board)

print(f"Simulations: {stats['simulations']}")
print(f"Tree size: {stats['tree_size']}")
print(f"Best move visits: {stats['best_move_visits']}")
```

**Characteristics:**
- ✅ Scales with available time
- ✅ Strong in complex positions
- ✅ Handles large search spaces
- ❌ Requires many simulations for accuracy

## 📈 Analysis Examples

### Example Strategic Report

```
=== OTHELLO GAME ANALYSIS REPORT ===

🎯 STRATEGIC ANALYSIS
==============================
Game Outcome: decisive victory
Winner: Black
Overall Accuracy: 73.5%
Critical Mistakes: 2

📊 Move Quality Distribution:
  Optimal: 15
  Good: 8
  Inaccuracy: 4
  Mistake: 2
  Blunder: 1

🔄 Key Turning Points:
  Move 14: Black gained significant advantage (+67 points)
  Move 22: White lost massive advantage (-89 points)
  Move 31: Black gained notable advantage (+52 points)

💡 Recommendations:
  • Focus on tactical awareness - too many critical mistakes.
  • Study corner control and mobility principles.

⚡ COMPLEXITY ANALYSIS
==============================
🏆 Algorithm Performance Ranking:
  1. Alpha-Beta: 60.0% win rate, 0.0234s avg
  2. MCTS: 50.0% win rate, 0.1456s avg
  3. Minimax: 40.0% win rate, 0.0891s avg
  4. Greedy: 20.0% win rate, 0.0012s avg

⚡ Speed Analysis:
  Fastest: Greedy
  Slowest: MCTS
  Speed difference: 121.3x

📈 Scalability Assessment:
  Greedy: Excellent
  MCTS: Good
  Alpha-Beta: Fair
  Minimax: Poor
```

### Complexity Comparison Table

| Algorithm | Time Complexity | Space Complexity | Avg Time/Move | Win Rate | Scalability |
|-----------|----------------|------------------|---------------|----------|-------------|
| Greedy | O(b) | O(1) | 0.001s | 25% | Excellent |
| Minimax | O(b^d) | O(d) | 0.089s | 40% | Poor |
| Alpha-Beta | O(b^(d/2)) | O(d) | 0.023s | 60% | Fair |
| MCTS | O(N×L) | O(N) | 0.146s | 55% | Good |

*b=branching factor (~15), d=depth (4-7), N=simulations (1000), L=game length*

## 📊 Visualization

### Using the Jupyter Notebook

1. **Start Jupyter**:
```bash
jupyter notebook visualize.ipynb
```

2. **Key Visualizations**:
   - **Evaluation Trends**: See how game advantage shifts
   - **Move Quality Charts**: Compare algorithm accuracy
   - **Performance Plots**: Speed vs strength trade-offs
   - **Strategic Patterns**: Corner control, mobility analysis

### Sample Visualizations

**Evaluation Trend Graph:**
- X-axis: Move number
- Y-axis: Position evaluation (+/- advantage)
- Highlights: Critical mistakes marked in red/orange
- Background: Shaded areas show advantage

**Algorithm Comparison:**
- Bar charts: Time per move, win rates
- Scatter plots: Speed vs performance trade-offs  
- Efficiency ratios: Relative performance metrics

## 🎯 Strategic Insights

### Key Othello Principles

1. **Corner Control** 🏆
   - Corners cannot be flipped once captured
   - Highest priority strategic goal
   - Worth significant material sacrifice

2. **Mobility** 🔄
   - Number of available moves
   - Often more important than piece count
   - Restricting opponent mobility is crucial

3. **Edge Control** ⚡
   - Edges are stable once controlled
   - Build edge control toward corners
   - Avoid giving opponent edge access

4. **Avoid X-Squares** ❌
   - Squares adjacent to corners
   - Give opponent corner access
   - Generally terrible moves

### Move Quality Classifications

- **Optimal** (0-5 point loss): Best possible move
- **Good** (5-15 point loss): Strong alternative  
- **Inaccuracy** (15-30 point loss): Suboptimal but playable
- **Mistake** (30-60 point loss): Significant error
- **Blunder** (60+ point loss): Game-changing error

## 🛠️ Advanced Usage

### Custom Evaluation Functions

```python
from evaluation import OthelloEvaluator

# Create custom evaluator
evaluator = OthelloEvaluator()

# Custom weights
custom_weights = {
    'piece_count': 2.0,
    'mobility': 10.0,
    'corner': 50.0,
    'position': 5.0,
    'edge': 8.0,
    'stability': 15.0
}

# Use in evaluation
score = evaluator.evaluate_position(board, player=1, weights=custom_weights)
```

### Tournament Mode

```python
def run_tournament(algorithms, games_per_matchup=10):
    """Run round-robin tournament"""
    results = {}
    
    for alg1 in algorithms:
        for alg2 in algorithms:
            if alg1 != alg2:
                wins = 0
                for _ in range(games_per_matchup):
                    p1 = create_player(alg1, 1)
                    p2 = create_player(alg2, 2) 
                    game = play_game(p1, p2, verbose=False)
                    if game['winner'] == 1:
                        wins += 1
                results[f"{alg1} vs {alg2}"] = wins / games_per_matchup
    
    return results
```

### Performance Tuning

```python
# Optimize Alpha-Beta depth based on time constraints
def adaptive_depth(time_limit=1.0):
    depth = 3
    while True:
        start = time.time()
        player = AlphaBetaPlayer(1, depth)
        # Test move on sample position
        move, stats = player.get_move(test_board)
        if stats['time_taken'] > time_limit:
            return depth - 1
        depth += 1
        if depth > 10:  # Safety limit
            break
    return depth

optimal_depth = adaptive_depth(time_limit=0.5)
```

## 🧪 Testing & Validation

### Run Built-in Tests

```python
# Test board functionality
python -c "from board import OthelloBoard; b = OthelloBoard(); print('Board test:', b.is_valid_move(2, 3, 1))"

# Test algorithms
python -c "from alphabeta import demo_alphabeta_player; demo_alphabeta_player()"

# Test analysis
python -c "from analysis import demo_analysis; demo_analysis()"
```

### Validate Game Rules

```python
def test_game_rules():
    board = OthelloBoard()
    
    # Test initial setup
    assert board.count_pieces(1) == 2  # Black starts with 2
    assert board.count_pieces(2) == 2  # White starts with 2
    
    # Test valid moves
    valid_moves = board.get_valid_moves(1)
    assert (2, 3) in valid_moves
    
    # Test move making
    assert board.make_move(2, 3, 1) == True
    assert board.count_pieces(1) == 4  # Should have 4 after move
    
    print("✅ All game rule tests passed!")

test_game_rules()
```

## 🚨 Common Issues & Solutions

### Performance Issues
**Problem**: Slow performance with deep searches
**Solution**: Use Alpha-Beta pruning or reduce depth
```python
# Instead of Minimax depth 6
player = MinimaxPlayer(1, depth=6)  # Slow

# Use Alpha-Beta for same strength
player = AlphaBetaPlayer(1, depth=8)  # Much faster
```

### Memory Issues  
**Problem**: MCTS using too much memory
**Solution**: Limit simulation count or add memory management
```python
# Reduce simulations for memory-constrained systems
player = MCTSPlayer(1, simulations=500)  # Instead of 2000
```

### Analysis Errors
**Problem**: "Game not completed" error in analysis
**Solution**: Ensure games finish completely
```python
# Always check game status
if game_data['status'] == 'completed':
    analysis = analyzer.analyze_strategic_performance(game_data)
```

## 🤝 Contributing

### Adding New Algorithms

1. **Create new algorithm file** following the pattern:
```python
class NewAlgorithmPlayer:
    def __init__(self, player, **kwargs):
        self.player = player
        self.name = f"New Algorithm Player {player}"
    
    def get_move(self, board):
        # Implementation here
        return move, statistics
    
    def get_statistics(self):
        # Return performance metrics
        pass
```

2. **Add to GameManager** in `play.py`:
```python
elif player_type.lower() == 'newalgorithm':
    return NewAlgorithmPlayer(player_num, **kwargs)
```

3. **Update analysis** to handle new algorithm metrics

### Improving Evaluation

The evaluation function can be enhanced with:
- **Pattern recognition**: Detect common tactical patterns
- **Endgame evaluation**: Special handling for game end
- **Learning**: Adjust weights based on game outcomes
- **Opening book**: Database of strong opening moves

## 📚 References & Further Reading

### Othello Strategy
- [Othello Strategy Guide](https://en.wikipedia.org/wiki/Reversi#Strategy)
- Corner control and mobility principles
- Edge stability concepts

### Algorithm Theory  
- **Minimax**: Classic game tree search algorithm
- **Alpha-Beta**: Minimax optimization with pruning
- **MCTS**: Monte Carlo methods for game playing
- **UCT**: Upper Confidence Bounds applied to trees

### Academic Papers
- "A Survey of Monte Carlo Tree Search Methods" - Browne et al.
- "Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search" - Rémi Coulom
- "Mastering the game of Go with deep neural networks and tree search" - Silver et al.

## 📄 License

This project is open source and available under the MIT License.

## 🎉 Acknowledgments

- Classic AI algorithms adapted for educational purposes
- Othello rules implementation based on standard tournament rules
- Analysis framework inspired by chess engine evaluation methods
- Visualization techniques adapted from data science best practices

---

**Ready to analyze some Othello games? Start with `python play.py` and dive into the strategic depths of AI vs AI combat! 🎮⚡**
