import pygame
import heapq
import random
import sys
import time
import os
from collections import deque
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()
BASE_PATH = os.path.dirname(os.path.abspath(__file__))

def get_resource_path(filename):
    return os.path.join(BASE_PATH, filename)
WIDTH, HEIGHT = 400, 600
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Puzzle AI: Luxury Edition")
clock = pygame.time.Clock()
GOLD_COLOR = (212, 175, 55)   
LIGHT_GOLD = (255, 223, 118)  
WHITE = (255, 255, 255)
DARK_BG = (10, 10, 12)        


pygame.font.init()
FONTS = {
    "tile": pygame.font.Font(None, 40),
    "btn": pygame.font.Font(None, 32),  
    "info": pygame.font.Font(None, 22),
    "win_big": pygame.font.Font(None, 80),
    "win_sm": pygame.font.Font(None, 35)
}


THEMES = {
    3: {"bg": DARK_BG, "tile": (191, 90, 242), "win": (48, 209, 88), "btn": (28, 28, 32), "text": WHITE},
    4: {"bg": DARK_BG, "tile": (10, 132, 255), "win": (255, 55, 95), "btn": (24, 24, 28), "text": WHITE}
}
def get_best_score(size):
    try:
        path = get_resource_path(f"score_{size}.txt")
        if os.path.exists(path):
            with open(path, "r") as f: return int(f.read())
    except: pass
    return float('inf')

def save_best_score(size, score):
    if score < get_best_score(size):
        with open(get_resource_path(f"score_{size}.txt"), "w") as f: f.write(str(score))
try:
    move_sound = pygame.mixer.Sound(get_resource_path("move.mp3"))
except: move_sound = None

def play_win_sound():
    try:
        path = get_resource_path("Win.mp3")
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
    except: pass

def get_moves(board, grid_size):
    empty_pos = board.index(0)
    row, col = empty_pos // grid_size, empty_pos % grid_size
    moves = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = row + dr, col + dc
        if 0 <= nr < grid_size and 0 <= nc < grid_size:
            nb = list(board)
            ni = nr * grid_size + nc
            nb[empty_pos], nb[ni] = nb[ni], nb[empty_pos]
            moves.append(tuple(nb))
    return moves

def bfs_solver(start, size):
    target = tuple(list(range(1, size ** 2)) + [0])
    queue = deque([(tuple(start), 0)])
    parent = {tuple(start): None}
    while queue:
        curr, dist = queue.popleft()
        if curr == target:
            path = []
            while curr: path.append(list(curr)); curr = parent[curr]
            return path[::-1][1:]
        if dist >= 25: continue
        for move in get_moves(curr, size):
            if move not in parent:
                parent[move] = curr
                queue.append((move, dist + 1))
    return None

def dfs_solver(start, size, limit=18):
    target = tuple(list(range(1, size ** 2)) + [0])
    stack = [(tuple(start), 0)]
    visited = {tuple(start): 0}
    parent = {tuple(start): None}
    while stack:
        curr, dist = stack.pop()
        if curr == target:
            path = []
            while curr: path.append(list(curr)); curr = parent[curr]
            return path[::-1][1:]
        if dist >= limit: continue
        for move in get_moves(curr, size):
            if move not in visited or visited[move] > dist + 1:
                visited[move] = dist + 1
                parent[move] = curr
                stack.append((move, dist + 1))
    return None
