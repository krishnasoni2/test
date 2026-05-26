from flask import Flask, render_template, jsonify, request, session

app = Flask(__name__)
app.secret_key = 'tictactoe_5x5_secret_key'

BOARD_SIZE = 5
WIN_LENGTH = 4  # 4 in a row to win on a 5x5 board


def create_board():
    return [['' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def check_winner(board, player):
    """
    Check if the given player has won.
    Returns list of winning cell coordinates if won, else None.
    """
    # Check rows
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE - WIN_LENGTH + 1):
            if all(board[row][col + k] == player for k in range(WIN_LENGTH)):
                return [(row, col + k) for k in range(WIN_LENGTH)]

    # Check columns
    for col in range(BOARD_SIZE):
        for row in range(BOARD_SIZE - WIN_LENGTH + 1):
            if all(board[row + k][col] == player for k in range(WIN_LENGTH)):
                return [(row + k, col) for k in range(WIN_LENGTH)]

    # Check diagonal (top-left to bottom-right)
    for row in range(BOARD_SIZE - WIN_LENGTH + 1):
        for col in range(BOARD_SIZE - WIN_LENGTH + 1):
            if all(board[row + k][col + k] == player for k in range(WIN_LENGTH)):
                return [(row + k, col + k) for k in range(WIN_LENGTH)]

    # Check diagonal (top-right to bottom-left)
    for row in range(BOARD_SIZE - WIN_LENGTH + 1):
        for col in range(WIN_LENGTH - 1, BOARD_SIZE):
            if all(board[row + k][col - k] == player for k in range(WIN_LENGTH)):
                return [(row + k, col - k) for k in range(WIN_LENGTH)]

    return None


def check_draw(board):
    """Return True if all cells are filled (draw condition)."""
    return all(board[row][col] != '' for row in range(BOARD_SIZE)
               for col in range(BOARD_SIZE))


@app.route('/')
def index():
    if 'scores' not in session:
        session['scores'] = {'X': 0, 'O': 0}
    session['board'] = create_board()
    session['current_player'] = 'X'
    session['game_over'] = False
    return render_template('index.html',
                           scores=session['scores'],
                           board_size=BOARD_SIZE,
                           win_length=WIN_LENGTH)


@app.route('/move', methods=['POST'])
def make_move():
    data = request.get_json()
    row = data.get('row')
    col = data.get('col')

    board = session.get('board', create_board())
    current_player = session.get('current_player', 'X')
    game_over = session.get('game_over', False)
    scores = session.get('scores', {'X': 0, 'O': 0})

    # Validate the move
    if (game_over or row is None or col is None
            or not (0 <= row < BOARD_SIZE) or not (0 <= col < BOARD_SIZE)
            or board[row][col] != ''):
        return jsonify({'success': False, 'error': 'Invalid move'})

    # Apply the move
    board[row][col] = current_player

    # Check for a winner
    win_cells = check_winner(board, current_player)
    if win_cells:
        scores[current_player] += 1
        session['game_over'] = True
        session['scores'] = scores
        session['board'] = board
        return jsonify({
            'success': True,
            'board': board,
            'winner': current_player,
            'win_cells': win_cells,
            'scores': scores,
            'game_over': True,
            'draw': False,
            'current_player': current_player
        })

    # Check for draw
    if check_draw(board):
        session['game_over'] = True
        session['board'] = board
        return jsonify({
            'success': True,
            'board': board,
            'winner': None,
            'win_cells': [],
            'scores': scores,
            'game_over': True,
            'draw': True,
            'current_player': current_player
        })

    # Switch player
    next_player = 'O' if current_player == 'X' else 'X'
    session['current_player'] = next_player
    session['board'] = board

    return jsonify({
        'success': True,
        'board': board,
        'winner': None,
        'win_cells': [],
        'scores': scores,
        'game_over': False,
        'draw': False,
        'current_player': next_player
    })


@app.route('/reset', methods=['POST'])
def reset_game():
    """Reset the board but keep scores."""
    scores = session.get('scores', {'X': 0, 'O': 0})
    session['board'] = create_board()
    session['current_player'] = 'X'
    session['game_over'] = False
    session['scores'] = scores
    return jsonify({'success': True, 'scores': scores})


@app.route('/reset_scores', methods=['POST'])
def reset_scores():
    """Reset the board and scores."""
    session['board'] = create_board()
    session['current_player'] = 'X'
    session['game_over'] = False
    session['scores'] = {'X': 0, 'O': 0}
    return jsonify({'success': True, 'scores': {'X': 0, 'O': 0}})


@app.route('/state', methods=['GET'])
def get_state():
    """Return the current game state."""
    return jsonify({
        'board': session.get('board', create_board()),
        'current_player': session.get('current_player', 'X'),
        'game_over': session.get('game_over', False),
        'scores': session.get('scores', {'X': 0, 'O': 0})
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
