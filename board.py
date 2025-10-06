"""
Othello Board Implementation
Handles board state, move validation, and game rules for Othello/Reversi.
"""

import copy
from typing import List, Tuple, Optional, Set

class OthelloBoard:
    """
    Represents an Othello board with game state and move validation.
    
    Board representation:
    - 0: Empty
    - 1: Black (Player 1)
    - 2: White (Player 2)
    """
    
    def __init__(self, size: int = 8):
        self.size = size
        self.board = [[0 for _ in range(size)] for _ in range(size)]
        self.current_player = 1  # Black starts
        self.move_count = 0
        self.game_over = False
        
        # Initialize starting position
        self._setup_initial_position()
        
        # Directions for checking valid moves (8 directions)
        self.directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
    
    def _setup_initial_position(self):
        """Set up the initial 4 pieces in the center."""
        center = self.size // 2
        self.board[center-1][center-1] = 2  # White
        self.board[center-1][center] = 1    # Black
        self.board[center][center-1] = 1    # Black
        self.board[center][center] = 2      # White
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within board boundaries."""
        return 0 <= row < self.size and 0 <= col < self.size
    
    def is_empty(self, row: int, col: int) -> bool:
        """Check if position is empty."""
        return self.is_valid_position(row, col) and self.board[row][col] == 0
    
    def get_valid_moves(self, player: int = None) -> List[Tuple[int, int]]:
        """
        Get all valid moves for the given player.
        
        Args:
            player: Player number (1 or 2). If None, uses current_player.
            
        Returns:
            List of valid move positions as (row, col) tuples.
        """
        if player is None:
            player = self.current_player
            
        valid_moves = []
        
        for row in range(self.size):
            for col in range(self.size):
                if self.is_valid_move(row, col, player):
                    valid_moves.append((row, col))
        
        return valid_moves
    
    def is_valid_move(self, row: int, col: int, player: int = None) -> bool:
        """
        Check if a move is valid for the given player.
        
        Args:
            row, col: Move position
            player: Player number (1 or 2). If None, uses current_player.
            
        Returns:
            True if move is valid, False otherwise.
        """
        if player is None:
            player = self.current_player
            
        # Position must be empty
        if not self.is_empty(row, col):
            return False
        
        # Check if move captures opponent pieces in any direction
        for dr, dc in self.directions:
            if self._can_capture_in_direction(row, col, dr, dc, player):
                return True
        
        return False
    
    def _can_capture_in_direction(self, row: int, col: int, dr: int, dc: int, player: int) -> bool:
        """
        Check if placing a piece can capture opponent pieces in a specific direction.
        
        Args:
            row, col: Starting position
            dr, dc: Direction vector
            player: Current player
            
        Returns:
            True if pieces can be captured in this direction.
        """
        opponent = 3 - player  # Switch between 1 and 2
        r, c = row + dr, col + dc
        
        # Need at least one opponent piece
        if not self.is_valid_position(r, c) or self.board[r][c] != opponent:
            return False
        
        # Continue in direction looking for player's piece
        r, c = r + dr, c + dc
        while self.is_valid_position(r, c):
            if self.board[r][c] == 0:  # Empty space
                return False
            if self.board[r][c] == player:  # Found player's piece
                return True
            r, c = r + dr, c + dc
        
        return False
    
    def make_move(self, row: int, col: int, player: int = None) -> bool:
        """
        Make a move on the board.
        
        Args:
            row, col: Move position
            player: Player number (1 or 2). If None, uses current_player.
            
        Returns:
            True if move was successful, False otherwise.
        """
        if player is None:
            player = self.current_player
            
        if not self.is_valid_move(row, col, player):
            return False
        
        # Place the piece
        self.board[row][col] = player
        
        # Flip captured pieces in all directions
        for dr, dc in self.directions:
            self._flip_pieces_in_direction(row, col, dr, dc, player)
        
        # Update game state
        self.move_count += 1
        self._switch_player()
        self._check_game_over()
        
        return True
    
    def _flip_pieces_in_direction(self, row: int, col: int, dr: int, dc: int, player: int):
        """Flip captured pieces in a specific direction."""
        if not self._can_capture_in_direction(row, col, dr, dc, player):
            return
        
        opponent = 3 - player
        r, c = row + dr, col + dc
        pieces_to_flip = []
        
        # Collect pieces to flip
        while self.is_valid_position(r, c) and self.board[r][c] == opponent:
            pieces_to_flip.append((r, c))
            r, c = r + dr, c + dc
        
        # Flip the pieces
        for flip_r, flip_c in pieces_to_flip:
            self.board[flip_r][flip_c] = player
    
    def _switch_player(self):
        """Switch to the other player."""
        self.current_player = 3 - self.current_player
    
    def _check_game_over(self):
        """Check if the game is over."""
        # Game is over if no valid moves for current player
        current_moves = self.get_valid_moves(self.current_player)
        opponent_moves = self.get_valid_moves(3 - self.current_player)
        
        if not current_moves:
            if not opponent_moves:
                # No moves for either player - game over
                self.game_over = True
            else:
                # Skip current player's turn
                self._switch_player()
        
        # Also check if board is full
        if self.move_count >= self.size * self.size - 4:  # -4 for initial pieces
            self.game_over = True
    
    def get_score(self) -> Tuple[int, int]:
        """
        Get current score.
        
        Returns:
            Tuple of (black_score, white_score)
        """
        black_count = sum(row.count(1) for row in self.board)
        white_count = sum(row.count(2) for row in self.board)
        return black_count, white_count
    
    def get_winner(self) -> Optional[int]:
        """
        Get the winner of the game.
        
        Returns:
            Winner player number (1 or 2), or None if tie.
        """
        if not self.game_over:
            return None
        
        black_score, white_score = self.get_score()
        if black_score > white_score:
            return 1
        elif white_score > black_score:
            return 2
        else:
            return None  # Tie
    
    def copy(self) -> 'OthelloBoard':
        """Create a deep copy of the board."""
        new_board = OthelloBoard(self.size)
        new_board.board = copy.deepcopy(self.board)
        new_board.current_player = self.current_player
        new_board.move_count = self.move_count
        new_board.game_over = self.game_over
        return new_board
    
    def display(self) -> str:
        """
        Return a string representation of the board.
        
        Returns:
            Formatted board string.
        """
        symbols = {0: '.', 1: 'B', 2: 'W'}
        result = "  " + " ".join(str(i) for i in range(self.size)) + "\n"
        
        for i, row in enumerate(self.board):
            result += str(i) + " " + " ".join(symbols[cell] for cell in row) + "\n"
        
        black_score, white_score = self.get_score()
        result += f"\nScore - Black: {black_score}, White: {white_score}\n"
        result += f"Current Player: {'Black' if self.current_player == 1 else 'White'}\n"
        
        return result
    
    def __str__(self) -> str:
        return self.display()
    
    def get_board_state(self) -> List[List[int]]:
        """Get a copy of the current board state."""
        return copy.deepcopy(self.board)
    
    def is_corner(self, row: int, col: int) -> bool:
        """Check if position is a corner."""
        corners = [(0, 0), (0, self.size-1), (self.size-1, 0), (self.size-1, self.size-1)]
        return (row, col) in corners
    
    def is_edge(self, row: int, col: int) -> bool:
        """Check if position is on an edge (not corner)."""
        if self.is_corner(row, col):
            return False
        return row == 0 or row == self.size-1 or col == 0 or col == self.size-1
    
    def count_pieces(self, player: int) -> int:
        """Count pieces for a specific player."""
        return sum(row.count(player) for row in self.board)
