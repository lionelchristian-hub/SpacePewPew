import tkinter as tk
import random

# Game Constants
WIDTH = 600
HEIGHT = 400
PLAYER_SPEED = 20
ALIEN_SPEED = -30
BULLET_SPEED = -10
ALIEN_DROP_SPEED = 5

class Entity:
    """Base class for all game objects."""
    def __init__(self, canvas, x, y, color, size):
        self.canvas = canvas
        self.size = size
        self.shape = self.canvas.create_rectangle(x, y, x + size, y + size, fill=color)

    def move(self, dx, dy):
        self.canvas.move(self.shape, dx, dy)

    def position(self):
        return self.canvas.coords(self.shape)

    def delete(self):
        self.canvas.delete(self.shape)

class Player(Entity):
    def __init__(self, canvas):
        # Corrected the call to super and the dunder init
        super().__init__(canvas, WIDTH // 2, HEIGHT - 40, "blue", 30)

    def move_left(self):
        if self.position()[0] > 0:
            self.move(-PLAYER_SPEED, 0)

    def move_right(self):
        if self.position()[2] < WIDTH:
            self.move(PLAYER_SPEED, 0)

class Alien(Entity):
    def __init__(self, canvas, x, y):
        super().__init__(canvas, x, y, "green", 20)

class Bullet(Entity):
    def __init__(self, canvas, x, y):
        super().__init__(canvas, x, y, "red", 5)

    def move_up(self):
        self.move(0, BULLET_SPEED)

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Space Invaders")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
        self.canvas.pack()
        
        # Game State
        self.aliens = []
        self.bullets = []
        self.score = 0
        self.game_over_flag = False
        
        # Initialize Player and Score UI
        self.player = Player(self.canvas)
        self.score_text = self.canvas.create_text(50, 20, text=f"Score: {self.score}", fill="white", font=("Arial", 12))

        # Controls
        self.root.bind("<Left>", lambda e: self.player.move_left())
        self.root.bind("<Right>", lambda e: self.player.move_right())
        self.root.bind("<space>", lambda e: self.shoot_bullet())

        self.update()

    def spawn_alien(self):
        if random.random() < 0.05: 
            x = random.randint(0, WIDTH - 20)
            alien = Alien(self.canvas, x, 0)
            self.aliens.append(alien)

    def shoot_bullet(self):
        if not self.game_over_flag:
            pos = self.player.position()
            # pos = [x1, y1, x2, y2]
            bullet = Bullet(self.canvas, pos[0] + 12, pos[1] - 10)
            self.bullets.append(bullet)

    def update(self):
        if not self.game_over_flag:
            self.spawn_alien()
            self.move_bullets()
            self.move_aliens()
            self.check_collisions()
            self.check_game_over()
            self.root.after(50, self.update)

    def move_bullets(self):
        for bullet in self.bullets[:]:
            bullet.move_up()
            pos = bullet.position()
            if pos[1] < 0:
                bullet.delete()
                self.bullets.remove(bullet)

    def move_aliens(self):
        for alien in self.aliens[:]:
            alien.move(0, ALIEN_DROP_SPEED)

    def check_collisions(self):
        # Bullet vs Alien
        for bullet in self.bullets[:]:
            bx1, by1, bx2, by2 = bullet.position()
            for alien in self.aliens[:]:
                ax1, ay1, ax2, ay2 = alien.position()
                # Overlap logic
                if bx2 > ax1 and bx1 < ax2 and by1 < ay2 and by2 > ay1:
                    bullet.delete()
                    alien.delete()
                    if bullet in self.bullets: self.bullets.remove(bullet)
                    if alien in self.aliens: self.aliens.remove(alien)
                    
                    self.score += 1
                    self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                    break

        # Alien vs Player
        px1, py1, px2, py2 = self.player.position()
        for alien in self.aliens[:]:
            ax1, ay1, ax2, ay2 = alien.position()
            if px2 > ax1 and px1 < ax2 and py2 > ay1 and py1 < ay2:
                self.game_over()

    def check_game_over(self):
        for alien in self.aliens:
            if alien.position()[1] >= HEIGHT:
                self.game_over()
                return

    def game_over(self):
        self.game_over_flag = True
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2, text="GAME OVER", fill="red", font=("Arial", 30, "bold"))
        
        self.restart_button = tk.Button(self.root, text="Restart", command=self.reset_game)
        self.restart_button.place(x=WIDTH//2 - 30, y=HEIGHT//2 + 40)

    def reset_game(self):
        self.restart_button.destroy()
        self.canvas.delete("all")
        self.aliens.clear()
        self.bullets.clear()
        self.score = 0
        self.game_over_flag = False
        
        # Re-initialize
        self.player = Player(self.canvas)
        self.score_text = self.canvas.create_text(50, 20, text=f"Score: {self.score}", fill="white", font=("Arial", 12))
        self.update()

if __name__ == "__main__":
    root = tk.Tk()
    game = Game(root)
    root.mainloop()
  