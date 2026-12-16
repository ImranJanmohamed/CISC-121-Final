"""Breakout Physics Simulator (Tkinter version).

No installs needed: Tkinter ships with Python.
Keep win.png and lose.png in the same folder as this file.

Keyboard
    Left/Right arrows or mouse : move paddle
    SPACE : launch ball      P : pause/resume      N : step one frame (when paused)
    D     : debug overlay    E : hit effects on/off    R : restart
"""
import math
import os
import random
import tkinter as tk

# ----------------------------------------------------------------------
# Constants (change these to tweak the game)
# ----------------------------------------------------------------------
W, H = 700, 520            # size of the play area in pixels
FRAME_MS = 16              # time between frames (~60 frames per second)
ROW_COLORS = ["#e74c3c", "#e67e22", "#f1c40f", "#2ecc71", "#3498db", "#9b59b6"]
HERE = os.path.dirname(os.path.abspath(__file__))   # folder this file lives in


# ----------------------------------------------------------------------
# Brick: just a box that remembers how many hits it can still take
# ----------------------------------------------------------------------
class Brick:
    def __init__(self, x1, y1, x2, y2, hits, color):
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2
        self.hits = hits
        self.color = color
        self.flash = 0          # frames left to show the hit flash (0 = no flash)

    def box(self):
        return (self.x1, self.y1, self.x2, self.y2)


def make_bricks(rows=6, cols=10):
    """Create the grid of bricks."""
    margin, gap, top, height = 25, 5, 50, 22
    width = (W - 2 * margin - (cols - 1) * gap) / cols
    bricks = []
    for row in range(rows):
        for col in range(cols):
            x1 = margin + col * (width + gap)
            y1 = top + row * (height + gap)
            hits = 2 if row < 2 else 1          # top two rows need 2 hits
            bricks.append(Brick(x1, y1, x1 + width, y1 + height, hits, ROW_COLORS[row]))
    return bricks


def overlap(a, b):
    """True if boxes a and b (x1, y1, x2, y2) touch each other."""
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