def draw_board(board, size, tile_size, won, moves, theme, elapsed_time):
    screen.fill(theme["bg"])
    FONTS["tile"] = pygame.font.Font(None, int(tile_size * 0.5))
    for i, val in enumerate(board):
        if val != 0:
            r, c = divmod(i, size)
            color = theme["win"] if won else theme["tile"]
            rect = pygame.Rect(c * tile_size + 5, r * tile_size + 5, tile_size - 10, tile_size - 10)
            pygame.draw.rect(screen, color, rect, border_radius=15)
            pygame.draw.rect(screen, WHITE, rect, width=2, border_radius=15)
            txt = FONTS["tile"].render(str(val), True, theme["text"])
            screen.blit(txt, txt.get_rect(center=rect.center))
    btn_bfs = pygame.Rect(20, HEIGHT - 155, 175, 70) 
    btn_dfs = pygame.Rect(205, HEIGHT - 155, 175, 70)
    
    for btn, label in [(btn_bfs, "Solve (BFS)"), (btn_dfs, "Solve (DFS)")]:
        pygame.draw.rect(screen, theme["btn"], btn, border_radius=25)
        pygame.draw.rect(screen, GOLD_COLOR, btn, width=6, border_radius=25)
        
        # تغيير لون نص الزر إلى الذهبي الفاتح ليصبح ذهبياً بالكامل ومضيئاً
        btn_txt = FONTS["btn"].render(label, True, LIGHT_GOLD)
        screen.blit(btn_txt, btn_txt.get_rect(center=btn.center))
    
    # عرض معلومات الوقت والحركات والسكور
    mins, secs = divmod(int(elapsed_time), 60)
    best = get_best_score(size)
    best_str = f"Best: {best if best != float('inf') else '--'}"
    
    screen.blit(FONTS["info"].render(f"Time: {mins:02}:{secs:02}", True, WHITE), (30, HEIGHT - 70))
    screen.blit(FONTS["info"].render(f"Moves: {moves} | {best_str}", True, (150, 150, 150)), (180, HEIGHT - 70))
    screen.blit(FONTS["info"].render("Press 'R' for Menu", True, (255, 69, 58)), (30, HEIGHT - 40))
    return btn_bfs, btn_dfs

def draw_win_overlay(moves, elapsed_time, alpha):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 10, 12, alpha)) 
    screen.blit(overlay, (0, 0))
    if alpha > 180:
        # إبراز كلمة الفوز باللون الذهبي اللامع
        win_t = FONTS["win_big"].render("AWESOME!", True, GOLD_COLOR)
        mins, secs = divmod(int(elapsed_time), 60)
        msg_t = FONTS["win_sm"].render(f"Moves: {moves} | Time: {mins:02}:{secs:02}", True, WHITE)
        screen.blit(win_t, win_t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        screen.blit(msg_t, msg_t.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

def select_level():
    while True:
        screen.fill(DARK_BG) # تلوين الخلفية بالأسود الملكي الفاخر
        
        # تلوين عنوان اللعبة باللون الذهبي المضيء ليكون واضحاً جداً
        title_font = pygame.font.Font(None, 43)
        title_surf = title_font.render("HABIBA PUZZLE MASTER", True, GOLD_COLOR)
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 140))
        
        b1 = pygame.Rect(60, 250, 280, 80) 
        b2 = pygame.Rect(60, 350, 280, 80)
        
        # رسم أزرار القائمة مع إضافة الإطار الذهبي الثقيل (width=6) والمنحنيات لتطابق الأزرار الداخلية
        for b, inner_color, txt in [(b1, (30, 30, 35), "Easy 3x3"), (b2, (20, 20, 25), "Medium 4x4")]:
            pygame.draw.rect(screen, inner_color, b, border_radius=25)
            pygame.draw.rect(screen, GOLD_COLOR, b, width=6, border_radius=25) # إضافة الإطار الذهبي هنا
            
            txt_surf = pygame.font.Font(None, 45).render(txt, True, LIGHT_GOLD) # جعل النص ذهبياً مضيئاً
            screen.blit(txt_surf, txt_surf.get_rect(center=b.center))
            
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: 
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if b1.collidepoint(e.pos): return 3
                if b2.collidepoint(e.pos): return 4

# --- الدالة المحركة الأساسية للعبة ---

