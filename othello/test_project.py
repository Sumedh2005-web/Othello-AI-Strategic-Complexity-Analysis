#!/usr/bin/env python3
"""
Quick test script for the Othello AI project.
Tests core functionality of all modules.
"""

def test_board():
    """Test board functionality."""
    print("Testing board functionality...")
    from board import OthelloBoard
    
    board = OthelloBoard()
    assert board.count_pieces(1) == 2
    assert board.count_pieces(2) == 2
    
    valid_moves = board.get_valid_moves(1)
    assert len(valid_moves) == 4
    assert (2, 3) in valid_moves
    
    # Make a move
    assert board.make_move(2, 3, 1) == True
    assert board.count_pieces(1) == 4
    
    print("✅ Board tests passed!")

def test_evaluation():
    """Test evaluation functionality."""
    print("Testing evaluation functionality...")
    from board import OthelloBoard
    from evaluation import OthelloEvaluator
    
    board = OthelloBoard()
    evaluator = OthelloEvaluator()
    
    # Test evaluation
    score = evaluator.evaluate_position(board, 1)
    assert isinstance(score, (int, float))
    
    # Test move quality
    board.make_move(2, 3, 1)
    quality = evaluator.get_move_quality(OthelloBoard(), (2, 3), 1)
    assert quality in ['Optimal', 'Good', 'Inaccuracy', 'Mistake', 'Blunder']
    
    print("✅ Evaluation tests passed!")

def test_algorithms():
    """Test AI algorithms."""
    print("Testing AI algorithms...")
    from board import OthelloBoard
    from greedy import GreedyPlayer
    from minimax import MinimaxPlayer
    from alphabeta import AlphaBetaPlayer
    from mcts import MCTSPlayer
    
    board = OthelloBoard()
    
    # Test each algorithm
    algorithms = [
        GreedyPlayer(1),
        MinimaxPlayer(1, depth=2),
        AlphaBetaPlayer(1, depth=3),
        MCTSPlayer(1, simulations=50)
    ]
    
    for player in algorithms:
        move, stats = player.get_move(board)
        assert move in board.get_valid_moves(1)
        assert 'time_taken' in stats
        assert 'algorithm' in stats
        print(f"  ✓ {stats['algorithm']} working")
    
    print("✅ Algorithm tests passed!")

def test_gameplay():
    """Test gameplay system."""
    print("Testing gameplay system...")
    from play import GameManager
    
    game_manager = GameManager()
    
    # Create players
    player1 = game_manager.create_player('greedy', 1)
    player2 = game_manager.create_player('greedy', 2)
    
    # Play a short game
    game_data = game_manager.play_game(player1, player2, verbose=False)
    
    assert game_data['status'] == 'completed'
    assert 'final_score' in game_data
    assert 'winner' in game_data
    assert len(game_data['move_history']) > 0
    
    print("✅ Gameplay tests passed!")

def test_analysis():
    """Test analysis system."""
    print("Testing analysis system...")
    from play import GameManager
    from analysis import OthelloAnalyzer
    
    # Generate a quick game
    game_manager = GameManager()
    player1 = game_manager.create_player('greedy', 1)
    player2 = game_manager.create_player('greedy', 2)
    game_data = game_manager.play_game(player1, player2, verbose=False)
    
    # Analyze it
    analyzer = OthelloAnalyzer()
    strategic_analysis = analyzer.analyze_strategic_performance(game_data)
    
    assert 'move_quality_analysis' in strategic_analysis
    assert 'final_assessment' in strategic_analysis
    
    # Test complexity analysis
    complexity_analysis = analyzer.analyze_complexity_performance([game_data])
    assert 'algorithm_metrics' in complexity_analysis
    
    print("✅ Analysis tests passed!")

def main():
    """Run all tests."""
    print("🎮 Othello AI Project Test Suite")
    print("=" * 40)
    
    try:
        test_board()
        test_evaluation()
        test_algorithms()
        test_gameplay()
        test_analysis()
        
        print("\n🎉 All tests passed! The project is ready to use.")
        print("\nQuick start commands:")
        print("  python play.py          # Start interactive gameplay")
        print("  python analysis.py      # Run analysis demo")
        print("  jupyter notebook visualize.ipynb  # Open visualization notebook")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    main()
