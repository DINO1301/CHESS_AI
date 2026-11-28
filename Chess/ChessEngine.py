'''
this  class is responsible for storing all the information about the current state of a chess gam. it will alse be responsible
for determining the valid moves at the current state. it will also keep a move log
'''
class GameState():
    def __init__(self):
        # bảng là một list 2 chiều 8x8. Mỗi phần tử gồm 2 thành phần
        # thành phần thứ nhất đại diện cho màu của quân cờ, "b","w"
        # thành phân thứ hai đại diện cho loại quân cờ
        # "--" đại diện cho vị trí trống trên bàn cờ
        self.board = [
            ["bR","bN","bB","bQ","bK","bB","bN","bR"],
            ["bp","bp","bp","bp","bp","bp","bp","bp"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["--","--","--","--","--","--","--","--"],
            ["wp","wp","wp","wp","wp","wp","wp","wp"],
            ["wR","wN","wB","wQ","wK","wB","wN","wR"],
        ]
        self.moveFunctions = {'p':self.getPawnMoves, 'R': self.getRookMoves, 'N':self.getKnightMoves,
                              'B':self.getBishopMoves,'Q':self.getQueenMoves, 'K': self.getKingMoves}

        # đến lượt đi của bên nào
        self.whiteToMove = True

        # tạo một danh sách ghi lại lịch sử của các nước đi
        self.moveLog = []

        # lấy toạ độ của vua để kiểm tra vua có an toàn sau mỗi nước đi không
        # cũng là để lấy toạ độ cho việc nhập thành sau này
        self.whiteKingLocation = (7,4)
        self.blackKingLocation = (0,4)

        # kiểm tra chiếu tướng
        self.checkMate = False

        # kiểm tra hết cờ
        self.staleMate = False

        # toạ độ của ô có thể thực hiện bắt tốt qua đường
        self.enpassantPossilbe = () # mới bắt đầu trận đấu ko có ô nào thoả mãn nên để là rỗng
        self.enpassantPossilbeLog = [self.enpassantPossilbe]
        # khởi tạo 1 trạng thái có thể nhập thành không của bàn cơ hiện tại
        self.currentCastlingRight = CastleRight(True, True, True, True) # khi mới bắt đầu, có 4 trường hợp có thể nhập thành được

        # ghi lại lịch sử các trạng thái có thể nhập thành để phục vụ việc undo
        self.castleRightLog = [CastleRight(self.currentCastlingRight.wks,self.currentCastlingRight.bks,
                                           self.currentCastlingRight.wqs,self.currentCastlingRight.bqs)]

        # luật hòa: đồng hồ 50 nước và lịch sử thế cờ (phục vụ lặp lại 3 lần)
        self.halfmoveClock = 0
        self.halfmoveClockLog = [0]
        self.positionLog = [self._positionKey()]
        self.drawByFiftyMove = False
        self.drawByRepetition = False
        self.drawByMaterial = False

    def makeMove(self, move):
        self.board[move.startRow][move.startCol] = "--"
        self.board[move.endRow][move.endCol] = move.pieceMoved
        self.moveLog.append(move)
        self.whiteToMove = not self.whiteToMove

        # cập nhập lại toạ độ của vua nếu vua di chuyểu
        if move.pieceMoved == 'wK':
            self.whiteKingLocation = (move.endRow, move.endCol)
        elif move.pieceMoved == 'bK':
            self.blackKingLocation = (move.endRow, move.endCol) 

        # nếu nước đi đó là nước thăng tốt
        if move.isPawnPromotion:
            promo = getattr(move, "promotionChoice", "Q") or "Q"
            if promo not in ("Q", "R", "B", "N"):
                promo = "Q"
            self.board[move.endRow][move.endCol] = move.pieceMoved[0] + promo
        
        # nếu nước đi đó là một nước đi qua đường
        if move.isEnpassantMove:
            self.board[move.startRow][move.endCol] = '--'


        # update biến enpassantPossible()
        if move.pieceMoved[1] == 'p' and abs(move.startRow-move.endRow) == 2:
            self.enpassantPossilbe = ((move.startRow + move.endRow)//2, move.startCol)
        else:
            # nếu thực hiện nước đi khác sau đó, nước đi bắt tốt qua đường sẽ không còn
            self.enpassantPossilbe = ()
        self.enpassantPossilbeLog.append(self.enpassantPossilbe)

        # nếu nước đi đó là nước nhập thành
        if move.isCastleMove:
            if move.endCol - move.startCol == 2: # nhập thành ở hướng bên phải vua
                self.board[move.endRow][move.endCol-1] = self.board[move.endRow][move.endCol + 1] # di chuyển quân xe
                self.board[move.endRow][move.endCol+1] = '--' # xoá con xe cũ
            else: # nhập thành ở hướng bên trái vua
                self.board[move.endRow][move.endCol+1] = self.board[move.endRow][move.endCol - 2] # di chuyển quân xe
                self.board[move.endRow][move.endCol-2] = '--' # xoá con xe cũ

        # cập nhập quyền nhập thành - khi nước đi là nước đi của xe hoặc của vua
        self.updateCastleRight(move)
        self.castleRightLog.append(CastleRight(self.currentCastlingRight.wks,self.currentCastlingRight.bks,
                                           self.currentCastlingRight.wqs,self.currentCastlingRight.bqs))

        # cập nhật luật hòa: đồng hồ 50 nước + lịch sử thế cờ
        if move.pieceMoved[1] == 'p' or move.pieceCaptured != '--':
            self.halfmoveClock = 0
        else:
            self.halfmoveClock += 1
        self.halfmoveClockLog.append(self.halfmoveClock)
        self.positionLog.append(self._positionKey())


    """
    hoàn tác lại nước đi
    """
    def undoMove(self):
        if len(self.moveLog) != 0:
            move = self.moveLog.pop()
            self.board[move.startRow][move.startCol] = move.pieceMoved
            self.board[move.endRow][move.endCol] = move.pieceCaptured
            self.whiteToMove = not self.whiteToMove

            # cập nhập lại vị trí của vua khi mà undo lại nước đi
            if move.pieceMoved == 'wK':
                self.whiteKingLocation = (move.startRow, move.startCol)
            elif move.pieceMoved == 'bK':
                self.blackKingLocation = (move.startRow, move.startCol)

            # undo một nước enpassant
    
            if move.isEnpassantMove:
                self.board[move.endRow][move.endCol] = '--'
                self.board[move.startRow][move.endCol] = move.pieceCaptured
            
            self.enpassantPossilbeLog.pop()
            self.enpassantPossilbe = self.enpassantPossilbeLog[-1]

            # undo lại trạng thái nhập thành
            self.castleRightLog.pop() # xoá trạng thái hiện tại do chúng ta undo
            self.currentCastlingRight = self.castleRightLog[-1]   # đặt trạng thái nhập thành hiện tại là biến cuối cùng trong danh sách các trạng thái nhập thành

            # undo lại nước đi nhập thành
            if move.isCastleMove:
                if move.endCol - move.startCol == 2: # nhập thành ở hướng bên phải vua
                    self.board[move.endRow][move.endCol+1] = self.board[move.endRow][move.endCol - 1] # di chuyển quân xe
                    self.board[move.endRow][move.endCol-1] = '--' # xoá con xe cũ
                else: # nhập thành ở hướng bên trái vua
                    self.board[move.endRow][move.endCol-2] = self.board[move.endRow][move.endCol +1] # di chuyển quân xe
                    self.board[move.endRow][move.endCol+1] = '--' # xoá con xe cũ
            
            # hoàn tác luật hòa
            self.halfmoveClockLog.pop()
            self.halfmoveClock = self.halfmoveClockLog[-1]
            if len(self.positionLog) > 1:
                self.positionLog.pop()
            self.drawByFiftyMove = False
            self.drawByRepetition = False
            self.drawByMaterial = False

            self.checkMate = False
            self.staleMate = False

     # cập nhập quyền nhập thành - khi nước đi là nước đi của xe hoặc của vua        
    def updateCastleRight(self,move):
        # kiểm tra xem quân cờ di chuyển có phải là quân xe hay quân vua hay không
        if move.pieceMoved =='wK':
            self.currentCastlingRight.wks = False
            self.currentCastlingRight.wqs = False
        elif move.pieceMoved =='bK':
            self.currentCastlingRight.bks = False
            self.currentCastlingRight.bqs = False
        elif move.pieceMoved == 'wR':
            if move.startRow == 7:
                if move.startCol == 0:
                    self.currentCastlingRight.wqs = False
                elif move.startCol == 7:
                    self.currentCastlingRight.wks = False
        elif move.pieceMoved == 'bR':
            if move.startRow == 0:
                if move.startCol == 0:
                    self.currentCastlingRight.bqs = False
                elif move.startCol == 7:
                    self.currentCastlingRight.bks = False

        # nếu quân bị bắt là quân xe
        if move.pieceCaptured == 'wR':
            if move.endRow == 7:
                if move.endCol == 0:
                    self.currentCastlingRight.wqs = False
                elif move.endCol == 7:
                    self.currentCastlingRight.wks = False
        elif move.pieceCaptured == 'bR':
            if move.endRow == 0:
                if move.endCol == 0:
                    self.currentCastlingRight.bqs = False
                elif move.endCol == 7:
                    self.currentCastlingRight.bks = False


    """
    các nước đi cần phải xem xét có ảnh hưởng đến vua không
    """
    def getValidMoves(self):
        tempEnpassant = self.enpassantPossilbe
        tempCastleRight = CastleRight(self.currentCastlingRight.wks,self.currentCastlingRight.bks,
                                           self.currentCastlingRight.wqs,self.currentCastlingRight.bqs)
        # thuật toán để tìm các nước đi hợp lệ
        # 1) tạo ra tất cả các nước đi hợp lệ bất kể có ảnh hưởng đến vua hay không
        moves = self.getAllPossibleMoves()

        # tạo riêng các nước nhập thành để tránh bị đệ quy vô hạn
        if self.whiteToMove:
            self.getCastleMove(self.whiteKingLocation[0], self.whiteKingLocation[1], moves)
        else:
            self.getCastleMove(self.blackKingLocation[0], self.blackKingLocation[1], moves)

        # 2) với mỗi nước đi, thực hiện chúng
        for i in range(len(moves)-1,-1,-1): # thực hiện một vòng for duyệt từ phần tử cuối đến phần tử đầu 
            self.makeMove(moves[i])
        # 3) với mỗi nước đi được thực hiện, tạo ra tất cả các nước đi của đối thủ
        # 4) với mỗi nước đi của đối thủ, kiểm tra xem họ có thể tấn công được vua của mình không
            # sau khi gọi đến phương thức makeMove, lượt đi sẽ được đổi cho đối thủ
            # vậy nên để có thể kiểm tra được các nước đi của đối thủ, ta cần đổi lại lượt chơi 1 lần nữa
            self.whiteToMove = not self.whiteToMove 
            if self.inCheck():
                # 5) nếu có, nước đi trc đó là nước đi không hợp lệ
                moves.remove(moves[i])
            self.whiteToMove = not self.whiteToMove
            self.undoMove()

        if len(moves) == 0:
            if self.inCheck():
                self.checkMate = True
            else:
                self.staleMate = True
        

        self.enpassantPossilbe = tempEnpassant
        self.currentCastlingRight = tempCastleRight

        # luật hòa: 50 nước, lặp lại thế cờ 3 lần, không đủ quân chiếu bí
        self.drawByFiftyMove = self.halfmoveClock >= 100
        self.drawByRepetition = self.positionLog.count(self._positionKey()) >= 3
        self.drawByMaterial = self._insufficientMaterial()

        # gán hậu tố "+"/"#" cho nước đi vừa thực hiện (phục vụ hiển thị log)
        if self.moveLog:
            lastMove = self.moveLog[-1]
            if self.checkMate:
                lastMove.notationSuffix = "#"
            elif self.inCheck():
                lastMove.notationSuffix = "+"
            else:
                lastMove.notationSuffix = ""

        return moves
    
    # hàm này kiểm tra xem vua của người chơi có đang bị chiếu không
    def inCheck(self):
        if self.whiteToMove:
            # nếu đang là lượt của quân trắng, kiểm tra xem sau lượt đi dó quân vua có thể bị tấn công không
            return self.squareUnderAttack(self.whiteKingLocation[0], self.whiteKingLocation[1])
        else:
            return self.squareUnderAttack(self.blackKingLocation[0], self.blackKingLocation[1])

    # hàm này để kiểm tra  xem đổi thủ có thể tấn công ô vuông có toạ độ (r, c) không
    # kiểm tra trực tiếp từ ô cần xét thay vì sinh toàn bộ nước đi của đối thủ
    def squareUnderAttack(self, r, c):
        board = self.board
        if self.whiteToMove:
            enemy = 'b'  # đối thủ của trắng
            pawnRow = r - 1  # tốt đen tấn công lên từ phía trên (R-1, C±1)
        else:
            enemy = 'w'
            pawnRow = r + 1  # tốt trắng tấn công xuống từ phía dưới (R+1, C±1)

        # tốt
        if 0 <= pawnRow < 8:
            enemyPawn = enemy + 'p'
            if c - 1 >= 0 and board[pawnRow][c - 1] == enemyPawn:
                return True
            if c + 1 <= 7 and board[pawnRow][c + 1] == enemyPawn:
                return True

        # mã
        enemyKnight = enemy + 'N'
        for dr, dc in ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
                       (1, -2), (1, 2), (2, -1), (2, 1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < 8 and 0 <= cc < 8 and board[rr][cc] == enemyKnight:
                return True

        # vua
        enemyKing = enemy + 'K'
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if 0 <= rr < 8 and 0 <= cc < 8 and board[rr][cc] == enemyKing:
                    return True

        # xe / hậu theo hàng và cột
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            rr, cc = r + dr, c + dc
            while 0 <= rr < 8 and 0 <= cc < 8:
                piece = board[rr][cc]
                if piece != '--':
                    if piece[0] == enemy and (piece[1] == 'R' or piece[1] == 'Q'):
                        return True
                    break
                rr += dr
                cc += dc

        # tượng / hậu theo đường chéo
        for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            rr, cc = r + dr, c + dc
            while 0 <= rr < 8 and 0 <= cc < 8:
                piece = board[rr][cc]
                if piece != '--':
                    if piece[0] == enemy and (piece[1] == 'B' or piece[1] == 'Q'):
                        return True
                    break
                rr += dr
                cc += dc

        return False


    # ---- các hàm hỗ trợ luật hòa ----
    def _positionKey(self):
        # khoá nhận dạng thế cờ: bàn cờ + bên đi + quyền nhập thành + ô en passant
        cr = self.currentCastlingRight
        return (
            tuple(tuple(row) for row in self.board),
            self.whiteToMove,
            (cr.wks, cr.bks, cr.wqs, cr.bqs),
            self.enpassantPossilbe,
        )

    def _insufficientMaterial(self):
        # True nếu không bên nào đủ quân để chiếu bí (K vs K, K+1 quân nhẹ vs K,
        # hoặc K+Tượng vs K+Tượng cùng màu ô)
        minors = {'w': [], 'b': []}
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece == '--' or piece[1] == 'K':
                    continue
                if piece[1] in ('p', 'R', 'Q'):
                    return False
                minors[piece[0]].append((piece[1], (r + c) % 2))
        w, b = minors['w'], minors['b']
        if len(w) + len(b) <= 1:
            return True
        if (len(w) == 1 and len(b) == 1 and w[0][0] == 'B' and b[0][0] == 'B'
                and w[0][1] == b[0][1]):
            return True
        return False

    def getDrawReason(self):
        # trả về lý do hòa hoặc None
        if self.drawByFiftyMove:
            return "50-move rule"
        if self.drawByRepetition:
            return "threefold repetition"
        if self.drawByMaterial:
            return "insufficient material"
        return None

    """
    các nước đi không cần xem xét
    """
    def getAllPossibleMoves(self):
        moves = []
        for r in range(len(self.board)):
            for c in range(len(self.board[r])):
                turn = self.board[r][c][0]
                if (turn == 'w' and self.whiteToMove) or (turn == 'b' and not self.whiteToMove):
                    piece = self.board[r][c][1]
                    self.moveFunctions[piece](r,c, moves)
        return moves

    def getPawnMoves(self, r,c, moves):
        if self.whiteToMove:
            if self.board[r-1][c] == "--":
                moves.append(Move((r,c),(r-1,c),self.board))
                if r==6 and self.board[r-2][c] == "--":
                    moves.append(Move((r,c),(r-2,c),self.board))
            if c-1>=0:
                if self.board[r-1][c-1][0] == 'b': # có quân của kẻ thù để bắt ở bên trái
                    moves.append(Move((r,c),(r-1,c-1),self.board))
                elif (r-1,c-1) == self.enpassantPossilbe:
                    moves.append(Move((r,c),(r-1,c-1),self.board, isEnpassantMove=True))
            
            if c+1 <= 7:
                if self.board[r-1][c+1][0] =='b': # có quân của kẻ thủ để bắt ở bên phải
                    moves.append(Move((r,c),(r-1,c+1),self.board))
                elif (r-1,c+1) == self.enpassantPossilbe:
                    moves.append(Move((r,c),(r-1,c+1),self.board, isEnpassantMove=True)) 

        else:
            if self.board[r+1][c] == "--":
                moves.append(Move((r,c),(r+1,c),self.board))
                if r==1 and self.board[r+2][c] == "--":
                    moves.append(Move((r,c),(r+2,c),self.board))
            if c-1>=0:
                if self.board[r+1][c-1][0] == 'w': # có quân của kẻ thù để bắt ở bên trái
                    moves.append(Move((r,c),(r+1,c-1),self.board))
                elif (r+1,c-1) == self.enpassantPossilbe:
                    moves.append(Move((r,c),(r+1,c-1),self.board, isEnpassantMove=True))
            
            if c+1 <=7:
                if self.board[r+1][c+1][0] =='w': # có quân của kẻ thủ để bắt ở bên phải
                    moves.append(Move((r,c),(r+1,c+1),self.board))
                elif (r+1,c+1) == self.enpassantPossilbe:
                    moves.append(Move((r,c),(r+1,c+1),self.board, isEnpassantMove=True))

    def getRookMoves(self, r,c, moves):
        directions = ((-1,0), (0,-1), (1,0), (0,1)) #up, left, down, right
        enemyColor = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1,8):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if 0<= endRow < 8 and 0<= endCol < 8:
                    endPiece = self.board[endRow][endCol]
                    if endPiece == '--':
                        moves.append(Move((r,c), (endRow,endCol), self.board))
                    elif endPiece[0] == enemyColor:
                        moves.append(Move((r,c), (endRow,endCol), self.board))
                        break
                    else:
                        break
                else:
                    break


    def getKnightMoves(self, r,c, moves):
        directions = ((-2, -1), (-2, 1), (-1, 2), (1, 2), (2, -1), (2, 1), (-1, -2),
                        (1, -2))
        allyColor = 'w' if self.whiteToMove else 'b'
        for i in directions:
            endRow = r + i[0]
            endCol = c + i[1]
            if 0<= endRow < 8 and 0<= endCol <8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    moves.append(Move((r,c), (endRow,endCol), self.board))

    def getBishopMoves(self, r, c, moves):
        directions = ((-1,-1), (-1,1),(1,1),(1,-1))
        enemyColor = 'b' if self.whiteToMove else 'w'
        for d in directions:
            for i in range(1,8):
                endRow = r + d[0] * i
                endCol = c + d[1] * i
                if 0 <= endRow <= 7 and 0 <= endCol <= 7:
                    endPiece = self.board[endRow][endCol]
                    if endPiece == '--':
                        moves.append(Move((r,c), (endRow,endCol), self.board))
                    elif endPiece[0] == enemyColor:
                        moves.append(Move((r,c), (endRow,endCol), self.board))
                        break
                    else:
                        break
                else:
                    break


    def getQueenMoves(self,r ,c, moves):
        self.getRookMoves(r,c,moves)
        self.getBishopMoves(r,c,moves)

    def getKingMoves(self,r,c,moves):
        directions = ((-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0),(0,-1),(0,1))
        allyColor = 'w' if self.whiteToMove else 'b'
        for i in range(8):
            endRow = r + directions[i][0]
            endCol = c + directions[i][1]
            if 0<= endRow <8 and 0<= endCol < 8:
                endPiece = self.board[endRow][endCol]
                if endPiece[0] != allyColor:
                    moves.append(Move((r,c), (endRow,endCol), self.board))
        
        #self.getCastleMove(r,c,moves)

    # tạo tất cả các nước đi nhập thành hợp lệ với (r,c) là vị trí của vua và thêm chúng vào danh sách các nước đi hợp lệ
    def getCastleMove(self,r,c,moves):
        if self.squareUnderAttack(r,c): # nếu vua đang bị chiếu
            return  # không làm gì cả do không thể nhập thành khi đang bị chiếu
        if (self.whiteToMove and self.currentCastlingRight.wks) or (not self.whiteToMove and self.currentCastlingRight.bks):
            self.getKingSideCastleMove(r,c,moves)
        if (self.whiteToMove and self.currentCastlingRight.wqs) or (not self.whiteToMove and self.currentCastlingRight.bqs):
            self.getQueenSideCastleMove(r,c,moves)
        
    # thực hiện nước đi nhập thành ở hướng bên phải vua
    def getKingSideCastleMove(self,r,c,moves):
        if self.board[r][c+1] == '--' and self.board[r][c+2] == '--':
            if not self.squareUnderAttack(r, c+1) and not self.squareUnderAttack(r, c+2): # nếu 2 ô bên phải vua không trong trạng thái có thể bị tấn công
                moves.append(Move((r,c),(r,c+2),self.board, isCastleMove = True))

    # thực hiện nước đi nhập thành ở phía bên quân hậu ( bên trái của vua)
    def getQueenSideCastleMove(self,r,c,moves):
        if self.board[r][c-1] == '--' and self.board[r][c-2] == '--' and self.board[r][c-3]=='--':
            if not self.squareUnderAttack(r, c-1) and not self.squareUnderAttack(r, c-2): # nếu 2 ô bên trái vua không trong trạng thái có thể bị tấn công
                moves.append(Move((r,c),(r,c-2),self.board, isCastleMove = True))

class CastleRight():
    def __init__(self, wks, bks, wqs, bqs):
        self.wks = wks
        self.bks = bks
        self.wqs = wqs
        self.bqs = bqs

class Move():
    # map key to value
    # key: value

    ranksToRows = {"1":7,"2":6,"3":5,"4":4,
                   "5":3,"6":2,"7":1,"8":0}
    rowsToRanks = {v:k for k,v in ranksToRows.items()}

    filesToCols = {"a":0,"b":1,"c":2,"d":3,
                   "e":4,"f":5,"g":6,"h":7}
    colsToFiles = {v:k for k, v in filesToCols.items()}

    def __init__(self, startSq, endSq, board, isEnpassantMove = False, isCastleMove = False):
        self.startRow = startSq[0]
        self.startCol = startSq[1]
        self.endRow = endSq[0]
        self.endCol = endSq[1]
        self.pieceMoved = board[self.startRow][self.startCol]
        self.pieceCaptured = board[self.endRow][self.endCol]
        self.isPawnPromotion = (self.pieceMoved == 'wp' and self.endRow == 0) or (self.pieceMoved == 'bp' and self.endRow == 7)
        self.promotionChoice = 'Q'  # Q / R / B / N — người chơi hoặc AI chọn

        self.isEnpassantMove = isEnpassantMove
        if self.isEnpassantMove:
            self.pieceCaptured = 'wp' if self.pieceMoved =='bp' else 'bp'

        self.isCastleMove = isCastleMove    

        self.isCapture = self.pieceCaptured != '--'
        self.notationSuffix = ""  # hậu tố "+"/"#" được gán sau khi thực hiện nước đi
        self. moveID = self.startRow * 1000 + self.startCol * 100 + self.endRow * 10 + self.endCol

    def __eq__(self, other):
        if isinstance(other, Move):
            return self.moveID == other.moveID
        return False

    def getChessNotation(self):
        return self.getRankFile(self.startRow, self.startCol) + self.getRankFile(self.endRow, self.endCol)

    def getRankFile(self,r ,c):    
        return self.colsToFiles[c] + self.rowsToRanks[r]
    

    def __str__(self):
        # castle move
        if self.isCastleMove:
            return ("O-O" if self.endCol == 6 else "O-O-O") + self.notationSuffix

        endSquare = self.getRankFile(self.endRow, self.endCol)

        if self.pieceMoved[1] == 'p':
            if self.isCapture:
                moveString = self.colsToFiles[self.startCol] + "x" + endSquare
            else:
                moveString = endSquare
            if self.isPawnPromotion:
                moveString += "=" + (getattr(self, "promotionChoice", "Q") or "Q")
        else:
            moveString = self.pieceMoved[1]
            if self.isCapture:
                moveString += 'x'
            moveString += endSquare

        return moveString + self.notationSuffix