def main():
    while True:
        grid_size = select_level()
        theme, tile_size = THEMES[grid_size], WIDTH // grid_size
        
        board = list(range(1, grid_size ** 2)) + [0]
        for _ in range(30):
            moves = get_moves(tuple(board), grid_size)
            board = list(random.choice(moves))
            
        moves_count, won, solution_path = 0, False, []
        start_time, final_time, overlay_alpha = time.time(), 0, 0
        run = True
        
        while run:
            elapsed_time = time.time() - start_time if not won else final_time
            btn_bfs, btn_dfs = draw_board(board, grid_size, tile_size, won, moves_count, theme, elapsed_time)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r: run = False
                
                if event.type == pygame.MOUSEBUTTONDOWN and not won and not solution_path:
                    if btn_bfs.collidepoint(event.pos):
                        solution_path = bfs_solver(board, grid_size)
                    elif btn_dfs.collidepoint(event.pos):
                        solution_path = dfs_solver(board, grid_size)
                    elif event.pos[1] < WIDTH:
                        x, y = event.pos
                        idx = (y // tile_size) * grid_size + (x // tile_size)
                        empty = board.index(0)
                        if abs(idx // grid_size - empty // grid_size) + abs(idx % grid_size - empty % grid_size) == 1:
                            board[empty], board[idx] = board[idx], board[empty]
                            moves_count += 1
                            if move_sound: move_sound.play()
                            if board == list(range(1, grid_size ** 2)) + [0]:
                                won, final_time = True, elapsed_time
                                save_best_score(grid_size, moves_count)
                                play_win_sound()
                                
            if solution_path:
                pygame.time.delay(120)
                board = solution_path.pop(0)
                moves_count += 1
                if move_sound: move_sound.play()
                if not solution_path:
                    won, final_time = True, elapsed_time
                    save_best_score(grid_size, moves_count)
                    play_win_sound()
                    
            if won:
                overlay_alpha = min(overlay_alpha + 5, 225)
                draw_win_overlay(moves_count, final_time, overlay_alpha)
                
            pygame.display.flip()
            clock.tick(FPS)

if __name__ == "__main__":
    main()
# A*
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# تحديد المسارات للملفات
BASE_PATH = os.path.dirname(os.path.abspath(__file__))

def get_resource_path(filename):
    return os.path.join(BASE_PATH, filename)

# أبعاد الشاشة والسرعة (تعديل الارتفاع ليتناسب تماماً مع توزيع الأزرار الفاخر)
WIDTH, HEIGHT = 400, 650  
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Puzzle AI: A* Luxury Edition")
clock = pygame.time.Clock()

# --- تعريف الألوان الفاخرة الثابتة ---
GOLD_COLOR = (212, 175, 55)   # اللون الذهبي الأساسي للإطارات
LIGHT_GOLD = (255, 223, 118)  # لون النص الذهبي المضيء
WHITE = (255, 255, 255)
DARK_BG = (10, 10, 12)        # الخلفية الملكية الداكنة

# تهيئة الخطوط بدقة
pygame.font.init()
FONTS = {
    "tile": pygame.font.Font(None, 40),
    "btn": pygame.font.Font(None, 32),  
    "info": pygame.font.Font(None, 22),
    "win_big": pygame.font.Font(None, 80),
    "win_sm": pygame.font.Font(None, 35)
}
THEMES = {
    3: {"bg": DARK_BG, "tile": (191, 90, 242), "win": (48, 209, 88), "btn": (28, 28, 32), "text": WHITE},
    4: {"bg": DARK_BG, "tile": (10, 132, 255), "win": (255, 55, 95), "btn": (24, 24, 28), "text": WHITE},
    5: {"bg": DARK_BG, "tile": (0, 180, 216),  "win": (48, 209, 88), "btn": (20, 28, 30), "text": WHITE},
    6: {"bg": DARK_BG, "tile": (255, 69, 58),   "win": (48, 209, 88), "btn": (32, 20, 20), "text": WHITE} 
}

# --- دوال حفظ وجلب البيانات والأصوات ---
def get_best_score(size):
    try:
        path = get_resource_path(f"score_{size}.txt")
        if os.path.exists(path):
            with open(path, "r") as f: return int(f.read())
    except: pass
    return float('inf')

def save_best_score(size, score):
    if score < get_best_score(size):
        with open(get_resource_path(f"score_{size}.txt"), "w") as f: f.write(str(score))

# دعم تشغيل صيغتي mp3 و wav لضمان عمل الصوت على جميع الأنظمة
move_sound = None
for ext in ["wav", "mp3"]:
    try:
        sound_path = get_resource_path(f"move.{ext}")
        if os.path.exists(sound_path):
            move_sound = pygame.mixer.Sound(sound_path)
            break
    except: pass

def play_win_sound():
    try:
        path = get_resource_path("Win.mp3")
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
    except: pass

# --- منطق اللعبة وتحركات المربعات الجيرانية ---
def get_moves(board, grid_size):
    empty_pos = board.index(0)
    row, col = empty_pos // grid_size, empty_pos % grid_size
    moves = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = row + dr, col + dc
        if 0 <= nr < grid_size and 0 <= nc < grid_size:
            nb = list(board)
            ni = nr * grid_size + nc
            nb[empty_pos], nb[ni] = nb[ni], nb[empty_pos]
            moves.append(tuple(nb))
    return moves

# --- خوارزمية الذكاء الاصطناعي الذكية A* ---

def manhattan_distance(board, size):
    """دالة الـ Heuristic لحساب المسافة الهندسية لكل مربع حتى وجهته الصحيحة"""
    distance = 0
    for i, val in enumerate(board):
        if val != 0:
            curr_r, curr_c = i // size, i % size
            target_r, target_c = (val - 1) // size, (val - 1) % size
            distance += abs(curr_r - target_r) + abs(curr_c - target_c)
    return distance

def a_star_solver(start, size):
    """محرك البحث الذكي A* باستخدام Manhattan Distance و Priority Queue"""
    target = tuple(list(range(1, size ** 2)) + [0])
    
    start_h = manhattan_distance(start, size)
    open_set = [(start_h, 0, tuple(start))]
    
    parent = {tuple(start): None}
    g_score = {tuple(start): 0}
    
    # حد أمان للحسابات لتجنب أي تعليق في المستويات الكبيرة جداً
    max_iterations = 8000 
    iterations = 0
    
    while open_set and iterations < max_iterations:
        iterations += 1
        _, curr_g, curr = heapq.heappop(open_set)
        
        if curr == target:
            path = []
            while curr: 
                path.append(list(curr))
                curr = parent[curr]
            return path[::-1][1:]
            
        for move in get_moves(curr, size):
            tentative_g = curr_g + 1
            if move not in g_score or tentative_g < g_score[move]:
                g_score[move] = tentative_g
                f_score = tentative_g + manhattan_distance(move, size)
                parent[move] = curr
                heapq.heappush(open_set, (f_score, tentative_g, move))
                
    return None

# --- دوال رسم الواجهات واللوحة بالتنسيق الملكي الأصلي ---

def draw_board(board, size, tile_size, won, moves, theme, elapsed_time):
    screen.fill(theme["bg"])
    FONTS["tile"] = pygame.font.Font(None, int(tile_size * 0.45))
    
    # رسم مربعات الأرقام بتناسق مرن حسب حجم المستوى الحالي
    for i, val in enumerate(board):
        if val != 0:
            r, c = divmod(i, size)
            color = theme["win"] if won else theme["tile"]
            rect = pygame.Rect(c * tile_size + 4, r * tile_size + 4, tile_size - 8, tile_size - 8)
            pygame.draw.rect(screen, color, rect, border_radius=8 if size >= 5 else 15)
            pygame.draw.rect(screen, WHITE, rect, width=2, border_radius=8 if size >= 5 else 15)
            txt = FONTS["tile"].render(str(val), True, theme["text"])
            screen.blit(txt, txt.get_rect(center=rect.center))
            
    # زر تشغيل الـ A* في أسفل الشاشة (بنفس التنسيق الذهبي المحبب لكِ)
    btn_astar = pygame.Rect(40, HEIGHT - 165, 320, 65)
    
    pygame.draw.rect(screen, theme["btn"], btn_astar, border_radius=22)
    pygame.draw.rect(screen, GOLD_COLOR, btn_astar, width=6, border_radius=22) # الإطار الذهبي الثقيل سمك 6
    btn_txt = FONTS["btn"].render("Solve with A* Algorithm", True, LIGHT_GOLD) # النص ذهبي مضيء
    screen.blit(btn_txt, btn_txt.get_rect(center=btn_astar.center))
    
    # بيانات اللعبة السفلى
    mins, secs = divmod(int(elapsed_time), 60)
    best = get_best_score(size)
    best_str = f"Best: {best if best != float('inf') else '--'}"
    
    screen.blit(FONTS["info"].render(f"Time: {mins:02}:{secs:02}", True, WHITE), (30, HEIGHT - 80))
    screen.blit(FONTS["info"].render(f"Moves: {moves} | {best_str}", True, (150, 150, 150)), (180, HEIGHT - 80))
    screen.blit(FONTS["info"].render("Press 'R' to return to Main Menu", True, (255, 69, 58)), (30, HEIGHT - 45))
    return btn_astar

def draw_win_overlay(moves, elapsed_time, alpha):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 10, 12, alpha)) 
    screen.blit(overlay, (0, 0))
    if alpha > 180:
        win_t = FONTS["win_big"].render("GENIUS!", True, GOLD_COLOR)
        mins, secs = divmod(int(elapsed_time), 60)
        msg_t = FONTS["win_sm"].render(f"Moves: {moves} | Time: {mins:02}:{secs:02}", True, WHITE)
        screen.blit(win_t, win_t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        screen.blit(msg_t, msg_t.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

def select_level():
    while True:
        screen.fill(DARK_BG) 
        title_font = pygame.font.Font(None, 40)
        title_surf = title_font.render("HABIBA PUZZLE MASTER AI", True, GOLD_COLOR)
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 60))
        b1 = pygame.Rect(60, 150, 280, 70) 
        b2 = pygame.Rect(60, 240, 280, 70)
        b3 = pygame.Rect(60, 330, 280, 70)
        b4 = pygame.Rect(60, 420, 280, 70)
        
        levels = [
            (b1, 3, (30, 30, 35), "Easy 3x3"),
            (b2, 4, (20, 20, 25), "Medium 4x4"),
            (b3, 5, (20, 25, 30), "Advanced 5x5"),
            (b4, 6, (32, 20, 20), "Expert 6x6")
        ]
        
        for b, _, inner_color, txt in levels:
            pygame.draw.rect(screen, inner_color, b, border_radius=22)
            pygame.draw.rect(screen, GOLD_COLOR, b, width=6, border_radius=22) # نفس سمك الإطار الذهبي 6 الفاخر
            
            txt_surf = pygame.font.Font(None, 38).render(txt, True, LIGHT_GOLD) # نصوص ذهبية مضيئة للأزرار
            screen.blit(txt_surf, txt_surf.get_rect(center=b.center))
            
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: 
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if b1.collidepoint(e.pos): return 3
                if b2.collidepoint(e.pos): return 4
                if b3.collidepoint(e.pos): return 5
                if b4.collidepoint(e.pos): return 6
