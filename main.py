import os
import time
import keyboard
import random

# Direction constants (row, col)
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

def clear_terminal():
    # For Windows
    if os.name == 'nt':
        _ = os.system('cls')
    # For macOS and Linux
    else:
        _ = os.system('clear')

def hide_cursor():
    """Hide the terminal cursor"""
    print('\033[?25l', end='')

def show_cursor():
    """Show the terminal cursor"""
    print('\033[?25h', end='')

def reset_cursor():
    """Move cursor to home position without clearing"""
    print('\033[H', end='')

class Snake():
    def __init__(self, init_body, init_direction):
        self.body = init_body
        self.direction = init_direction

    def take_step(self, position):
        self.body = self.body[1:] + [position]

    def set_direction(self, DIRECTION):
        # Prevent reversing direction
        opposite = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
        if DIRECTION != opposite.get(self.direction):
            self.direction = DIRECTION

    def head(self):
        return self.body[-1]
    
    def grow(self, position):
        """Add new position without removing tail"""
        self.body.append(position)

class Apple():
    def __init__(self, position):
        self.position = position

class Game():
    def __init__(self, height, width):
        self.height = height
        self.width = width
        self.snake = Snake([(5, 5), (5, 6), (5, 7), (5, 8)], RIGHT)
        self.apple = None
        self.score = 0
        self.game_over = False
        self.paused = False
        self.move_timer = 0.0  # Accumulator for movement timing
        self.move_interval = 0.15  # Time between moves in seconds
        self.last_pause_time = 0.0
        self.last_restart_time = 0.0
        self.spawn_apple()
    
    def spawn_apple(self):
        """Spawn apple at random position not occupied by snake"""
        while True:
            pos = (random.randint(0, self.height - 1), random.randint(0, self.width - 1))
            if pos not in self.snake.body:
                self.apple = Apple(pos)
                break
    
    def board_matrix(self):
        matrix = [[" " for _ in range(self.width)] for _ in range(self.height)]
        return matrix
    
    def render(self):
        reset_cursor()
        matrix = self.board_matrix()
        
        # Draw snake
        for i, body in enumerate(self.snake.body):
            row, col = body
            if 0 <= row < self.height and 0 <= col < self.width:
                if i != len(self.snake.body) - 1:
                    matrix[row][col] = "●"  # Solid circle for body
                else:
                    matrix[row][col] = "◆"  # Diamond for head
        
        # Draw apple
        if self.apple:
            row, col = self.apple.position
            if 0 <= row < self.height and 0 <= col < self.width:
                matrix[row][col] = "◉"  # Fisheye for apple

        # Build entire frame as a string buffer
        output = []
        
        # Display score in top right
        score_text = f"Score: {self.score}"
        output.append(" " * (self.width - len(score_text) + 2) + score_text)
        
        # Display board with box-drawing characters
        output.append("┌" + "─" * self.width + "┐")
        for row in matrix:
            line = "│" + "".join(row) + "│"
            output.append(line)
        output.append("└" + "─" * self.width + "┘")
        
        # Display controls
        output.append("\nControls: Arrow Keys/WASD to move | P to pause | Q to quit")
        output.append(f"Speed: {1/self.move_interval:.1f} moves/sec")
        
        if self.paused:
            output.append("\n*** PAUSED - Press P to resume ***")
        
        if self.game_over:
            output.append(f"\n*** GAME OVER! Final Score: {self.score} ***")
            output.append("Press R to restart or Q to quit")
        
        # Add extra blank lines to cover previous content
        output.append("\n" * 3)
        
        # Print entire frame at once
        print("\n".join(output), end='', flush=True)

    def check_collision(self, position):
        """Check if position causes collision with self"""
        row, col = position
        
        # Check self collision (only after wrapping)
        if position in self.snake.body:
            return True
        
        return False

    def update(self, delta_time):
        """Update game state based on elapsed time"""
        if self.game_over or self.paused:
            return
        
        # Accumulate time
        self.move_timer += delta_time
        
        # Only move when enough time has passed
        if self.move_timer >= self.move_interval:
            self.move_timer -= self.move_interval  # Keep remainder for smooth timing
            
            # Calculate next head position
            head_row, head_col = self.snake.head()
            dir_row, dir_col = self.snake.direction
            new_head_row = head_row + dir_row
            new_head_col = head_col + dir_col
            
            # Wrap around boundaries
            new_head_row = new_head_row % self.height
            new_head_col = new_head_col % self.width
            
            new_head = (new_head_row, new_head_col)
            
            # Check collision (only with self now)
            if self.check_collision(new_head):
                self.game_over = True
                return
            
            # Check if apple eaten
            if new_head == self.apple.position:
                self.snake.grow(new_head)
                self.score += 10
                self.spawn_apple()
                # Optional: speed up game as score increases
                # self.move_interval = max(0.05, 0.15 - (self.score / 1000))
            else:
                self.snake.take_step(new_head)

    def handle_input(self, current_time):
        """Handle keyboard input with time-based debouncing"""
        if keyboard.is_pressed('up') or keyboard.is_pressed('w'):
            self.snake.set_direction(UP)
        elif keyboard.is_pressed('down') or keyboard.is_pressed('s'):
            self.snake.set_direction(DOWN)
        elif keyboard.is_pressed('left') or keyboard.is_pressed('a'):
            self.snake.set_direction(LEFT)
        elif keyboard.is_pressed('right') or keyboard.is_pressed('d'):
            self.snake.set_direction(RIGHT)
        elif keyboard.is_pressed('p'):
            if current_time - self.last_pause_time > 0.3:  # 300ms debounce
                self.paused = not self.paused
                self.last_pause_time = current_time
        elif keyboard.is_pressed('q'):
            return False
        elif self.game_over and keyboard.is_pressed('r'):
            if current_time - self.last_restart_time > 0.3:  # 300ms debounce
                self.__init__(self.height, self.width)
                self.last_restart_time = current_time
        
        return True

    def run(self):
        """Main game loop with delta time"""
        # Initial setup
        clear_terminal()
        hide_cursor()
        
        running = True
        last_time = time.time()
        render_timer = 0.0
        render_interval = 0.033  # ~30 FPS for rendering
        
        try:
            while running:
                # Calculate delta time
                current_time = time.time()
                delta_time = current_time - last_time
                last_time = current_time
                
                # Handle input every frame
                running = self.handle_input(current_time)
                if not running:
                    break
                
                # Update game logic with delta time
                self.update(delta_time)
                
                # Render at fixed interval
                render_timer += delta_time
                if render_timer >= render_interval:
                    self.render()
                    render_timer -= render_interval
                
                # Small sleep to prevent CPU spinning
                time.sleep(0.001)
        finally:
            # Always show cursor on exit
            show_cursor()

def show_menu():
    """Display main menu"""
    clear_terminal()
    print("=" * 40)
    print(" " * 12 + "SNAKE GAME")
    print("=" * 40)
    print("\n")
    print("Instructions:")
    print("  • Eat apples (@) to grow and score points")
    print("  • Snake wraps around edges to opposite side")
    print("  • Don't hit yourself!")
    print("  • Use Arrow Keys or WASD to move")
    print("  • Press P to pause")
    print("  • Press Q to quit")
    print("\n")
    print("Press ENTER to start...")
    print("Press Q to quit")
    print("\n")
    
    while True:
        if keyboard.is_pressed('enter'):
            return True
        elif keyboard.is_pressed('q'):
            return False
        time.sleep(0.1)

def main():
    """Main program entry point"""
    try:
        if show_menu():
            time.sleep(0.3)  # Brief pause after menu
            game = Game(20, 40)
            game.run()
        
        clear_terminal()
        show_cursor()
        print("Thanks for playing!")
    except KeyboardInterrupt:
        clear_terminal()
        show_cursor()
        print("\nThanks for playing!")
    except Exception as e:
        show_cursor()
        raise e

if __name__ == "__main__":
    main()