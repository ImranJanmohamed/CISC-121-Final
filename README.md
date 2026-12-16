# Breakout Physics Simulator

## Contributor: Imran Janmohamed

## Test the application
[Breakout Physics Simulator]([https://github.com/turna1/CISC121_W26](https://github.com/ImranJanmohamed/CISC-121-Final/blob/main/app.py))

https://github.com/ImranJanmohamed/CISC-121-Final/blob/main/app.py

## Click to watch the Demo video:

https://github.com/user-attachments/assets/a90f6908-6f07-4b9a-874c-171a944b12ac

- IMPORTANT INFORMATION / RESOURCES TO DOWNLOAD
- Download these images for the win and loss screens
- The game needs win.png and lose.png in the same folder as breakout.py
<img width="340" height="282" alt="lose" src="https://github.com/user-attachments/assets/8ee03d3f-690f-42b9-b21d-c28d22900aef" />
<img width="340" height="227" alt="win" src="https://github.com/user-attachments/assets/0306f0e0-387f-409e-af63-d51207e06b03" />


# Features

- Feature-1: Pause

  <img width="1856" height="1100" alt="Screenshot 2026-12-15 200753" src="https://github.com/user-attachments/assets/9343e013-c44b-49cb-bb42-be37a3234810" />

You can pause the game mid-game so even if the ball is moving, it will stop mid-air and stay in place until the game is resumed.

- Feature-2: Win Screen

  <img width="1852" height="1090" alt="Screenshot 2026-12-15 200742" src="https://github.com/user-attachments/assets/5c4762fc-dda2-414b-81f3-e36d4922ce45" />

When you win the game, a win screen pops up with an image that says you win.

- Feature-3: Lose Screen

  <img width="1852" height="1094" alt="Screenshot 2026-12-15 201143" src="https://github.com/user-attachments/assets/80d2a751-c278-459a-9497-2f6ffe758402" />

When you lose the game, a loss screen pops up with an image that says you lost and are a failure.


- Feature-4: Frame movement

https://github.com/user-attachments/assets/607fa67f-adaa-4bf3-8ccc-a9b31c9d07e0


This video demonstrates that while the game is paused, you can move 1 frame at a time while still being able to move the paddle. This is mostly used for testing and finding bugs but can also be used in gameplay to go slower and get to the ball on time while the game is paused.


- Feature-5: Debug Overlay

<img width="1842" height="1088" alt="Screenshot 2026-12-15 204518" src="https://github.com/user-attachments/assets/b652197a-73da-4869-b6d7-23eaa42aff70" />

<img width="1846" height="1080" alt="Screenshot 2026-12-15 204533" src="https://github.com/user-attachments/assets/83cb00ae-a042-40a3-af28-11ece8c32681" />

These 2 images show the debug overlay. While the debug overlay is on, you can see the hitbox of the ball, the speed of the ball, and the last hit block. The green square is the hitbox of the ball, the yellow rectangle is the last hit block, and the red arrow is the velocity of the ball and the direction it is heading in. As you can see in both screenshots, when the speed is 6, it is a smaller arrow than when the speed is 14.


# README:

# Breakout Physics Simulator:
It’s a game inspired by the old game “Breakout”, built in Python with Tkinter
The purpose is to make physics visible and easy to see: how velocity, bounce angles, and collisions work, shown using a debug overlay, a collision log, and a step-one-frame mode while paused
The player is also able to change the ball speed and paddle width while playing to make the game easier or more difficult



# 1: Basics of Project:

- Window: 700 x 520-pixel play area with a control panel on the right of the play area
- Bricks: 6 rows x 10 columns = 60 bricks. The top two rows (20 bricks) need two hits to break, while the other 40 need one.
- Ball: Has a radius of 8 pixels, starts at speed 6.0. (Speed can be adjusted)
- Paddle: 12 pixels tall, starts 100 pixels wide. (Width of paddle can be adjusted)
- Lives: The player has a total of 3 lives
- Score: 10 points per hit. A perfect clear is 800 points (60 bricks, plus an extra hit on the 20 top ones, so 80 hits x 10).
- Game states: ready (ball sitting on the paddle), playing, won, lost. Most of the game logic is just checking which state you're in.
- Speed: the loop runs every 16 ms, which is about 60 frames per second.


# 2: Controls and Interface:

## Launch Ball (SPACE or Button):

- Shoots the ball up from the paddle it starts on.
- This only works in the ready state. The ball leaves at 20 degrees away from straight up from the paddle. The speed is split into sideways and up/down using sin and cos. In the code, vy is negative because y increases going down the screen in Tkinter, so moving up means a negative vy in Tkinter
- In the ready state, you can set the paddle anywhere along the bottom of the play area, and the ball follows the center of the paddle so you can line up your shot. If the player loses a life, the ball returns to the paddle and re-enters the ready state so you can line up your shot once again

## Pause / Resume (P or Button):

- Freezes the ball in place and draws on screen “PAUSED (N = step)” (N = step will be explained later)
- While the game is paused, the loop skips the “update()” so the ball stays in place
- The button also switches between Pause and Resume.


## Step One Frame (N or Button):

- Advances the game exactly 1 frame while the game is paused. ONLY works while the game is paused and will not work/run until the game is paused by clicking P or the Button
- Pressing it sets step_requested = True, and on the next loop, the physics only runs once, and the flag is turned back off so it does not keep moving until the Button or N is pressed
- It is used for debugging. It lets me see collisions in slow motion, which helps me fix and clean up collisions in the game while keeping the debug overlay on. This actually helped me see that there was something wrong with the collisions and find a suitable fix for the problem (Explained later)


## Restart (R or Button):

- Starts a new game
- reset() rebuilds the bricks, resets the score and the lives, and clears the particles and returns the ball onto the paddle, placing the paddle back in the center of the canvas where the paddle was originally
- The sliders are saved separately and re-applied after reset() so they are not lost when you click restart

## Ball Speed Slider:

- Changes how fast the ball moves even while already in the air
- Tkinter's built-in Scale widget calls set_speed() every time you move it. The value arrives as a string, so it is first converted using float().
- The current speed is measured with math.hypot(vx, vy) (length of a vector or hypotenuse of a right triangle), then vx and vy are rescaled to the new speed.
- The ball keeps the same direction

## Paddle Width Slider:

- Makes the paddle larger or smaller
- It updates paddle_w, then re-checks the paddle position using set_paddle_x() so it can't stick out of the screen when it grows
- It changes the difficulty of the game. While the larger paddle is being used, it allows for a faster ball to be used, and while the paddle is smaller, it adds more difficulty because there is less space for the ball to hit the paddle.


## Paddle Controls (Mouse or Arrow Keys):

- Moves the paddle
- The mouse only moves the paddle in the x direction because I do not want the paddle to be moved vertically.
- With the arrow keys, the program keeps a set of keys currently held down and moves the paddle 9 pixels every frame while a key is held down.
- Tracking held keys, a single key press doesn't repeat smoothly, so I track which keys are held down and move the paddle every frame. The paddle is clamped (kept within the window edges) using max and min

## Side Panel: Stats and Collision Log:

- Shows score, lives, bricks left, and the latest collision message
- Every frame, draw() copies the current values into Tkinter labels.
- The log is there to explain the physics in plain words (for example, "Paddle hit at +0.45: bounce angle +27 deg"). It only keeps the latest message, so it doesn’t store the history of the collisions.

## Chart Of All Controls:

| Control | Key | What it does |
|---|---|---|
| Launch Ball | SPACE or Button | Shoots the ball from the paddle |
| Pause / Resume | P or Button | Freezes or unfreezes the game |
| Step One Frame | N or Button | Advances one frame while paused |
| Restart | R or Button | Starts a new game |
| Move Paddle | Mouse or Left / Right Arrows | Moves the paddle sideways |
| Debug Overlay | D or Checkbox | Shows hitbox, velocity, and last brick hit |
| Hit Effect | E or Checkbox | Turns the flash and particles on or off |
| Ball Speed | Slider | Changes the speed |
| Paddle Width | Slider | Changes the paddle width |



# 3: Visual Features:

Debug Overlay (D or The Checkbox): 

- Draws the hidden parts of the physics on top of the game.
- The checkbox/D key controls self.debug / if self.debug.get():, while game.last_hit stores the last brick's box
    - Green Square: The ball’s hitbox. Collisions are easier to manage when they are a square, so I only check sides and corners instead of checking each instance of a circle.
    - Red Arrow: The ball’s Velocity, drawn from the center of the ball, pointing the way it's moving (vx, vy), multiplied by 8 so it's visible
    - Yellow Rectangle: The last brick that was hit or destroyed. The data for this being hit is stored in game.last_hit.






## Hit Effects (E or Checkbox):

- A hit brick flashes bright yellow for 6 frames and 8 small particles burst out in the brick's color
- Each brick has a flash counter that counts down each frame, and draw() uses the flash color while it’s above 0
- A particle is just a list: [x, y, vx, vy, frames_left, color]. Each frame it moves, vy increases by 0.2 (gravity), and frames_left goes down.
- Particles at 0 are removed. They are drawn as squares that shrink over their 20-frame life.
- The starting speeds are random (using random.uniform), so each burst looks different
- The effect is purely visual and does not affect the physics in any way. They freeze when paused and move one frame at a time when you use the step function.
- You can also control if you see these effects with a checkbox or by clicking E

## Two-hit bricks:

- ONLY the top 2 rows are utilizing this feature. The top 2 rows are white and require 2 hits to be destroyed
- Each brick in those 2 rows has a hits counter that is lowered by 1 each time it is hit. It is removed when the counter hits 0 (Starts at count 2)
- It shows the brick color as white while hits is 2, then shows the normal color when hits is 1



# 4: The Physics:

## Velocity and Movement:

- The ball has both vertical and horizontal movement (x += vx and y +=vy)
- Vy is negative because up is backwards in Tkinter

## Speed and Direction:

- Speed is the length of the velocity arrow: math.hypot(vx, vy). Direction is the angle of that arrow
- The speed slider changes only the length of the arrow. Paddle bounces use an angle plus the speed to make a new velocity

## Paddle Bounce Angle:

- The program calculates where the ball hit the paddle as a number from -1 to +1 (From the left edge of the paddle to the right edge), then multiplies by 60 degrees
- It then sets vx = speed * sin(angle) and vy = -speed * cos(angle).
- With this in mind, it allows the player to aim the ball to different sides to hit all the targets (blocks). The ball keeps the same speed after every paddle bounce. The paddle only registers the hit from the ball when the ball is moving downwards so the ball will not get caught in the paddle

## Walls and Ceiling:

- The ball is moved back into the screen, and the direction is set with abs()
- Hitting the bottom of the screen (missing the ball) costs 1 life and resets the ball to the ready state (or triggers loss at 0 lives).

## Brick Collisions:

- When the ball overlaps with a brick, the code measures how far the ball is within the brick and chooses the one that is the smallest to tell me which side the ball came through
- The left and the right of the brick change the vx, and the top and bottom change the vy


## The Hitbox Of The Ball:

- It is a lot easier to check the collision between a rectangle and a square compared to a rectangle and a circle. A circle would need a lot more math and effort to make the collisions work.

# 5: How to run this application:

- Install Python 3. Tkinter comes with Python, so there is nothing else to install. (On some Linux systems, you may need sudo apt install python3-tk.)
- Download or clone this repository.
- Open a terminal in the project folder.
- Run python breakout.py (use python3 if python doesn't work).





# 6: Learnings:

## Bug: Ball going back up after hitting a brick:

- Sometimes when the ball hit a brick from below, it would go up instead of going back down like it was supposed to
- My first code did vy = -vy when the ball hit a brick from the top or bottom, which flips the direction of the ball. The ball moves about 6 pixels per frame, but a brick is only a few pixels thick, so the ball would often still be touching the brick on the next frame and get flipped twice, going back up instead
- It happened more with the two-hit bricks, because they will continue to stay on screen instead of getting removed after the first hit
- I was able to fix this with the help of AI with 2 parts: I set the direction on purpose with abs() (A hit on a brick’s bottom uses vy = abs(vy), which always means down), and I push the ball out of the brick so it isn’t touching on the next frame, not flipping it twice


## Sliders and buttons:

- Tkinter has a built-in Scale widget. You give it a range and a command, and it calls that function every time the slider moves.
- The slider sends its value as a string, so I had to convert it with float().
- .set() sets the starting position of the slider.
- Tkinter also has a built-in Button. I made buttons for Launch, Pause/Resume, Restart, and Step.

## Ball speed and physics:

- Speed is the length of the velocity, math.hypot(vx, vy). To change speed without changing direction, I scale vx and vy by the new speed divided by the old one.
- The paddle uses sin and cos to turn an angle into vx and vy.

## Game loop:

- The game runs about 60 frames per second using root.after(16, ...). Each frame it checks the keys, updates the physics, and redraws.
- Keeping the physics (game.update()) separate from the drawing (draw) made pause and step easy.

## First Time Learning Python:

- I have done other programming languages in the past but nothing like Python or Java
- This has been a new experience for me, and the only things I knew coming into this were the fundamentals and the theory (like loops, if, else, sorts, searches, etc.), but not the coding aspect of it all

# Test Cases:

| Test | How | Expected result |
|---|---|---|
| Launch | Press SPACE or the Launch button | Ball leaves the paddle, slightly to the right |
| Brick bounce (bug) | Hit a two-hit brick from below, several times | Ball bounces back down every time |
| Two-hit bricks | Hit a white brick once, then again | White first, then its normal color, then it breaks |
| Paddle angle | Hit the ball with the paddle's left edge, middle, and right edge | Angle changes with where it lands |
| Speed slider | Move it while the ball is moving | Ball speeds up or slows down without changing direction |
| Paddle slider | Make the paddle very wide and very small | Paddle changes size and stays inside the window |
| Pause and step | Press P, then N several times | Ball moves one frame per press, and N does nothing when not paused |
| Debug overlay | Press D | Green square, red arrow and yellow outline appear and disappear |
| Hit effects | Press E, then hit a brick | Flash and particles appear only when it's on |
| Lives | Let the ball fall three times | Lives go down to 0 and GAME OVER shows. It also shows the lose.png image |
| Win | Clear all the bricks | YOU WIN shows, and the score is 800 for a perfect clear. It also shows the win.png image |
| Restart | Press R | Bricks, score, and lives reset; slider settings stay. |





# Wins:

- I built a full working game with a control panel, sliders, buttons, and visual effects.
- I found and fixed the brick bounce bug using the debug tools I built into the game.
- I switched from Pygame to Tkinter and got it running smoothly.
- I learned Python for the first time and made something I'm proud of using some past knowledge from both Computer Science courses in the past (High School) and Physics (Up until Grade 12)

# Future Improvements:

- Show a scrolling history of collisions instead of only the latest one
- Power-ups (bigger paddle, multi-ball)
- More levels with different brick layouts
- A high score saved to a file
- Sound effects
- More accurate circle collisions (the hitbox is a square, so corners are approximate)






# Acknowledgments

I built this project with Claude. Claude wrote the code, and I directed it: I came up with the Breakout idea, chose the interactive features (sliders, buttons, debug overlay, and hit effects), tested the game, chose Tkinter and set up the Canvas, and reported the brick-bounce bug and some other small bugs, which I then fixed with help from AI. I then studied the code to understand how it works, and I wrote the lessons learned, opportunities, wins, and the written part myself.



Chat 1: building the game: [https://claude.ai/chat/da9d462f-7671-4bd2-a180-aef93023bfc6](https://claude.ai/share/e424d75b-483a-47e8-a165-22d90073ba6d)

Chat 2: fixing collisions: [https://claude.ai/chat/70035cdd-7c1c-3a28-8c8f-d10bbed8bfcb](https://claude.ai/share/0320dcc0-4f2e-44fd-9e29-f062c7f37133)

