import pygame, random, sys, time

pygame.init()
W, H = 500, 650
TILE = 50
GRID_W, GRID_H = 7, 7
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 36, True)
small_font = pygame.font.SysFont("Arial", 24, True)

themes = [
    {"bg":(30,30,40),"grid":(60,60,80)},
    {"bg":(20,28,34),"grid":(55,70,90)},
    {"bg":(25,22,35),"grid":(70,55,95)},
    {"bg":(18,26,22),"grid":(50,80,60)}
]
theme_idx = 0

colors = [(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,165,0),(0,255,255),(255,0,255)]
grid = [[0]*GRID_W for _ in range(GRID_H)]
score, display_score = 0, 0
game_over, need_check_moves = False, False
last_move_time = None

shapes = [
    [(0,0)],[(0,0),(1,0)],[(0,0),(0,1)],[(0,0),(1,0),(0,1),(1,1)],
    [(0,0),(1,0),(2,0)],[(0,0),(0,1),(0,2)],[(0,0),(1,0),(2,0),(3,0)],
    [(0,0),(0,1),(0,2),(0,3)],[(0,0),(1,0),(2,0),(1,1)],[(0,0),(0,1),(1,1),(2,1)],
    [(1,0),(0,1),(1,1),(2,1)],[(0,0),(1,0),(1,1),(2,1)],[(1,0),(0,1),(1,1),(1,2)],
    [(0,0),(0,1),(1,1),(1,2)]
]

class Piece:
    def __init__(self):
        self.shape = random.choice(shapes)
        self.color = random.choice(colors)
        self.anim_progress = 1.0
    def draw(self, surf, ox, oy, s, alpha=255):
        surface = pygame.Surface((s*5, s*5), pygame.SRCALPHA)
        for x,y in self.shape:
            r = pygame.Rect(x*s, y*s, s-2, s-2)
            pygame.draw.rect(surface, (*self.color, alpha), r, border_radius=6)
        surf.blit(surface, (ox, oy))

pieces = [Piece() for _ in range(3)]
selected = None
particle_list, animating_cells, clear_animations = [], [], []
anim_timer, placing_piece, placing_coords = 0, None, None

def spawn_particles(cx, cy, color):
    for _ in range(15):
        vx, vy = random.uniform(-2,2), random.uniform(-2,2)
        particle_list.append([cx, cy, vx, vy, color, random.randint(15,30)])

def update_particles():
    for p in particle_list[:]:
        p[0]+=p[2]; p[1]+=p[3]; p[5]-=1
        if p[5]<=0: particle_list.remove(p)

