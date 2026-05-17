"""PyQt5 GUI for two-player chess with board flipping."""

import sys
import os
from typing import Optional, Tuple
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QGridLayout, QMessageBox, QDialog
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QColor, QFont, QIcon, QPixmap, QPainter, QBrush, QPen

from chess_engine import ChessBoard, PieceColor, PieceType, Piece


class PromotionDialog(QDialog):
    """Dialog for selecting pawn promotion piece."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_piece = None
        self.setWindowTitle("Pawn Promotion")
        self.setModal(True)
        self.init_ui()
    
    def init_ui(self):
        """Initialize the promotion dialog UI."""
        layout = QVBoxLayout()
        
        label = QLabel("Select promotion piece:")
        label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(label)
        
        buttons_layout = QHBoxLayout()
        
        pieces = [
            (PieceType.QUEEN, '♛'),
            (PieceType.ROOK, '♜'),
            (PieceType.BISHOP, '♝'),
            (PieceType.KNIGHT, '♞'),
        ]
        
        for piece_type, symbol in pieces:
            btn = QPushButton(symbol)
            btn.setFont(QFont("Arial", 24))
            btn.setFixedSize(80, 80)
            btn.clicked.connect(lambda checked, pt=piece_type: self.select_piece(pt))
            buttons_layout.addWidget(btn)
        
        layout.addLayout(buttons_layout)
        self.setLayout(layout)
    
    def select_piece(self, piece_type: PieceType):
        """Handle piece selection."""
        self.selected_piece = piece_type
        self.accept()
    
    def get_selected_piece(self) -> Optional[PieceType]:
        """Get the selected piece type."""
        return self.selected_piece


class ChessBoardWidget(QWidget):
    """Custom widget for rendering the chess board."""
    
    square_clicked = pyqtSignal(int, int)
    
    SQUARE_SIZE = 60
    BOARD_SIZE = 8 * SQUARE_SIZE
    
    LIGHT_SQUARE = QColor(240, 217, 181)
    DARK_SQUARE = QColor(181, 136, 99)
    HIGHLIGHT_COLOR = QColor(186, 202, 43)
    
    PIECE_SYMBOLS = {
        PieceType.PAWN: '♟',
        PieceType.ROOK: '♜',
        PieceType.KNIGHT: '♞',
        PieceType.BISHOP: '♝',
        PieceType.QUEEN: '♛',
        PieceType.KING: '♚',
    }
    
    def __init__(self, chess_board: ChessBoard):
        super().__init__()
        self.chess_board = chess_board
        self.selected_square = None
        self.valid_moves = []
        self.setFixedSize(self.BOARD_SIZE, self.BOARD_SIZE)
    
    def paintEvent(self, event):
        """Paint the chess board."""
        painter = QPainter(self)
        
        # Draw squares
        for row in range(8):
            for col in range(8):
                x = col * self.SQUARE_SIZE
                y = row * self.SQUARE_SIZE
                
                # Determine square color
                if (row + col) % 2 == 0:
                    color = self.LIGHT_SQUARE
                else:
                    color = self.DARK_SQUARE
                
                # Highlight selected square and valid moves
                if (row, col) == self.selected_square:
                    color = self.HIGHLIGHT_COLOR
                elif (row, col) in self.valid_moves:
                    color = QColor(200, 220, 100)
                
                painter.fillRect(x, y, self.SQUARE_SIZE, self.SQUARE_SIZE, color)
                painter.drawRect(x, y, self.SQUARE_SIZE, self.SQUARE_SIZE)
                
                # Draw piece
                piece = self.chess_board.get_piece(row, col)
                if piece:
                    self._draw_piece(painter, piece, x, y)
    
    def _draw_piece(self, painter: QPainter, piece: Piece, x: int, y: int):
        """Draw a chess piece at the given position."""
        symbol = self.PIECE_SYMBOLS.get(piece.type, '?')
        color = Qt.white if piece.color == PieceColor.WHITE else Qt.black
        
        font = QFont("Arial", 32, QFont.Bold)
        painter.setFont(font)
        painter.setPen(color)
        
        painter.drawText(
            x, y, self.SQUARE_SIZE, self.SQUARE_SIZE,
            Qt.AlignCenter | Qt.AlignVCenter, symbol
        )
    
    def mousePressEvent(self, event):
        """Handle mouse clicks on the board."""
        x = event.x() // self.SQUARE_SIZE
        y = event.y() // self.SQUARE_SIZE
        
        if 0 <= x < 8 and 0 <= y < 8:
            self.square_clicked.emit(y, x)
    
    def update_display(self):
        """Update the board display."""
        self.update()
    
    def set_selected_square(self, row: Optional[int], col: Optional[int]):
        """Set the selected square."""
        self.selected_square = (row, col) if row is not None else None
    
    def set_valid_moves(self, moves: list):
        """Set the valid moves to highlight."""
        self.valid_moves = moves


class ChessWindow(QMainWindow):
    """Main chess application window."""
    
    def __init__(self):
        super().__init__()
        self.chess_board = ChessBoard()
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.game_message = None
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Two-Player Chess")
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Outer vertical layout for message + game
        outer_layout = QVBoxLayout()
        central_widget.setLayout(outer_layout)
        
        # Message label (big text at top)
        self.message_label = QLabel("")
        self.message_label.setFont(QFont("Arial", 28, QFont.Bold))
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setStyleSheet("color: yellow; background-color: #1a1a1a; padding: 20px;")
        self.message_label.setFixedHeight(80)
        self.message_label.setVisible(False)
        outer_layout.addWidget(self.message_label)
        
        # Main layout (board + side panel)
        main_layout = QHBoxLayout()
        outer_layout.addLayout(main_layout)
        
        # Board widget
        self.board_widget = ChessBoardWidget(self.chess_board)
        self.board_widget.square_clicked.connect(self.on_square_clicked)
        main_layout.addWidget(self.board_widget)
        
        # Side panel
        side_layout = QVBoxLayout()
        main_layout.addLayout(side_layout)
        
        # Current player label
        self.player_label = QLabel("White's Turn")
        self.player_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.player_label.setAlignment(Qt.AlignCenter)
        side_layout.addWidget(self.player_label)
        
        # Flip board button
        self.flip_button = QPushButton("Flip Board")
        self.flip_button.setFont(QFont("Arial", 12))
        self.flip_button.clicked.connect(self.flip_board_manual)
        side_layout.addWidget(self.flip_button)
        
        # Move history
        self.history_label = QLabel("Move History:")
        self.history_label.setFont(QFont("Arial", 12, QFont.Bold))
        side_layout.addWidget(self.history_label)
        
        self.moves_text = QLabel("")
        self.moves_text.setFont(QFont("Courier", 10))
        self.moves_text.setAlignment(Qt.AlignTop)
        self.moves_text.setWordWrap(True)
        side_layout.addWidget(self.moves_text)
        
        # Reset button
        self.reset_button = QPushButton("New Game")
        self.reset_button.setFont(QFont("Arial", 12))
        self.reset_button.clicked.connect(self.reset_game)
        side_layout.addWidget(self.reset_button)
        
        side_layout.addStretch()
        
        # Status bar
        self.statusBar().showMessage("Select a piece to move")
        
        self.setGeometry(100, 100, 900, 550)
        self.show()
    
    def on_square_clicked(self, row: int, col: int):
        """Handle square click."""
        if self.game_over:
            return
        
        piece = self.chess_board.get_piece(row, col)
        
        # If clicking on a valid move
        if self.selected_piece and (row, col) in self.valid_moves:
            if self.make_move(self.selected_piece[0], self.selected_piece[1], row, col):
                self.selected_piece = None
                self.valid_moves = []
                self.board_widget.set_selected_square(None, None)
                self.board_widget.set_valid_moves([])
                self.update_display()
                return
        
        # If clicking on own piece
        if piece and piece.color == self.chess_board.current_player:
            self.selected_piece = (row, col)
            self.valid_moves = self.chess_board.get_valid_moves(row, col)
            self.board_widget.set_selected_square(row, col)
            self.board_widget.set_valid_moves(self.valid_moves)
            self.statusBar().showMessage(f"Selected piece at ({chr(97+col)}{8-row})")
            self.board_widget.update_display()
        else:
            self.selected_piece = None
            self.valid_moves = []
            self.board_widget.set_selected_square(None, None)
            self.board_widget.set_valid_moves([])
            self.statusBar().showMessage("Select a piece to move")
            self.board_widget.update_display()
    
    def make_move(self, from_row: int, from_col: int, to_row: int, to_col: int) -> bool:
        """Make a move and handle board flipping."""
        if self.chess_board.make_move(from_row, from_col, to_row, to_col):
            # Check if pawn promotion is needed BEFORE flipping
            piece = self.chess_board.get_piece(to_row, to_col)
            promotion_piece = None
            if piece and piece.type == PieceType.PAWN and self.chess_board.check_promotion_needed(to_row, to_col):
                dialog = PromotionDialog(self)
                if dialog.exec_() == QDialog.Accepted:
                    promotion_piece = dialog.get_selected_piece()
                    if promotion_piece:
                        self.chess_board.promote_pawn(to_row, to_col, promotion_piece)
            
            # Flip the board after move (and after promotion)
            self.chess_board.flip_board()
            
            # Check if opponent in checkmate. After move, current_player switched, so current player is opponent
            if self.chess_board.is_checkmate(self.chess_board.get_current_player()):
                winner = "White" if self.chess_board.get_current_player() == PieceColor.BLACK else "Black"
                self.game_message = f"CHECKMATE! {winner} WINS!"
                self.message_label.setText(self.game_message)
                self.message_label.setVisible(True)
                self.game_over = True
            
            self.update_display()
            return True
        else:
            self.statusBar().showMessage("Invalid move!")
            return False
    
    def flip_board_manual(self):
        """Manually flip the board (called by button)."""
        self.chess_board.flip_board()
        self.selected_piece = None
        self.valid_moves = []
        self.board_widget.set_selected_square(None, None)
        self.board_widget.set_valid_moves([])
        self.update_display()
        self.statusBar().showMessage("Board flipped manually")
    
    def update_display(self):
        """Update all display elements."""
        self.board_widget.update_display()
        
        # Update player label
        current_player = self.chess_board.get_current_player()
        color_name = "White" if current_player == PieceColor.WHITE else "Black"
        self.player_label.setText(f"{color_name}'s Turn")
        
        # Update move history
        move_count = len(self.chess_board.move_history)
        history_text = f"Moves: {move_count}\n"
        for i, move in enumerate(self.chess_board.move_history[-5:], 1):
            from_pos = move['from']
            to_pos = move['to']
            from_notation = f"{chr(97+from_pos[1])}{8-from_pos[0]}"
            to_notation = f"{chr(97+to_pos[1])}{8-to_pos[0]}"
            history_text += f"{move_count-5+i}. {move['piece']} {from_notation}→{to_notation}\n"
        
        self.moves_text.setText(history_text)
    
    def reset_game(self):
        """Reset the game."""
        reply = QMessageBox.question(
            self, "New Game",
            "Are you sure you want to start a new game?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.chess_board = ChessBoard()
            self.board_widget.chess_board = self.chess_board
            self.selected_piece = None
            self.valid_moves = []
            self.game_over = False
            self.game_message = None
            self.message_label.setText("")
            self.message_label.setVisible(False)
            self.board_widget.set_selected_square(None, None)
            self.board_widget.set_valid_moves([])
            self.update_display()
            self.statusBar().showMessage("New game started")


def main():
    """Run the chess application."""
    app = QApplication(sys.argv)
    window = ChessWindow()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
