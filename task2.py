import argparse
import sys
import turtle
from typing import Optional


def koch_curve(t: turtle.Turtle, order: int, size: float) -> None:
    if order == 0:
        t.forward(size)
        return

    koch_curve(t, order - 1, size / 3)
    t.left(60)
    koch_curve(t, order - 1, size / 3)
    t.right(120)
    koch_curve(t, order - 1, size / 3)
    t.left(60)
    koch_curve(t, order - 1, size / 3)


def draw_koch_snowflake(order: int, size: float = 300) -> None:
    screen = turtle.Screen()
    screen.title(f"Koch Snowflake (level {order})")
    screen.bgcolor("white")

    t = turtle.Turtle()
    t.speed(0)
    t.pensize(2)

    t.penup()
    t.goto(-size / 2, size / 3)
    t.pendown()

    for _ in range(3):
        koch_curve(t, order, size)
        t.right(120)

    t.hideturtle()
    screen.mainloop()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Draw Koch snowflake")
    parser.add_argument("level", nargs="?", type=int, help="Recursion level >= 0")
    return parser.parse_args()


def get_level(level_arg: Optional[int]) -> int:
    if level_arg is not None:
        if level_arg < 0:
            raise ValueError("Level must be >= 0")
        return level_arg

    value = input("Enter recursion level (integer >= 0): ").strip()
    level = int(value)
    if level < 0:
        raise ValueError("Level must be >= 0")
    return level


def main() -> int:
    args = parse_args()

    try:
        level = get_level(args.level)
    except (ValueError, TypeError):
        print("Input error: recursion level must be integer >= 0", file=sys.stderr)
        return 1

    draw_koch_snowflake(level)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
