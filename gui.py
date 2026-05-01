import pygame
import os
from utils import get_card_image

# Constants and Colors from your original code
GEM_COLORS = {
    "Black": (30, 30, 30), "Blue": (0, 100, 255), "Green": (34, 139, 34),
    "Red": (220, 20, 60), "White": (220, 220, 220), "Gold": (212, 175, 55)
}

class SplendorGUI:
    def __init__(self, screen):
        self.screen = screen
        self.w, self.h = screen.get_size()
        
        # Scaling
        self.card_w = int(self.w // 11)
        self.card_h = int(self.card_w * 1.4)
        self.noble_size = int(self.card_w * 0.9)
        self.chip_radius = int(self.h // 22)
        self.board_x_offset = int(self.w * 0.05)
        self.reserve_w = int(self.card_w * 0.8)
        self.reserve_h = int(self.card_h * 0.8)

        # Fonts
        self.fonts = {
            "title": pygame.font.SysFont("Georgia", self.h // 10, bold=True),
            "standard": pygame.font.SysFont("Arial", self.h // 35, bold=True),
            "small": pygame.font.SysFont("Arial", self.h // 55, bold=True),
            "select": pygame.font.SysFont("Georgia", self.h // 12, bold=True)
        }
        
        # Buttons
        self.view_records_btn = pygame.Rect(0,0,0,0)
        self.back_btn = pygame.Rect(0,0,0,0)
        self.sel_buttons = {}
        self.resume_btn = pygame.Rect(0,0,0,0)
        self.restart_btn = pygame.Rect(0,0,0,0)
        self.menu_btn = pygame.Rect(0,0,0,0)
        self.quit_btn = pygame.Rect(0,0,0,0)
        self.back_to_menu_btn = pygame.Rect(0,0,0,0)

    def draw_start_screen(self):
        self.screen.fill((10, 10, 20))
        title = self.fonts["title"].render("SPLENDOR", True, (212, 175, 55))
        prompt = self.fonts["standard"].render("CLICK ANYWHERE TO PLAY", True, (200, 200, 200))
        self.screen.blit(title, title.get_rect(center=(self.w//2, self.h//2 - 50)))
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            self.screen.blit(prompt, prompt.get_rect(center=(self.w//2, self.h//2 + 50)))
        
        self.view_records_btn = pygame.Rect(0, 0, 250, 50)
        self.view_records_btn.center = (self.w//2, self.h - 100)
        pygame.draw.rect(self.screen, (40,40,60), self.view_records_btn, border_radius=10)
        rtxt = self.fonts["small"].render("VIEW RECORDS", True, (255,255,255))
        self.screen.blit(rtxt, rtxt.get_rect(center=self.view_records_btn.center))
        if os.path.exists("savegame.dat"):
            self.continue_btn = pygame.Rect(self.w//2 - 125, self.h//2 + 100, 250, 50)
            pygame.draw.rect(self.screen, (40, 80, 40), self.continue_btn, border_radius=10)
            ctxt = self.fonts["small"].render("CONTINUE GAME", True, (255, 255, 255))
            self.screen.blit(ctxt, ctxt.get_rect(center=self.continue_btn.center))
        else:
            self.continue_btn = pygame.Rect(0,0,0,0) # Hide it

    def draw_player_select(self, m_pos):
        self.screen.fill((10, 10, 15))
        msg = self.fonts["standard"].render("SELECT NUMBER OF PLAYERS", True, (212, 175, 55))
        self.screen.blit(msg, msg.get_rect(center=(self.w//2, self.h//2 - 180)))
        btn_w, btn_h, spacing = 240, 180, 50
        start_x = (self.w - (btn_w*3 + spacing*2)) // 2
        for i, num in enumerate([2, 3, 4]):
            rect = pygame.Rect(start_x + i*(btn_w+spacing), self.h//2 - 90, btn_w, btn_h)
            self.sel_buttons[num] = rect
            is_hov = rect.collidepoint(m_pos)
            pygame.draw.rect(self.screen, (80,80,85) if is_hov else (40,40,45), rect, border_radius=20)
            pygame.draw.rect(self.screen, (255,225,100) if is_hov else (212,175,55), rect, 4, border_radius=20)
            n_txt = self.fonts["select"].render(str(num), True, (255,255,255))
            l_txt = self.fonts["standard"].render("PLAYERS", True, (180,180,180))
            self.screen.blit(n_txt, n_txt.get_rect(center=(rect.centerx, rect.centery - 20)))
            self.screen.blit(l_txt, l_txt.get_rect(center=(rect.centerx, rect.centery + 50)))

    def draw_records_screen(self, records):
        self.screen.fill((15, 15, 20))
        title = self.fonts["standard"].render("HALL OF FAME", True, (212, 175, 55))
        self.screen.blit(title, title.get_rect(center=(self.w//2, 100)))
        y = 200
        for r in reversed(records):
            entry = self.fonts["standard"].render(f"{r['timestamp']}   {r['winner']}   {r['points']}pts", True, (255,255,255))
            self.screen.blit(entry, (self.w//2 - 250, y))
            y += 50
        self.back_btn = pygame.Rect(0,0,200,60); self.back_btn.center = (self.w//2, self.h - 100)
        pygame.draw.rect(self.screen, (60,60,60), self.back_btn, border_radius=10)
        txt = self.fonts["standard"].render("BACK", True, (255,255,255))
        self.screen.blit(txt, txt.get_rect(center=self.back_btn.center))

    def draw_board(self, manager, m_pos, is_paused):
        self.screen.fill((15, 15, 15))
        # 1. Cards
        for row_idx, lv in enumerate(["lv3", "lv2", "lv1"]):
            for col, card in enumerate(manager.board[lv]):
                x, y = self.board_x_offset + col*(self.card_w+30), int(self.h*0.03) + row_idx*(self.card_h+15)
                self.screen.blit(get_card_image(card['img_path'], (self.card_w, self.card_h)), (x, y))
                if not is_paused and pygame.Rect(x,y,self.card_w,self.card_h).collidepoint(m_pos):
                    pygame.draw.rect(self.screen, (255,255,0), (x,y,self.card_w,self.card_h), 3)
        # 2. Nobles
        nx = self.board_x_offset + 4*(self.card_w+30) + 20
        for i, n in enumerate(manager.nobles):
            self.screen.blit(get_card_image(n['img_path'], (self.noble_size, self.noble_size)), (nx, int(self.h*0.03) + i*(self.noble_size+20)))
        # 3. Gem Bank
        bx = self.w - 100
        for i, (color, count) in enumerate(manager.gem_pool.items()):
            y = int(self.h*0.1) + i*(self.chip_radius*2+15)
            dist = ((m_pos[0]-bx)**2 + (m_pos[1]-y)**2)**0.5
            if not is_paused and dist <= self.chip_radius: pygame.draw.circle(self.screen, (255,255,0), (bx,y), self.chip_radius+6, 3)
            elif color in manager.selected_gems: pygame.draw.circle(self.screen, (255,255,255), (bx,y), self.chip_radius+4, 2)
            pygame.draw.circle(self.screen, GEM_COLORS[color], (bx,y), self.chip_radius)
            tc = (255,255,255) if color in ["Black","Red","Blue"] else (0,0,0)
            txt = self.fonts["standard"].render(str(count), True, tc)
            self.screen.blit(txt, txt.get_rect(center=(bx,y)))
        self.draw_hud(manager)

    def draw_hud(self, manager):
        p = manager.players[manager.current_player_idx]
        hy = self.h - int(self.h*0.25)
        pygame.draw.rect(self.screen, (25,25,25), (0, hy, self.w, int(self.h*0.25)))
        pygame.draw.line(self.screen, (212,175,55), (0,hy), (self.w,hy), 5)
        self.screen.blit(self.fonts["standard"].render(f"{p.name} | Points: {p.points}", True, (212,175,55)), (500, hy+20))
        if manager.discard_mode: self.screen.blit(self.fonts["standard"].render(f"DISCARD ({sum(p.gems.values())}/10)", True, (255,50,50)), (500, hy+50))
        for i, c in enumerate(p.reserved_cards):
            self.screen.blit(get_card_image(c['img_path'], (self.reserve_w, self.reserve_h)), (30+i*(self.reserve_w+20), hy+40))
        for i, color in enumerate(GEM_COLORS.keys()):
            x = 500 + i*int(self.w*0.075)
            pygame.draw.circle(self.screen, GEM_COLORS[color], (x, hy+140), 25)
            tc = (255,255,255) if color != "White" else (0,0,0)
            self.screen.blit(self.fonts["standard"].render(str(p.gems[color]), True, tc), (x-10, hy+130))
            if color != "Gold": self.screen.blit(self.fonts["small"].render(f"B:{p.bonuses[color]}", True, (180,180,180)), (x-20, hy+90))

    def draw_pause_menu(self, m_pos):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA); s.fill((0,0,0,200)); self.screen.blit(s, (0,0))
        bw, bh = 320, 60
        self.resume_btn = pygame.Rect(0,0,bw,bh); self.restart_btn = pygame.Rect(0,0,bw,bh)
        self.menu_btn = pygame.Rect(0,0,bw,bh); self.quit_btn = pygame.Rect(0,0,bw,bh)
        btns = [(self.resume_btn, "RESUME", -120), (self.restart_btn, "RESTART MATCH", -40), (self.menu_btn, "MAIN MENU", 40), (self.quit_btn, "EXIT", 120)]
        for r, t, o in btns:
            r.center = (self.w//2, self.h//2 + o)
            pygame.draw.rect(self.screen, (120,120,120) if r.collidepoint(m_pos) else (40,40,40), r, border_radius=8)
            pygame.draw.rect(self.screen, (212,175,55), r, 2, border_radius=8)
            ts = self.fonts["standard"].render(t, True, (255,255,255))
            self.screen.blit(ts, ts.get_rect(center=r.center))

    def draw_winner_screen(self, winner_name, m_pos):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA); s.fill((0,0,0,220)); self.screen.blit(s, (0,0))
        txt = self.fonts["title"].render(f"{winner_name} WINS!", True, (212,175,55))
        self.screen.blit(txt, txt.get_rect(center=(self.w//2, self.h//2-50)))
        self.back_to_menu_btn = pygame.Rect(0,0,300,60); self.back_to_menu_btn.center = (self.w//2, self.h//2+50)
        pygame.draw.rect(self.screen, (100,100,100) if self.back_to_menu_btn.collidepoint(m_pos) else (50,50,50), self.back_to_menu_btn, border_radius=10)
        ts = self.fonts["standard"].render("RETURN TO MENU", True, (255,255,255))
        self.screen.blit(ts, ts.get_rect(center=self.back_to_menu_btn.center))