# ----------------------------------------------------------------------
# Game logic (no Tkinter here)
# ----------------------------------------------------------------------
class Game:
    def __init__(self):
        self.radius = 8
        self.paddle_w = 100
        self.paddle_h = 12
        self.speed = 6.0
        self.effects_on = True                  # the App copies the checkbox value into this
        self.reset()

    def reset(self):
        """Start a fresh game."""
        self.paddle_x = W / 2                   # x of the paddle's center
        self.paddle_y = H - 35
        self.bricks = make_bricks()
        self.score = 0
        self.lives = 3
        self.state = "ready"                    # ready, playing, won, lost
        self.last_hit = None                    # box of the last brick hit (debug view)
        self.particles = []                     # little pieces that fly out of a hit brick
        self.log = "Press SPACE or Launch to start."
        self.put_ball_on_paddle()

    def put_ball_on_paddle(self):
        self.x = self.paddle_x
        self.y = self.paddle_y - self.paddle_h / 2 - self.radius
        self.vx = 0.0
        self.vy = 0.0

    # ---- controls ----------------------------------------------------
    def launch(self):
        if self.state == "ready":
            angle = math.radians(20)            # slightly to the right
            self.vx = self.speed * math.sin(angle)
            self.vy = -self.speed * math.cos(angle)   # negative = up
            self.state = "playing"
            self.log = "Ball launched."

    def set_speed(self, value):
        """Change the speed but keep the direction."""
        self.speed = float(value)
        length = math.hypot(self.vx, self.vy)
        if length > 0:
            self.vx *= self.speed / length
            self.vy *= self.speed / length

    def set_paddle_width(self, value):
        self.paddle_w = float(value)
        self.set_paddle_x(self.paddle_x)        # re-clamp so it stays on screen

    def set_paddle_x(self, x):
        half = self.paddle_w / 2
        self.paddle_x = max(half, min(W - half, x))   # keep inside the walls

    # ---- boxes used for collisions ------------------------------------
    def paddle_box(self):
        hw, hh = self.paddle_w / 2, self.paddle_h / 2
        return (self.paddle_x - hw, self.paddle_y - hh,
                self.paddle_x + hw, self.paddle_y + hh)

    def ball_box(self):
        r = self.radius
        return (self.x - r, self.y - r, self.x + r, self.y + r)

    # ---- one step of physics ------------------------------------------
    def update(self):
        self.update_effects()                   # flashes and particles move every frame
        if self.state == "ready":
            self.put_ball_on_paddle()           # ball follows the paddle
            return
        if self.state != "playing":
            return

        # 1. move the ball
        self.x += self.vx
        self.y += self.vy

        # 2. bounce off the walls and ceiling
        self.wall_bounce()

        # 3. ball fell below the screen -> lose a life
        if self.y - self.radius > H:
            self.lives -= 1
            self.state = "lost" if self.lives <= 0 else "ready"
            self.log = "Game over." if self.lives <= 0 else "Ball lost!"
            self.put_ball_on_paddle()
            return

        # 4. other collisions
        self.paddle_bounce()
        self.brick_bounce()

        # 5. win check
        if not self.bricks:
            self.state = "won"
            self.log = "All bricks cleared!"

    def wall_bounce(self):
        r = self.radius
        if self.x - r < 0:
            self.x = r
            self.vx = abs(self.vx)              # abs() = always go right
            self.log = "Hit left wall: ball now moves right."
        elif self.x + r > W:
            self.x = W - r
            self.vx = -abs(self.vx)             # always go left
            self.log = "Hit right wall: ball now moves left."
        if self.y - r < 0:
            self.y = r
            self.vy = abs(self.vy)              # always go down
            self.log = "Hit ceiling: ball now moves down."

    def paddle_bounce(self):
        # only bounce if the ball is moving down (prevents sticking to the paddle)
        if self.vy > 0 and overlap(self.ball_box(), self.paddle_box()):
            # where on the paddle? -1 = left edge, 0 = middle, +1 = right edge
            offset = (self.x - self.paddle_x) / (self.paddle_w / 2)
            offset = max(-1.0, min(1.0, offset))
            angle = offset * math.radians(60)   # edges send the ball at 60 degrees
            self.vx = self.speed * math.sin(angle)
            self.vy = -self.speed * math.cos(angle)
            self.y = self.paddle_box()[1] - self.radius   # sit on top of the paddle
            self.log = f"Paddle hit at {offset:+.2f}: bounce angle {math.degrees(angle):+.0f} deg."

    def brick_bounce(self):
        ball = self.ball_box()
        for brick in self.bricks:
            if not overlap(ball, brick.box()):
                continue

            # How far the ball has pushed into the brick from each side.
            # The smallest push tells us which side we actually hit.
            pushes = {
                "left":   ball[2] - brick.x1,   # ball's right edge past brick's left edge
                "right":  brick.x2 - ball[0],
                "top":    ball[3] - brick.y1,
                "bottom": brick.y2 - ball[1],
            }
            side = min(pushes, key=pushes.get)
            push = pushes[side]

            # THE FIX: set the direction with abs() instead of flipping (-vy), and move
            # the ball out of the brick. Before, the ball could stay inside the brick
            # (or touch the next brick) and get flipped a second time, sending it
            # back up. With abs() the direction can never be flipped twice.
            if side == "left":
                self.x -= push
                self.vx = -abs(self.vx)         # go left
            elif side == "right":
                self.x += push
                self.vx = abs(self.vx)          # go right
            elif side == "top":
                self.y -= push
                self.vy = -abs(self.vy)         # go up (hit the brick's top)
            else:  # "bottom"
                self.y += push
                self.vy = abs(self.vy)          # go down (hit the brick's underside)

            # damage the brick
            brick.hits -= 1
            self.score += 10
            self.last_hit = brick.box()
            if self.effects_on:
                brick.flash = 6                 # flash for 6 frames
                self.spawn_particles(brick)
            if brick.hits <= 0:
                self.bricks.remove(brick)
            self.log = f"Hit brick's {side} side: ball pushed out and bounced."
            break                               # handle one brick per frame

    # ---- hit effects (purely visual, they don't change the physics) ------
    def spawn_particles(self, brick):
        """Make a small burst of particles where the ball hit the brick."""
        for _ in range(8):
            # each particle is a list: [x, y, vx, vy, frames_left, color]
            self.particles.append([self.x, self.y,
                                   random.uniform(-3, 3),     # random sideways speed
                                   random.uniform(-3, 1),     # random up/down speed
                                   20,                        # lives for 20 frames
                                   brick.color])

    def update_effects(self):
        """Move the particles and count down the brick flashes (once per frame)."""
        for p in self.particles:
            p[0] += p[2]                        # x += vx
            p[1] += p[3]                        # y += vy
            p[3] += 0.2                         # a bit of gravity pulls them down
            p[4] -= 1                           # one frame closer to disappearing
        # keep only the particles that still have life left
        self.particles = [p for p in self.particles if p[4] > 0]

        for brick in self.bricks:
            if brick.flash > 0:
                brick.flash -= 1