def main():
    while True:
        grid_size = select_level()
        theme, tile_size = THEMES[grid_size], WIDTH // grid_size
        
        board = list(range(1, grid_size ** 2)) + [0]
        
        # تنظيم اللخبطة للحفاظ على استقرار البحث السريع لـ A* في الأبعاد الكبيرة
        shuffle_steps = 15 if grid_size >= 5 else 25
        for _ in range(shuffle_steps):
            moves = get_moves(tuple(board), grid_size)
            board = list(random.choice(moves))
            
        moves_count, won, solution_path = 0, False, []
        start_time, final_time, overlay_alpha = time.time(), 0, 0
        run = True
        
        while run:
            elapsed_time = time.time() - start_time if not won else final_time
            btn_astar = draw_board(board, grid_size, tile_size, won, moves_count, theme, elapsed_time)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r: run = False
                
                if event.type == pygame.MOUSEBUTTONDOWN and not won and not solution_path:
                    if btn_astar.collidepoint(event.pos):
                        solution_path = a_star_solver(board, grid_size)
                    elif event.pos[1] < WIDTH:  # استقبال تحركات اللاعب يدوياً عبر المربعات
                        x, y = event.pos
                        idx = (y // tile_size) * grid_size + (x // tile_size)
                        if idx < len(board):
                            empty = board.index(0)
                            if abs(idx // grid_size - empty // grid_size) + abs(idx % grid_size - empty % grid_size) == 1:
                                board[empty], board[idx] = board[idx], board[empty]
                                moves_count += 1
                                if move_sound: move_sound.play()
                                if board == list(range(1, grid_size ** 2)) + [0]:
                                    won, final_time = True, elapsed_time
                                    save_best_score(grid_size, moves_count)
                                    play_win_sound()
                                
            if solution_path:
                pygame.time.delay(140)  # سرعة تحريك مربعات الحل التلقائي الممتعة للمشاهدة
                board = solution_path.pop(0)
                moves_count += 1
                if move_sound: move_sound.play()
                if not solution_path:
                    won, final_time = True, elapsed_time
                    save_best_score(grid_size, moves_count)
                    play_win_sound()
                    
            if won:
                overlay_alpha = min(overlay_alpha + 5, 225)
                draw_win_overlay(moves_count, final_time, overlay_alpha)
                
            pygame.display.flip()
            clock.tick(FPS)

if __name__ == "__main__":
    main()