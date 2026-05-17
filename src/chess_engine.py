"""Chess engine with complete game logic and move validation."""

from enum import Enum
from typing import List, Tuple, Optional


class PieceType(Enum):
    """Chess piece types."""
    PAWN = 1
    ROOK = 2
    KNIGHT = 3
    BISHOP = 4
    QUEEN = 5
    KING = 6


class PieceColor(Enum):
    """Piece colors."""
    WHITE = 1
    BLACK = 2


class Piece:
    """Represents a chess piece."""
    
    def __init__(self, piece_type: PieceType, color: PieceColor):
        self.type = piece_type
        self.color = color
        self.has_moved = False
    
    def __repr__(self):
        color_str = 'W' if self.color == PieceColor.WHITE else 'B'
        type_map = {
            PieceType.PAWN: 'P',
            PieceType.ROOK: 'R',
            PieceType.KNIGHT: 'N',
            PieceType.BISHOP: 'B',
            PieceType.QUEEN: 'Q',
            PieceType.KING: 'K',
        }
        return f"{color_str}{type_map[self.type]}"


class ChessBoard:
    """Chess board with move validation and game state management."""
    
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.current_player = PieceColor.WHITE
        self.move_history = []
        self.flip_count = 0
        self.en_passant_target = None # Target square for en passant capture
        self.en_passant_vulnerable_pawn_row = None # Row of the pawn that can be captured
        self.en_passant_vulnerable_pawn_col = None # Col of the pawn that can be captured
        self._initialize_board()
    
    def _initialize_board(self):
        """Set up the initial chess board."""
        # Place pawns
        for col in range(8):
            self.board[1][col] = Piece(PieceType.PAWN, PieceColor.WHITE)
            self.board[6][col] = Piece(PieceType.PAWN, PieceColor.BLACK)
        
        # Place back row pieces
        back_row_setup = [
            PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP,
            PieceType.KING, PieceType.QUEEN, PieceType.BISHOP,
            PieceType.KNIGHT, PieceType.ROOK
        ]
        
        for col, piece_type in enumerate(back_row_setup):
            self.board[0][col] = Piece(piece_type, PieceColor.WHITE)
            self.board[7][col] = Piece(piece_type, PieceColor.BLACK)
    
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        """Get piece at position."""
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is on the board."""
        return 0 <= row < 8 and 0 <= col < 8
    
    def is_path_clear(self, from_row: int, from_col: int, to_row: int, to_col: int) -> bool:
        """Check if path between two squares is clear (for sliding pieces)."""
        row_dir = 0 if from_row == to_row else (1 if to_row > from_row else -1)
        col_dir = 0 if from_col == to_col else (1 if to_col > from_col else -1)
        
        current_row = from_row + row_dir
        current_col = from_col + col_dir
        
        while (current_row, current_col) != (to_row, to_col):
            if self.board[current_row][current_col] is not None:
                return False
            current_row += row_dir
            current_col += col_dir
        
        return True
    
    def get_valid_moves(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all valid moves for a piece at the given position."""
        piece = self.get_piece(row, col)
        if piece is None or piece.color != self.current_player:
            return []
        
        valid_moves = []
        
        if piece.type == PieceType.PAWN:
            valid_moves = self._get_pawn_moves(row, col, piece)
        elif piece.type == PieceType.ROOK:
            valid_moves = self._get_rook_moves(row, col, piece)
        elif piece.type == PieceType.KNIGHT:
            valid_moves = self._get_knight_moves(row, col, piece)
        elif piece.type == PieceType.BISHOP:
            valid_moves = self._get_bishop_moves(row, col, piece)
        elif piece.type == PieceType.QUEEN:
            valid_moves = self._get_queen_moves(row, col, piece)
        elif piece.type == PieceType.KING:
            valid_moves = self._get_king_moves(row, col, piece)
        
        # Filter out moves that leave the king in check
        final_valid_moves = []
        for move in valid_moves:
            to_row, to_col = move
            if self._is_king_safe_after_move(row, col, to_row, to_col, piece.color):
                final_valid_moves.append(move)
        
        return final_valid_moves
    
    def _get_pawn_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a pawn."""
        moves = []
        direction = -1 if piece.color == PieceColor.BLACK else 1 # Add this line back
        start_row = 1 if piece.color == PieceColor.WHITE else 6
        
        effective_direction = direction
        effective_start_row = start_row

        # Adjust direction and start_row based on board flips
        if self.flip_count % 2 != 0: # If the board has been flipped an odd number of times
            effective_direction *= -1 # Reverse pawn movement direction
            effective_start_row = 7 - start_row # Adjust start row for double move
        
        # Forward move
        new_row = row + effective_direction
        if self.is_valid_position(new_row, col) and self.board[new_row][col] is None:
            moves.append((new_row, col))
            
            # Double move from starting position
            if row == effective_start_row:
                new_row = row + 2 * effective_direction
                if self.is_valid_position(new_row, col) and self.board[new_row][col] is None:
                    moves.append((new_row, col))
        
        # Captures
        for new_col in [col - 1, col + 1]:
            new_row = row + effective_direction
            if self.is_valid_position(new_row, new_col):
                target = self.board[new_row][new_col]
                if target is not None and target.color != piece.color:
                    moves.append((new_row, new_col))
        
        # En passant
        # Capture vulnerable pawn by moving diagonally forward
        if (self.en_passant_vulnerable_pawn_row is not None and 
            self.en_passant_vulnerable_pawn_col is not None):
            v_row = self.en_passant_vulnerable_pawn_row
            v_col = self.en_passant_vulnerable_pawn_col
            # Check if vulnerable pawn is on same row (side by side)
            if row == v_row and abs(col - v_col) == 1:
                # Move diagonally forward to capture
                capture_row = row + effective_direction
                capture_col = v_col
                if self.is_valid_position(capture_row, capture_col):
                    moves.append((capture_row, capture_col))

        return moves
    
    def _get_rook_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a rook."""
        moves = []
        for direction in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            for distance in range(1, 8):
                new_row = row + direction[0] * distance
                new_col = col + direction[1] * distance
                
                if not self.is_valid_position(new_row, new_col):
                    break
                
                target = self.board[new_row][new_col]
                if target is None:
                    moves.append((new_row, new_col))
                else:
                    if target.color != piece.color:
                        moves.append((new_row, new_col))
                    break
        
        return moves
    
    def _get_knight_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a knight."""
        moves = []
        knight_moves = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2)
        ]
        
        for dr, dc in knight_moves:
            new_row, new_col = row + dr, col + dc
            if self.is_valid_position(new_row, new_col):
                target = self.board[new_row][new_col]
                if target is None or target.color != piece.color:
                    moves.append((new_row, new_col))
        
        return moves
    
    def _get_bishop_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a bishop."""
        moves = []
        for direction in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            for distance in range(1, 8):
                new_row = row + direction[0] * distance
                new_col = col + direction[1] * distance
                
                if not self.is_valid_position(new_row, new_col):
                    break
                
                target = self.board[new_row][new_col]
                if target is None:
                    moves.append((new_row, new_col))
                else:
                    if target.color != piece.color:
                        moves.append((new_row, new_col))
                    break
        
        return moves
    
    def _get_queen_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a queen."""
        return self._get_rook_moves(row, col, piece) + self._get_bishop_moves(row, col, piece)
    
    def _get_king_moves(self, row: int, col: int, piece: Piece) -> List[Tuple[int, int]]:
        """Get valid moves for a king."""
        moves = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                
                new_row, new_col = row + dr, col + dc
                if self.is_valid_position(new_row, new_col):
                    target = self.board[new_row][new_col]
                    if target is None or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        return moves
    
    def make_move(self, from_row: int, from_col: int, to_row: int, to_col: int) -> bool:
        """Execute a move on the board."""
        piece = self.get_piece(from_row, from_col)
        
        if piece is None or piece.color != self.current_player:
            return False
        
        valid_moves = self.get_valid_moves(from_row, from_col)
        if (to_row, to_col) not in valid_moves:
            return False
        
        # Record move
        self.move_history.append({
            'from': (from_row, from_col),
            'to': (to_row, to_col),
            'piece': piece,
            'captured': self.board[to_row][to_col]
        })
        
        # Execute move
        self.board[to_row][to_col] = piece
        self.board[from_row][from_col] = None
        piece.has_moved = True

        # Handle en passant capture
        if piece.type == PieceType.PAWN and self.en_passant_vulnerable_pawn_row is not None:
            v_row = self.en_passant_vulnerable_pawn_row
            v_col = self.en_passant_vulnerable_pawn_col
            # Calculate expected capture square
            direction = 1 if piece.color == PieceColor.WHITE else -1
            if self.flip_count % 2 != 0:
                direction *= -1
            capture_row = v_row + direction
            # Check if we moved to the en passant capture square
            if (to_row, to_col) == (capture_row, v_col):
                # Remove vulnerable pawn
                captured_pawn = self.board[v_row][v_col]
                self.board[v_row][v_col] = None
                self.move_history[-1]['captured'] = captured_pawn
        
        # Switch player
        self.current_player = PieceColor.BLACK if self.current_player == PieceColor.WHITE else PieceColor.WHITE
        
        # Reset en passant data
        self.en_passant_target = None
        self.en_passant_vulnerable_pawn_row = None
        self.en_passant_vulnerable_pawn_col = None

        # Check for pawn double move to set en passant target
        if piece.type == PieceType.PAWN and abs(from_row - to_row) == 2:
            # The target square is the one the pawn passed through
            en_passant_row = (from_row + to_row) // 2
            self.en_passant_target = (en_passant_row, to_col)
            # Also store the position of the pawn that just moved and is vulnerable
            self.en_passant_vulnerable_pawn_row = to_row
            self.en_passant_vulnerable_pawn_col = to_col
        
        return True
    
    def flip_board(self):
        """Flip the board 180 degrees."""
        self.board = [row[::-1] for row in self.board[::-1]]
        self.flip_count += 1
        
        # Flip vulnerable pawn position, but NOT target
        if self.en_passant_vulnerable_pawn_row is not None:
            self.en_passant_vulnerable_pawn_row = 7 - self.en_passant_vulnerable_pawn_row
            self.en_passant_vulnerable_pawn_col = 7 - self.en_passant_vulnerable_pawn_col
    
    def get_board_state(self) -> List[List[Optional[Piece]]]:
        """Get current board state."""
        return self.board
    
    def get_current_player(self) -> PieceColor:
        """Get the current player."""
        return self.current_player

    def check_promotion_needed(self, row: int, col: int) -> bool:
        """Check if pawn at position needs promotion (reached final rank)."""
        piece = self.get_piece(row, col)
        if not piece or piece.type != PieceType.PAWN:
            return False
        
        # Check if pawn reached the promotion rank
        if piece.color == PieceColor.WHITE:
            return (self.flip_count % 2 == 0 and row == 7) or (self.flip_count % 2 != 0 and row == 0)
        else:  # BLACK
            return (self.flip_count % 2 == 0 and row == 0) or (self.flip_count % 2 != 0 and row == 7)
    
    def promote_pawn(self, row: int, col: int, new_type: PieceType) -> bool:
        """Promote pawn at position to new piece type."""
        piece = self.get_piece(row, col)
        if not piece or piece.type != PieceType.PAWN:
            return False
        
        piece.type = new_type
        return True

    def _is_square_attacked(self, row: int, col: int, attacker_color: PieceColor) -> bool:
        """Check if the given square is attacked by any piece of attacker_color."""
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.color == attacker_color:
                    # Temporarily change current_player to attacker_color to get valid moves for attacking pieces
                    original_current_player = self.current_player
                    self.current_player = attacker_color
                    
                    # For pawn attacks, we need to check their capture moves specifically
                    if piece.type == PieceType.PAWN:
                        pawn_attack_moves = []
                        direction = -1 if piece.color == PieceColor.BLACK else 1
                        if self.flip_count % 2 != 0:
                            direction *= -1
                        
                        for attack_col_offset in [-1, 1]:
                            new_row = r + direction
                            new_col = c + attack_col_offset
                            if self.is_valid_position(new_row, new_col):
                                pawn_attack_moves.append((new_row, new_col))

                        if (row, col) in pawn_attack_moves:
                            self.current_player = original_current_player
                            return True
                    else:
                        # For other pieces, temporarily get valid moves (excluding king safety filter for efficiency)
                        # Note: This is a simplified check. A full check would involve a deeper clone and check.
                        # For now, we assume _get_..._moves functions give all possible moves without check filter.
                        temp_valid_moves = []
                        if piece.type == PieceType.ROOK:
                            temp_valid_moves = self._get_rook_moves(r, c, piece)
                        elif piece.type == PieceType.KNIGHT:
                            temp_valid_moves = self._get_knight_moves(r, c, piece)
                        elif piece.type == PieceType.BISHOP:
                            temp_valid_moves = self._get_bishop_moves(r, c, piece)
                        elif piece.type == PieceType.QUEEN:
                            temp_valid_moves = self._get_queen_moves(r, c, piece)
                        elif piece.type == PieceType.KING:
                            temp_valid_moves = self._get_king_moves(r, c, piece)

                        if (row, col) in temp_valid_moves:
                            self.current_player = original_current_player
                            return True
                    self.current_player = original_current_player
        return False

    def is_king_in_check(self, king_color: PieceColor) -> bool:
        """Check if the king of the given color is currently in check."""
        king_pos = None
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.type == PieceType.KING and piece.color == king_color:
                    king_pos = (r, c)
                    break
            if king_pos:
                break
        
        if not king_pos:
            return False # Should not happen in a valid game
        
        # Check if any opposing piece attacks the king's square
        opponent_color = PieceColor.WHITE if king_color == PieceColor.BLACK else PieceColor.BLACK
        return self._is_square_attacked(king_pos[0], king_pos[1], opponent_color)
    
    def count_valid_moves_for_color(self, color: PieceColor) -> int:
        """Count how many legal moves player has. Return number."""
        total = 0
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.color == color:
                    old_player = self.current_player
                    self.current_player = color
                    moves = self.get_valid_moves(r, c)
                    self.current_player = old_player
                    total = total + len(moves)
        return total
    
    def is_checkmate(self, color: PieceColor) -> bool:
        """Check if player in checkmate. In check AND no moves = checkmate."""
        in_check = self.is_king_in_check(color)
        has_moves = self.count_valid_moves_for_color(color) > 0
        return in_check and not has_moves

    def _is_king_safe_after_move(self, from_row, from_col, to_row, to_col, king_color) -> bool:
        """Helper to check if the king is safe after a hypothetical move."""
        # Create a deep copy of the board to simulate the move
        temp_board = [row[:] for row in self.board]
        temp_piece = temp_board[from_row][from_col]

        temp_board[to_row][to_col] = temp_piece
        temp_board[from_row][from_col] = None

        original_board = self.board
        original_flip_count = self.flip_count # Store original flip_count
        self.board = temp_board # Temporarily set the board to the simulated board
        
        # We need to temporarily set flip_count for pawn move calculation during check
        # This assumes _is_square_attacked relies on the current board state and flip_count
        # If the check is on the *current* player's king, then the flip_count should be the current one.
        # If the check is on the *opponent's* king, then the flip_count would be after their turn.
        # For this purpose, we are checking if *our* king is in check *after* our move, so current flip_count is used.

        king_safe = not self.is_king_in_check(king_color)

        self.board = original_board # Revert board
        self.flip_count = original_flip_count # Revert flip_count
        return king_safe
