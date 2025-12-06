import tkinter as tk
import random

# Set a new fixed window size, larger than the original
W, H = 900, 450
GY = int(H * 0.8) # Ground Y
D = int(H * (40/300)) # Dino size
C_W = int(W * (25/600)) # Cactus Width
C_H = int(H * (50/300)) # Cactus Height
GRAVITY = 2 # Keep gravity simple
JUMP = int(H * (-25/300)) # Scale jump based on new height

class Game:
    def __init__(self, root):
        self.r = root
        # Set the window size and prevent resizing
        self.r.geometry(f"{W}x{H}")
        self.r.resizable(False, False)

        self.c = tk.Canvas(root, width=W, height=H, bg="#70c5ce") # Sky blue background
        self.c.pack()

        # Ground
        self.c.create_rectangle(0, GY, W, H, fill="#d2b48c", outline="#d2b48c") # Sand color

        # Dino (position scaled by a factor)
        dino_x_pos = int(W * (60 / 600))
        self.dino = self.c.create_rectangle(dino_x_pos, GY - D, dino_x_pos + D, GY, fill="#ff8c00", outline="#ff8c00")

        # State
        self.vy = 0
        self.ground = True
        self.run = True
        self.obs = []
        self.score = 0
        score_font_size = int(H * (16 / 300))
        self.txt = self.c.create_text(15, 15, anchor="nw", text="Score : 0", font=("Arial", score_font_size, "bold"), fill="white")

        # Controls
        root.bind("<space>", self.jump)
        root.bind("<Up>", self.jump)
        self.c.bind("<Button-1>", self.check_click)

        # Start
        self.loop()
        self.spawn()

    def jump(self, e=None):
        if self.ground and self.run:
            self.vy = JUMP
            self.ground = False

    def check_click(self, e):
        x1, y1, x2, y2 = self.c.coords(self.dino)
        if x1 < e.x < x2 and y1 < e.y < y2:
            self.jump()

    def spawn(self):
        if self.run:
            x = W + 20
            # Randomly choose a cactus type
            cactus_type = random.randint(1, 3)
            if cactus_type == 1:
                # Standard cactus
                c_w, c_h = C_W, C_H
            elif cactus_type == 2:
                # Tall, thin cactus
                c_w, c_h = int(C_W * 0.7), int(C_H * 1.4)
            else:
                # Short, wide cactus
                c_w, c_h = int(C_W * 1.6), int(C_H * 0.7)

            self.obs.append(self.c.create_rectangle(x, GY - c_h, x + c_w, GY, fill="#228B22", outline="#228B22"))
            self.r.after(random.randint(1300, 2000), self.spawn)

    def loop(self):
        if not self.run:
            return

        # Gravity
        self.vy += GRAVITY
        x1, y1, x2, _ = self.c.coords(self.dino)
        ny = min(GY - D, y1 + self.vy)
        self.c.coords(self.dino, x1, ny, x2, ny + D)

        if ny == GY - D:
            self.vy = 0
            self.ground = True

        # Obstacles
        speed = 10 + self.score // 5
        for o in self.obs[:]:
            self.c.move(o, -speed, 0)
            ox1, oy1, ox2, oy2 = self.c.coords(o)
            if ox2 < 0:
                self.c.delete(o)
                self.obs.remove(o)
                self.update_score()
            if not (x2 < ox1 or x1 > ox2 or ny + D < oy1 or ny > oy2):
                return self.game_over()

        self.r.after(30, self.loop)

    def update_score(self):
        self.score += 1
        self.c.itemconfig(self.txt, text=f"Score : {self.score}")

    def game_over(self):
        self.run = False
        # Create a semi-transparent overlay
        self.c.create_rectangle(0, 0, W, H, fill="gray50", stipple="gray50", outline="")
        # Display Game Over text
        font_size_game_over = int(H * (40 / 300))
        font_size_score = int(H * (20 / 300))
        self.c.create_text(W // 2, H // 2 - int(H * 0.1), text="Game Over", fill="#8B0000",
                           font=("Arial", font_size_game_over, "bold"))
        self.c.create_text(W // 2, H // 2 + int(H * 0.05), text=f"Score : {self.score}",
                           font=("Arial", font_size_score, "bold"), fill="white")
        
        button_font_size = int(H * (12/300))
        button = tk.Button(self.r, text="Play Again", command=self.restart, font=("Arial", button_font_size),
                  bg="#ff8c00", fg="white", relief="flat", padx=15, pady=8)
        
        # Place button on canvas to center it properly
        self.c.create_window(W // 2, H // 2 + int(H*0.25), window=button)

    def restart(self):
        # Destroy all widgets and restart the game
        for w in self.r.winfo_children():
            w.destroy()
        Game(self.r)

root = tk.Tk()
root.title("Dino Runner")
Game(root)
root.mainloop()