def draw_particles(surf):
    for x,y,_,_,c,l in particle_list:
        pygame.draw.circle(surf, c, (int(x),int(y)), max(1,l//8))

def can_place(piece, gx, gy):
    for x,y in piece.shape:
        nx,ny=gx+x,gy+y
        if nx<0 or ny<0 or nx>=GRID_W or ny>=GRID_H: return False
        if grid[ny][nx]!=0: return False
    return True

def any_moves():
    for p in pieces:
        if not p: continue
        for gy in range(GRID_H):
            for gx in range(GRID_W):
                if can_place(p,gx,gy): return True
    return False

def place(piece,gx,gy):
    global score, placing_piece, placing_coords, need_check_moves, last_move_time
    placing_piece, placing_coords = piece,(gx,gy)
    score += 10*len(piece.shape)
    need_check_moves=True
    last_move_time=time.time()

def finalize_place(piece,gx,gy):
    global placing_piece, placing_coords
    for x,y in piece.shape:
        nx,ny=gx+x,gy+y; grid[ny][nx]=piece.color
        spawn_particles(50+nx*TILE+TILE//2,50+ny*TILE+TILE//2,piece.color)
    placing_piece=placing_coords=None; check_lines()

def check_lines():
    global animating_cells, anim_timer
    full_rows=[i for i in range(GRID_H) if all(grid[i])]
    full_cols=[j for j in range(GRID_W) if all(grid[i][j] for i in range(GRID_H))]
    if full_rows or full_cols: animating_cells=[(full_rows,full_cols)]; anim_timer=20

def clear_lines(rows, cols):
    global score
    for r in rows:
        for j in range(GRID_W):
            if grid[r][j]!=0: grid[r][j]=0; clear_animations.append([r,j,20])
    for c in cols:
        for i in range(GRID_H):
            if grid[i][c]!=0: grid[i][c]=0; clear_animations.append([i,c,20])
    score += 50*len(rows)+50*len(cols)

def reset_game():
    global grid,pieces,score,display_score,game_over
    grid=[[0]*GRID_W for _ in range(GRID_H)]; pieces=[Piece() for _ in range(3)]
    score=display_score=0; game_over=False

while True:
    screen.fill(themes[theme_idx]["bg"])
    for e in pygame.event.get():
        if e.type==pygame.QUIT: pygame.quit(); sys.exit()
        if not game_over:
            if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                mx,my=e.pos
                for i,p in enumerate(pieces):
                    if p:
                        rect=pygame.Rect(60+i*130,550,90,90)
                        if rect.collidepoint(mx,my): selected=i
            if e.type==pygame.MOUSEBUTTONUP and selected is not None:
                if pieces[selected]:
                    mx,my=e.pos; gx,gy=(mx-50)//TILE,(my-50)//TILE
                    if can_place(pieces[selected],gx,gy): place(pieces[selected],gx,gy); pieces[selected]=None
                    if all(p is None for p in pieces): pieces=[Piece() for _ in range(3)]; need_check_moves=True
                selected=None
        else:
            if e.type==pygame.MOUSEBUTTONDOWN:
                mx,my=e.pos
                if W//2-80<mx<W//2+80 and H//2+40<my<H//2+90: reset_game()

    for y in range(GRID_H):
        for x in range(GRID_W):
            rect=(50+x*TILE,50+y*TILE,TILE-2,TILE-2)
            pygame.draw.rect(screen,themes[theme_idx]["grid"],rect,border_radius=4)
            if grid[y][x]:
                col=grid[y][x]
                s=pygame.Surface((TILE-2,TILE-2),pygame.SRCALPHA)
                s.fill((*col,255)); screen.blit(s,(50+x*TILE,50+y*TILE))

    for i,p in enumerate(pieces):
        if p and i!=selected: p.draw(screen,60+i*130,550,30)

    if selected is not None and pieces[selected]:
        mx,my=pygame.mouse.get_pos(); gx,gy=(mx-50)//TILE,(my-50)//TILE
        if 0<=gx<GRID_W and 0<=gy<GRID_H and can_place(pieces[selected],gx,gy):
            for x,y in pieces[selected].shape:
                nx,ny=gx+x,gy+y
                rect=(50+nx*TILE,50+ny*TILE,TILE-2,TILE-2)
                g=pygame.Surface((TILE-2,TILE-2),pygame.SRCALPHA)
                g.fill((*pieces[selected].color,120)); screen.blit(g,rect[:2])
        else:
            pieces[selected].draw(screen,mx-20,my-20,30)

    if placing_piece and placing_coords:
        gx,gy=placing_coords; placing_piece.anim_progress-=0.15
        if placing_piece.anim_progress<=0: finalize_place(placing_piece,gx,gy)
        else:
            k=placing_piece.anim_progress
            for x,y in placing_piece.shape:
                nx,ny=gx+x,gy+y
                rect=(50+nx*TILE,50+ny*TILE-int(TILE*k),TILE-2,TILE-2)
                pygame.draw.rect(screen,placing_piece.color,rect,border_radius=6)

    for c in clear_animations[:]:
        i,j,t=c
        px,py=50+j*TILE,50+i*TILE; size=int((TILE-2)*(t/20))
        s=pygame.Surface((size,size),pygame.SRCALPHA)
        s.fill((255,255,255,int(200*(t/20))))
        screen.blit(s,(px+(TILE-2-size)//2,py+(TILE-2-size)//2))
        c[2]-=1
        if c[2]<=0: clear_animations.remove(c)

    if animating_cells:
        anim_timer-=1
        if anim_timer<=0:
            rows,cols=animating_cells.pop(0); clear_lines(rows,cols)

    if need_check_moves and last_move_time and time.time()-last_move_time>=1:
        if not any_moves(): game_over=True
        need_check_moves=False

    update_particles(); draw_particles(screen)

    if display_score<score:
        display_score += max(1,(score-display_score)//10)
    sc=font.render(f"Score: {display_score}",1,(255,255,255))
    screen.blit(sc,(W//2-sc.get_width()//2,10))

    if game_over:
        overlay=pygame.Surface((W,H),pygame.SRCALPHA); overlay.fill((0,0,0,180)); screen.blit(overlay,(0,0))
        txt=font.render("Вы проиграли",1,(255,255,255))
        screen.blit(txt,(W//2-txt.get_width()//2,H//2-40))
        btn=pygame.Rect(W//2-80,H//2+40,160,50)
        pygame.draw.rect(screen,(200,50,50),btn,border_radius=10)
        cap=small_font.render("Начать заново",1,(255,255,255))
        screen.blit(cap,(btn.centerx-cap.get_width()//2,btn.centery-cap.get_height()//2))

    pygame.display.flip(); clock.tick(60)
