"""A small Breakout game built with Python's turtle graphics."""

import turtle


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 16
BALL_RADIUS = 7
BRICK_WIDTH = 58
BRICK_HEIGHT = 18
BRICK_COLUMNS = 10
BRICK_ROWS = 5
STARTING_LIVES = 3
FRAME_DELAY = 16


class Breakout:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.title("Breakout")
        self.screen.bgcolor("#101820")
        self.screen.tracer(0)

        self.paddle = turtle.Turtle()
        self.paddle.shape("square")
        self.paddle.shapesize(
            stretch_wid=PADDLE_HEIGHT / 20,
            stretch_len=PADDLE_WIDTH / 20,
        )
        self.paddle.color("#f4f4f4")
        self.paddle.penup()
        self.paddle.goto(0, -250)

        self.ball = turtle.Turtle()
        self.ball.shape("circle")
        self.ball.shapesize(stretch_wid=0.7, stretch_len=0.7)
        self.ball.color("#ffd166")
        self.ball.penup()

        self.hud = turtle.Turtle()
        self.hud.hideturtle()
        self.hud.penup()
        self.hud.color("#f4f4f4")

        self.bricks = []
        self.score = 0
        self.lives = STARTING_LIVES
        self.state = "ready"
        self.message = "Press SPACE to launch"
        self.vx = 0
        self.vy = 0

        self._create_bricks()
        self._attach_controls()
        self._reset_ball()
        self._draw_hud()
        self.screen.update()

    def _attach_controls(self):
        self.screen.onkeypress(self._move_left, "Left")
        self.screen.onkeypress(self._move_right, "Right")
        self.screen.onkeypress(self._launch, "space")
        self.screen.onkeypress(self._restart, "r")
        self.screen.listen()

    def _create_bricks(self):
        colors = ["#ef476f", "#f78c6b", "#ffd166", "#06d6a0", "#118ab2"]
        first_x = -((BRICK_COLUMNS - 1) * 70) / 2
        first_y = 220

        for row in range(BRICK_ROWS):
            for column in range(BRICK_COLUMNS):
                brick = turtle.Turtle()
                brick.shape("square")
                brick.shapesize(stretch_wid=BRICK_HEIGHT / 20, stretch_len=BRICK_WIDTH / 20)
                brick.color(colors[row])
                brick.penup()
                brick.goto(first_x + column * 70, first_y - row * 28)
                self.bricks.append(brick)

    def _reset_ball(self):
        self.ball.goto(self.paddle.xcor(), self.paddle.ycor() + 24)
        self.vx = 0
        self.vy = 0

    def _move_left(self):
        self._move_paddle(-35)

    def _move_right(self):
        self._move_paddle(35)

    def _move_paddle(self, distance):
        half_paddle = PADDLE_WIDTH / 2
        limit = SCREEN_WIDTH / 2 - half_paddle - 10
        new_x = max(-limit, min(limit, self.paddle.xcor() + distance))
        self.paddle.setx(new_x)
        if self.state == "ready":
            self.ball.setx(new_x)
        self.screen.update()

    def _launch(self):
        if self.state == "ready":
            self.state = "playing"
            self.message = ""
            self.vx = 4.2
            self.vy = 5.5

    def _restart(self):
        if self.state in ("won", "lost"):
            for brick in self.bricks:
                brick.hideturtle()
            self.bricks = []
            self.score = 0
            self.lives = STARTING_LIVES
            self.state = "ready"
            self.message = "Press SPACE to launch"
            self.paddle.goto(0, -250)
            self._create_bricks()
            self._reset_ball()
            self._draw_hud()
            self.screen.update()

    def _hit_brick(self):
        for brick in self.bricks:
            dx = self.ball.xcor() - brick.xcor()
            dy = self.ball.ycor() - brick.ycor()
            overlap_x = BRICK_WIDTH / 2 + BALL_RADIUS - abs(dx)
            overlap_y = BRICK_HEIGHT / 2 + BALL_RADIUS - abs(dy)

            if overlap_x > 0 and overlap_y > 0:
                if overlap_x < overlap_y:
                    if dx == 0:
                        side = -1 if self.vx > 0 else 1
                    else:
                        side = 1 if dx > 0 else -1
                    self.ball.setx(brick.xcor() + side * (BRICK_WIDTH / 2 + BALL_RADIUS))
                    self.vx = -self.vx
                else:
                    if dy == 0:
                        side = -1 if self.vy > 0 else 1
                    else:
                        side = 1 if dy > 0 else -1
                    self.ball.sety(brick.ycor() + side * (BRICK_HEIGHT / 2 + BALL_RADIUS))
                    self.vy = -self.vy

                brick.hideturtle()
                self.bricks.remove(brick)
                self.score += 10
                if not self.bricks:
                    self.state = "won"
                    self.message = "YOU WIN! Press R to play again"
                return

    def _lose_life(self):
        self.lives -= 1
        if self.lives == 0:
            self.state = "lost"
            self.message = "GAME OVER! Press R to play again"
        else:
            self.state = "ready"
            self.message = "Life lost - press SPACE to relaunch"
        self._reset_ball()

    def _update_ball(self):
        x = self.ball.xcor() + self.vx
        y = self.ball.ycor() + self.vy
        self.ball.goto(x, y)

        horizontal_limit = SCREEN_WIDTH / 2 - BALL_RADIUS
        if self.ball.xcor() >= horizontal_limit:
            self.ball.setx(horizontal_limit)
            self.vx = -abs(self.vx)
        elif self.ball.xcor() <= -horizontal_limit:
            self.ball.setx(-horizontal_limit)
            self.vx = abs(self.vx)

        top_limit = SCREEN_HEIGHT / 2 - BALL_RADIUS
        if self.ball.ycor() >= top_limit:
            self.ball.sety(top_limit)
            self.vy = -abs(self.vy)

        paddle_top = self.paddle.ycor() + PADDLE_HEIGHT / 2
        paddle_bottom = self.paddle.ycor() - PADDLE_HEIGHT / 2
        ball_x = self.ball.xcor()
        ball_y = self.ball.ycor()
        paddle_reach = PADDLE_WIDTH / 2 + BALL_RADIUS
        if (
            self.vy < 0
            and ball_y - BALL_RADIUS <= paddle_top
            and ball_y + BALL_RADIUS >= paddle_bottom
            and abs(ball_x - self.paddle.xcor()) <= paddle_reach
        ):
            self.ball.sety(paddle_top + BALL_RADIUS)
            offset = (ball_x - self.paddle.xcor()) / (PADDLE_WIDTH / 2)
            self.vx = offset * 7
            self.vy = 5.5

        self._hit_brick()
        if self.state == "playing" and self.ball.ycor() < -SCREEN_HEIGHT / 2 + 25:
            self._lose_life()

    def _draw_hud(self):
        self.hud.clear()
        self.hud.goto(-370, 258)
        self.hud.write(
            "Score: {}     Lives: {}".format(self.score, self.lives),
            align="left",
            font=("Arial", 14, "normal"),
        )
        if self.message:
            self.hud.goto(0, -25)
            self.hud.write(self.message, align="center", font=("Arial", 18, "bold"))

    def _tick(self):
        if self.state == "playing":
            self._update_ball()
        self._draw_hud()
        self.screen.update()
        self.screen.ontimer(self._tick, FRAME_DELAY)

    def run(self):
        self.screen.ontimer(self._tick, FRAME_DELAY)
        self.screen.mainloop()


if __name__ == "__main__":
    Breakout().run()