# ----------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------
def load_image(filename):
    """Load a PNG from this file's folder. Returns None if it can't be loaded."""
    try:
        return tk.PhotoImage(file=os.path.join(HERE, filename))
    except tk.TclError:
        return None                             # game still works, just without the picture


class App:
    def __init__(self, root):
        self.root = root
        root.title("Breakout Physics Simulator")
        root.resizable(False, False)

        self.game = Game()
        self.paused = False
        self.step_requested = False
        self.debug = tk.BooleanVar(value=False)
        self.effects = tk.BooleanVar(value=True)    # tied to the hit effects checkbox
        self.keys_down = set()                  # arrow keys currently held

        # Win / lose pictures (must be stored on self, or Tkinter throws them away)
        self.win_img = load_image("win.png")
        self.lose_img = load_image("lose.png")

        self.canvas = tk.Canvas(root, width=W, height=H, bg="#12121c", highlightthickness=0)
        self.canvas.grid(row=0, column=0)

        self.build_panel()
        self.bind_events()
        self.canvas.focus_set()                 # so key presses go to the game
        self.tick()                             # start the game loop

    def build_panel(self):
        """The side panel with buttons, sliders, stats and log."""
        panel = tk.Frame(self.root, padx=12, pady=12, width=230)
        panel.grid(row=0, column=1, sticky="ns")
        tk.Label(panel, text="Controls", font=("Arial", 14, "bold")).pack(anchor="w")

        # takefocus=0 keeps the keyboard focus on the game, not on the widgets
        tk.Button(panel, text="Launch ball (SPACE)", width=22, takefocus=0,
                  command=self.game.launch).pack(pady=2)
        self.pause_btn = tk.Button(panel, text="Pause (P)", width=22, takefocus=0,
                                   command=self.toggle_pause)
        self.pause_btn.pack(pady=2)
        tk.Button(panel, text="Step one frame (N)", width=22, takefocus=0,
                  command=self.step).pack(pady=2)
        tk.Button(panel, text="Restart (R)", width=22, takefocus=0,
                  command=self.restart).pack(pady=2)

        tk.Label(panel, text="Ball speed").pack(anchor="w", pady=(10, 0))
        self.speed_scale = tk.Scale(panel, from_=2, to=14, resolution=0.5,
                                    orient="horizontal", length=200, takefocus=0,
                                    command=self.game.set_speed)
        self.speed_scale.set(self.game.speed)
        self.speed_scale.pack()

        tk.Label(panel, text="Paddle width").pack(anchor="w")
        self.paddle_scale = tk.Scale(panel, from_=40, to=220, orient="horizontal",
                                     length=200, takefocus=0,
                                     command=self.game.set_paddle_width)
        self.paddle_scale.set(self.game.paddle_w)
        self.paddle_scale.pack()

        tk.Checkbutton(panel, text="Debug overlay (D)", takefocus=0,
                       variable=self.debug).pack(anchor="w", pady=6)

        # Checkbox for the hit effects (flash + particles)
        tk.Checkbutton(panel, text="Hit effects (E)", takefocus=0,
                       variable=self.effects).pack(anchor="w")

        self.stats = tk.Label(panel, text="", font=("Arial", 12, "bold"), justify="left")
        self.stats.pack(anchor="w", pady=(8, 2))
        tk.Label(panel, text="Collision log:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.log_label = tk.Label(panel, text="", wraplength=200, justify="left", fg="#2c3e50")
        self.log_label.pack(anchor="w")

    def bind_events(self):
        """Connect keyboard and mouse to actions."""
        r = self.root
        r.bind("<KeyPress>", lambda e: self.keys_down.add(e.keysym))
        r.bind("<KeyRelease>", lambda e: self.keys_down.discard(e.keysym))
        r.bind("<space>", lambda e: self.game.launch())
        r.bind("p", lambda e: self.toggle_pause())
        r.bind("n", lambda e: self.step())
        r.bind("d", lambda e: self.debug.set(not self.debug.get()))
        r.bind("e", lambda e: self.effects.set(not self.effects.get()))
        r.bind("r", lambda e: self.restart())
        self.canvas.bind("<Motion>", lambda e: self.game.set_paddle_x(e.x))
        self.canvas.bind("<Button-1>", lambda e: self.canvas.focus_set())

    # ---- actions ------------------------------------------------------
    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.config(text="Resume (P)" if self.paused else "Pause (P)")

    def step(self):
        if self.paused:                         # stepping only makes sense while paused
            self.step_requested = True

    def restart(self):
        self.game.reset()                       # also clears the particles
        # reset() uses default values, so re-apply the slider settings
        self.game.set_speed(self.speed_scale.get())
        self.game.set_paddle_width(self.paddle_scale.get())

    # ---- game loop ----------------------------------------------------
    def tick(self):
        """Runs ~60 times per second: input -> physics -> draw."""
        g = self.game

        # move paddle with arrow keys
        if "Left" in self.keys_down:
            g.set_paddle_x(g.paddle_x - 9)
        if "Right" in self.keys_down:
            g.set_paddle_x(g.paddle_x + 9)

        # the Game has no Tkinter, so copy the checkbox value into it each frame
        g.effects_on = self.effects.get()

        # run physics unless paused (or a single step was requested)
        if not self.paused or self.step_requested:
            g.update()
            self.step_requested = False

        self.draw()
        self.root.after(FRAME_MS, self.tick)    # schedule the next frame

    def draw_end_screen(self, image, text, color):
        """Show a picture in the middle of the play area with a message under it."""
        c = self.canvas
        if image is None:                       # picture missing: just show the text
            c.create_text(W / 2, H / 2, text=text, fill=color, font=("Arial", 32, "bold"))
            return
        cy = H / 2 - 25                         # picture center (a bit above the middle)
        c.create_image(W / 2, cy, image=image)
        c.create_text(W / 2, cy + image.height() / 2 + 30, text=text,
                      fill=color, font=("Arial", 28, "bold"))

    def draw(self):
        g, c = self.game, self.canvas
        c.delete("all")                         # clear the previous frame

        # bricks (2-hit bricks are white until they have been hit once)
        for brick in g.bricks:
            color = brick.color if brick.hits == 1 else "#ffffff"
            if brick.flash > 0:
                color = "#ffff99"               # bright flash right after a hit
            c.create_rectangle(*brick.box(), fill=color, outline="#12121c", width=2)

        # particles (they shrink as they run out of life)
        for x, y, vx, vy, life, color in g.particles:
            size = life / 6
            c.create_rectangle(x - size, y - size, x + size, y + size,
                               fill=color, outline="")

        # paddle and ball
        c.create_rectangle(*g.paddle_box(), fill="#ecf0f1", outline="")
        r = g.radius
        c.create_oval(g.x - r, g.y - r, g.x + r, g.y + r, fill="white", outline="")

        # debug overlay: hitbox, velocity arrow, last brick hit
        if self.debug.get():
            c.create_rectangle(*g.ball_box(), outline="#00ff78")
            c.create_line(g.x, g.y, g.x + g.vx * 8, g.y + g.vy * 8,
                          fill="#ff5050", width=2, arrow="last")
            if g.last_hit:
                c.create_rectangle(*g.last_hit, outline="#ffff00", width=2)

        # messages
        if self.paused:
            c.create_text(W / 2, H / 2, text="PAUSED  (N = step)",
                          fill="white", font=("Arial", 22))
        if g.state == "won":
            self.draw_end_screen(self.win_img, "YOU WIN!  Press R", "#2ecc71")
        elif g.state == "lost":
            self.draw_end_screen(self.lose_img, "GAME OVER  Press R", "#e74c3c")

        # side panel text
        self.stats.config(text=f"Score: {g.score}\nLives: {g.lives}\nBricks left: {len(g.bricks)}")
        self.log_label.config(text=g.log)


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
