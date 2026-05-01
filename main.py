import pygame
import sys
from gameFunction import SplendorManager
from gui import SplendorGUI, GEM_COLORS
import log
import saveManager  # New Import

class SplendorApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.gui = SplendorGUI(self.screen)
        self.clock = pygame.time.Clock()
        
        # State Management
        self.state = "START"
        self.paused = False
        self.game_over = False
        self.manager = None

    def auto_save(self):
        """Saves the current manager state if a game is active."""
        if self.manager and self.state == "GAMEPLAY" and not self.game_over:
            saveManager.save_game_state(self.manager)

    def run(self):
        while True:
            m_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.auto_save() # Save before closing
                    pygame.quit(); sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and self.state == "GAMEPLAY":
                        if not self.game_over: self.paused = not self.paused

                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event, m_pos)
                    # Save after every successful click/action
                    self.auto_save()

            self.render(m_pos)
            pygame.display.flip()
            self.clock.tick(60)

    def handle_click(self, event, m_pos):
        # 1. Start Screen
        if self.state == "START":
            if event.button == 1:
                if self.gui.view_records_btn.collidepoint(m_pos): 
                    self.state = "RECORDS"
                # Check if "Continue" button was clicked
                elif self.gui.continue_btn.collidepoint(m_pos):
                    loaded = saveManager.load_game_state()
                    if loaded:
                        self.manager = loaded
                        self.state = "GAMEPLAY"
                        self.game_over = False
                else: 
                    self.state = "PLAYER_SELECT"
        
        # 2. Player Selection
        elif self.state == "PLAYER_SELECT":
            for n, r in self.gui.sel_buttons.items():
                if r.collidepoint(m_pos):
                    self.manager = SplendorManager(n)
                    self.state = "GAMEPLAY"
                    self.game_over = False
        
        # 3. Hall of Fame
        elif self.state == "RECORDS":
            if event.button == 1 and self.gui.back_btn.collidepoint(m_pos):
                self.state = "START"

        # 4. Pause Menu
        elif self.paused:
            if event.button == 1:
                if self.gui.resume_btn.collidepoint(m_pos): self.paused = False
                elif self.gui.restart_btn.collidepoint(m_pos): 
                    self.manager = SplendorManager(self.manager.total_players)
                    self.paused = False
                elif self.gui.menu_btn.collidepoint(m_pos): 
                    self.auto_save() # Save state before heading to menu
                    self.state = "START"; self.paused = False
                elif self.gui.quit_btn.collidepoint(m_pos): 
                    self.auto_save()
                    pygame.quit(); sys.exit()

        # 5. Gameplay Logic
        elif self.state == "GAMEPLAY":
            if self.game_over:
                if event.button == 1 and self.gui.back_to_menu_btn.collidepoint(m_pos):
                    self.state = "START"
                return

            hy = self.gui.h - int(self.gui.h * 0.25)
            if m_pos[1] > hy:
                if self.manager.discard_mode and event.button == 1:
                    for i, color in enumerate(GEM_COLORS.keys()):
                        x = 500 + i*int(self.gui.w*0.075)
                        if ((m_pos[0]-x)**2 + (m_pos[1]-(hy+140))**2)**0.5 < 25:
                            res = self.manager.handle_discard(color)
                            if res == "GAME_OVER": self.end_game()
                elif not self.manager.discard_mode and event.button == 1:
                    p = self.manager.players[self.manager.current_player_idx]
                    for i, c in enumerate(p.reserved_cards):
                        r = pygame.Rect(30+i*(self.gui.reserve_w+20), hy+40, self.gui.reserve_w, self.gui.reserve_h)
                        if r.collidepoint(m_pos) and self.manager.can_afford(p, c):
                            self.manager.process_purchase(p, p.reserved_cards.pop(i))

            elif not self.manager.discard_mode:
                bx = self.gui.w - 100
                for i, color in enumerate(self.manager.gem_pool.keys()):
                    y = int(self.gui.h*0.1) + i*(self.gui.chip_radius*2+15)
                    if ((m_pos[0]-bx)**2 + (m_pos[1]-y)**2)**0.5 <= self.gui.chip_radius:
                        if event.button == 1: self.manager.handle_gem_selection(color)
                        elif event.button == 3: self.manager.remove_gem_selection(color)
                
                for row, lv in enumerate(["lv3","lv2","lv1"]):
                    for col in range(len(self.manager.board[lv])):
                        r = pygame.Rect(self.gui.board_x_offset + col*(self.gui.card_w+30), int(self.gui.h*0.03) + row*(self.gui.card_h+15), self.gui.card_w, self.gui.card_h)
                        if r.collidepoint(m_pos):
                            if event.button == 1: 
                                res = self.manager.buy_board_card(lv, col)
                                if res == "GAME_OVER": self.end_game()
                            elif event.button == 3: 
                                self.manager.reserve_card(lv, col)

    def end_game(self):
        winner = max(self.manager.players, key=lambda p: p.points)
        log.save_game_record(winner.name, self.manager.players)
        saveManager.clear_save() # Delete save once someone wins
        self.game_over = True

    def render(self, m_pos):
        if self.state == "START": self.gui.draw_start_screen()
        elif self.state == "RECORDS": self.gui.draw_records_screen(log.get_records())
        elif self.state == "PLAYER_SELECT": self.gui.draw_player_select(m_pos)
        elif self.state == "GAMEPLAY":
            self.gui.draw_board(self.manager, m_pos, self.paused)
            if self.paused: self.gui.draw_pause_menu(m_pos)
            if self.game_over:
                winner = max(self.manager.players, key=lambda p: p.points)
                self.gui.draw_winner_screen(winner.name, m_pos)

if __name__ == "__main__":
    SplendorApp().run()