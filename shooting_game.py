import tkinter as tk
import math
import time
import random

class ControlledBasketballGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Basketball Jump Shoot - Player Control Edition")
        
        self.width = 1100
        self.height = 750
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg="#0d1b2a", highlightthickness=0)
        self.canvas.pack()

        # 画像の読み込み
        try:
            self.player_img = tk.PhotoImage(file="player.png").subsample(2, 2)
            self.defender_img = tk.PhotoImage(file="defender.png").subsample(3, 3)
        except:
            self.player_img = None
            self.defender_img = None

        self.time_limit = 30
        self.high_score = 0
        self.reset_game()

        self._draw_stadium()
        self._setup_events()
        self._update_loop()
        self._timer_tick()

    def reset_game(self):
        self.score = 0
        self.time_left = self.time_limit
        self.is_jumping = False
        self.is_ball_flying = False
        self.game_over = False
        self.jump_start_time = 0
        self.gravity = 0.8
        
        # プレイヤー初期座標
        self.player_x = 200
        self.player_base_y = 600
        self.player_y = self.player_base_y
        self.move_speed = 8
        
        # キー入力の状態管理
        self.keys = {"a": False, "d": False}

        self.hoop_x, self.hoop_y = 900, 250
        self.def_pos = [650, 400]
        self.def_target = [650, 400]
        self.def_speed = 5

    def _setup_events(self):
        self.canvas.bind("<ButtonPress-1>", self._on_click)
        self.canvas.bind("<ButtonRelease-1>", self._release_shoot)
        
        self.root.bind("<KeyPress-a>", lambda e: self._set_key("a", True))
        self.root.bind("<KeyRelease-a>", lambda e: self._set_key("a", False))
        self.root.bind("<KeyPress-d>", lambda e: self._set_key("d", True))
        self.root.bind("<KeyRelease-d>", lambda e: self._set_key("d", False))
        
        # --- UI表示の強化 ---
        # スコアとハイスコア
        self.score_text = self.canvas.create_text(950, 50, text="SCORE: 0", fill="#e0e1dd", font=("Impact", 30))
        self.high_score_text = self.canvas.create_text(950, 100, text=f"BEST: {self.high_score}", fill="#fcab10", font=("Impact", 20))
        
        # タイマー
        self.time_text = self.canvas.create_text(550, 50, text=f"TIME: {self.time_left}", fill="#e63946", font=("Impact", 40))
        
        # パワーゲージ
        self.gauge_text = self.canvas.create_text(200, 710, text="", fill="#00ff00", font=("Arial", 18, "bold"))

        # --- 【ここを追加】操作ガイドの表示 ---
        guide_x = 50
        guide_y = 40
        self.canvas.create_text(guide_x, guide_y, text="[CONTROLS]", fill="white", font=("Impact", 18), anchor="nw")
        self.canvas.create_text(guide_x, guide_y + 35, text="A : MOVE LEFT", fill="#778da9", font=("Arial", 14, "bold"), anchor="nw")
        self.canvas.create_text(guide_x, guide_y + 65, text="D : MOVE RIGHT", fill="#778da9", font=("Arial", 14, "bold"), anchor="nw")
        self.canvas.create_text(guide_x, guide_y + 95, text="MOUSE HOLD : JUMP & POWER", fill="#fcab10", font=("Arial", 14, "bold"), anchor="nw")
        self.canvas.create_text(guide_x, guide_y + 125, text="MOUSE RELEASE : SHOOT", fill="#fcab10", font=("Arial", 14, "bold"), anchor="nw")

    def _set_key(self, key, state):
        self.keys[key] = state

    def _draw_stadium(self):
        # コート
        self.canvas.create_rectangle(0, 650, self.width, self.height, fill="#1b263b", outline="", tags="stadium")
        # ゴール
        self.canvas.create_rectangle(self.hoop_x+60, 150, self.hoop_x+80, 450, fill="#415a77", tags="stadium")
        self.board_rect = (self.hoop_x, 100, self.hoop_x+25, 300)
        self.canvas.create_rectangle(*self.board_rect, fill="white", outline="#778da9", width=4, tags="stadium")
        self.ring_line_y = self.hoop_y
        self.ring_x_start, self.ring_x_end = self.hoop_x - 80, self.hoop_x
        self.canvas.create_line(self.ring_x_start, self.ring_line_y, self.ring_x_end, self.ring_line_y, fill="#e63946", width=8, tags="stadium")

    def _on_click(self, event):
        if self.game_over:
            self.reset_game()
            self.canvas.delete("gameover_msg")
            self._timer_tick()
            return
        if self.is_ball_flying: return
        self.is_jumping = True
        self.jump_start_time = time.time()

    def _release_shoot(self, event):
        if not self.is_jumping or self.is_ball_flying or self.game_over: return
        self.is_jumping = False
        duration = time.time() - self.jump_start_time
        power_ratio = min(duration / 1.5, 1.0)
        power = 30 + (power_ratio * 40)
        self.shoot(power)

    def _timer_tick(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.canvas.itemconfig(self.time_text, text=f"TIME: {self.time_left}")
            self.root.after(1000, self._timer_tick)
        else:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.canvas.itemconfig(self.high_score_text, text=f"BEST: {self.high_score}")
            self.canvas.create_text(550, 350, text="TIME UP!\nClick to Restart", fill="white", font=("Impact", 60), justify="center", tags="gameover_msg")

    def _update_loop(self):
        if not self.game_over:
            if self.keys["a"] and self.player_x > 50:
                self.player_x -= self.move_speed
            if self.keys["d"] and self.player_x < 500:
                self.player_x += self.move_speed

            if self.is_jumping:
                duration = time.time() - self.jump_start_time
                jump_offset = abs(math.sin(duration * 2.5)) * 180
                self.player_y = self.player_base_y - jump_offset
                power_percent = int(min(duration/1.5, 1.0)*100)
                self.canvas.itemconfig(self.gauge_text, text=f"POWER: {power_percent}%")
            else:
                self.player_y = self.player_base_y
                self.canvas.itemconfig(self.gauge_text, text="")

            if abs(self.def_pos[0] - self.def_target[0]) < 10 and abs(self.def_pos[1] - self.def_target[1]) < 10:
                self.def_target = [random.randint(550, 800), random.randint(250, 550)]
            for i in range(2):
                if self.def_pos[i] < self.def_target[i]: self.def_pos[i] += self.def_speed
                else: self.def_pos[i] -= self.def_speed

        self.canvas.delete("chars")
        if self.player_img:
            self.canvas.create_image(self.player_x, self.player_y - 80, image=self.player_img, tags="chars")
        if self.defender_img:
            self.canvas.create_image(self.def_pos[0], self.def_pos[1] - 80, image=self.defender_img, tags="chars")
        
        self.root.after(20, self._update_loop)

    def shoot(self, power):
        self.is_ball_flying = True
        angle = 35 + (power / 4) 
        rad = math.radians(angle)
        vx, vy = (power * 0.55) * math.cos(rad), -(power * 0.55) * math.sin(rad)
        cx, cy = self.player_x + 30, self.player_y - 120
        ball = self.canvas.create_oval(cx-15, cy-15, cx+15, cy+15, fill="#fcab10", outline="white", width=2)

        def animate_ball(bx, by, bvx, bvy):
            bvy += self.gravity * 0.4
            bx, by = bx + bvx, by + bvy
            if self.board_rect[0] - 15 < bx < self.board_rect[0] and self.board_rect[1] < by < self.board_rect[3]:
                bx, bvx = self.board_rect[0] - 15, bvx * -0.65
            if math.sqrt((bx - self.ring_x_start)**2 + (by - self.ring_line_y)**2) < 20:
                bvx, bvy = bvx * -0.7, bvy * -0.5
            
            self.canvas.coords(ball, bx-15, by-15, bx+15, by+15)
            dx, dy = self.def_pos
            if dx-45 < bx < dx+45 and dy-140 < by < dy:
                self._effect("BLOCKED!!", "#e63946")
                self.canvas.delete(ball); self.is_ball_flying = False; return
                
            if self.ring_x_start < bx < self.ring_x_end and self.ring_line_y-15 < by < self.ring_line_y+15 and bvy > 0:
                self.score += 100
                self.canvas.itemconfig(self.score_text, text=f"SCORE: {self.score}")
                self._effect("SWISH!!", "#55a630")
                self.canvas.delete(ball); self.is_ball_flying = False; return
            
            if by > 750 or bx > 1150 or bx < -50:
                self.canvas.delete(ball); self.is_ball_flying = False; return
            self.root.after(20, lambda: animate_ball(bx, by, bvx, bvy))
        animate_ball(cx, cy, vx, vy)

    def _effect(self, txt, col):
        eff = self.canvas.create_text(550, 350, text=txt, font=("Impact", 70), fill=col)
        def fade(n):
            if n > 0: self.canvas.move(eff, 0, -2); self.root.after(30, lambda: fade(n-1))
            else: self.canvas.delete(eff)
        fade(30)

if __name__ == "__main__":
    ControlledBasketballGame().root.mainloop()