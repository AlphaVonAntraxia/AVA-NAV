"""Pygame interface for AVA-NAV: autonomous grid navigation experiments."""
from __future__ import annotations

import random
import sys
from pathlib import Path

import pygame

from planner import Cell, PlanResult, plan_path

COLS, ROWS = 28, 18
CELL = 30
PANEL_W = 270
TOP_H = 82
BOTTOM_H = 54
WINDOW_W = COLS * CELL + PANEL_W
WINDOW_H = TOP_H + ROWS * CELL + BOTTOM_H
FPS = 60

BG = (19, 24, 33)
PANEL = (28, 35, 47)
GRID = (55, 65, 80)
EMPTY = (238, 242, 247)
OBSTACLE = (48, 55, 68)
EXPLORED = (190, 215, 247)
PATH = (104, 190, 145)
START = (48, 119, 205)
GOAL = (213, 76, 83)
ROBOT = (245, 190, 55)
TEXT = (235, 240, 247)
MUTED = (165, 177, 193)
ACCENT = (95, 166, 235)
BUTTON = (54, 68, 88)
BUTTON_HOVER = (70, 88, 112)


class Button:
    def __init__(self, rect, label, action):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action

    def draw(self, surface, font, mouse):
        color = BUTTON_HOVER if self.rect.collidepoint(mouse) else BUTTON
        pygame.draw.rect(surface, color, self.rect, border_radius=7)
        pygame.draw.rect(surface, (85, 101, 124), self.rect, 1, border_radius=7)
        text = font.render(self.label, True, TEXT)
        surface.blit(text, text.get_rect(center=self.rect.center))


class AvaNavApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("AVA-NAV | Autonomous Navigation Research Simulator")
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("segoeui", 16)
        self.small = pygame.font.SysFont("segoeui", 13)
        self.heading = pygame.font.SysFont("segoeui", 25, bold=True)

        self.start: Cell = (2, 2)
        self.goal: Cell = (COLS - 3, ROWS - 3)
        self.robot: Cell = self.start
        self.obstacles: set[Cell] = set()
        self.result: PlanResult | None = None
        self.algorithm = "astar"
        self.mode = "obstacle"
        self.path_index = 0
        self.animating = False
        self.last_step = 0
        self.message = "Choose a tool, edit the map, then plan a route."
        self.buttons: list[Button] = []
        self.make_buttons()

    def make_buttons(self):
        x, y, w, h, gap = COLS * CELL + 18, TOP_H + 12, PANEL_W - 36, 34, 9
        specs = [
            ("Plan route", self.plan),
            ("Animate robot", self.animate),
            ("Dynamic obstacle demo", self.dynamic_demo),
            ("Random environment", self.random_map),
            ("Clear obstacles", self.clear_map),
        ]
        self.buttons = [Button((x, y + i * (h + gap), w, h), label, action)
                        for i, (label, action) in enumerate(specs)]

    def cell_from_mouse(self, pos):
        x, y = pos
        gx, gy = x // CELL, (y - TOP_H) // CELL
        if 0 <= gx < COLS and 0 <= gy < ROWS and TOP_H <= y < TOP_H + ROWS * CELL:
            return gx, gy
        return None

    def on_grid_click(self, cell):
        if self.mode == "start":
            if cell not in self.obstacles and cell != self.goal:
                self.start = cell
                self.robot = cell
        elif self.mode == "goal":
            if cell not in self.obstacles and cell != self.start:
                self.goal = cell
        elif cell not in (self.start, self.goal):
            if cell in self.obstacles:
                self.obstacles.remove(cell)
            else:
                self.obstacles.add(cell)
        self.result = None
        self.animating = False

    def plan(self):
        self.animating = False
        self.robot = self.start
        self.result = plan_path(COLS, ROWS, self.start, self.goal,
                                self.obstacles, self.algorithm)
        if self.result.found:
            self.message = (f"{self.algorithm.upper()} found a route | "
                            f"cost={self.result.cost} | expanded={len(self.result.explored)} | "
                            f"time={self.result.elapsed_ms:.3f} ms")
        else:
            self.message = (f"No route found | expanded={len(self.result.explored)} | "
                            f"time={self.result.elapsed_ms:.3f} ms")

    def animate(self):
        if not self.result or not self.result.found:
            self.plan()
        if self.result and self.result.found:
            self.robot = self.start
            self.path_index = 0
            self.animating = True
            self.last_step = pygame.time.get_ticks()

    def dynamic_demo(self):
        if not self.result or not self.result.found:
            self.plan()
        if not self.result or not self.result.found or len(self.result.path) < 4:
            self.message = "Plan a route with at least four cells first."
            return
        idx = min(4, len(self.result.path) - 2)
        blocked = self.result.path[idx]
        self.obstacles.add(blocked)
        self.robot = self.start
        self.result = plan_path(COLS, ROWS, self.start, self.goal,
                                self.obstacles, self.algorithm)
        self.path_index = 0
        self.animating = False
        if self.result.found:
            self.message = (f"Obstacle inserted at {blocked}; route replanned | "
                            f"new cost={self.result.cost} | expanded={len(self.result.explored)}")
        else:
            self.message = "Obstacle inserted, but no alternate route exists."

    def random_map(self):
        self.animating = False
        self.obstacles.clear()
        for y in range(ROWS):
            for x in range(COLS):
                cell = (x, y)
                if cell not in (self.start, self.goal) and random.random() < 0.22:
                    self.obstacles.add(cell)
        self.result = None
        self.robot = self.start
        self.message = "Random map generated (22% nominal obstacle probability)."

    def clear_map(self):
        self.animating = False
        self.obstacles.clear()
        self.result = None
        self.robot = self.start
        self.message = "Obstacles cleared."

    def update_animation(self):
        if not self.animating or not self.result:
            return
        now = pygame.time.get_ticks()
        if now - self.last_step >= 105:
            if self.path_index < len(self.result.path):
                self.robot = self.result.path[self.path_index]
                self.path_index += 1
                self.last_step = now
            else:
                self.animating = False
                self.message += " | Destination reached."

    def draw_text(self, text, pos, color=TEXT, font=None):
        self.screen.blit((font or self.font).render(text, True, color), pos)

    def draw_grid(self):
        explored = set(self.result.explored) if self.result else set()
        path = set(self.result.path) if self.result else set()
        for y in range(ROWS):
            for x in range(COLS):
                cell = (x, y)
                rect = pygame.Rect(x * CELL, TOP_H + y * CELL, CELL, CELL)
                color = EMPTY
                if cell in explored:
                    color = EXPLORED
                if cell in path:
                    color = PATH
                if cell in self.obstacles:
                    color = OBSTACLE
                if cell == self.start:
                    color = START
                if cell == self.goal:
                    color = GOAL
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, GRID, rect, 1)
        rx, ry = self.robot
        center = (rx * CELL + CELL // 2, TOP_H + ry * CELL + CELL // 2)
        pygame.draw.circle(self.screen, ROBOT, center, CELL // 3)
        pygame.draw.circle(self.screen, (40, 45, 52), center, CELL // 3, 2)
        self.draw_text("S", (self.start[0] * CELL + 10, TOP_H + self.start[1] * CELL + 6),
                       (255, 255, 255), self.small)
        self.draw_text("G", (self.goal[0] * CELL + 10, TOP_H + self.goal[1] * CELL + 6),
                       (255, 255, 255), self.small)

    def draw_panel(self):
        px = COLS * CELL
        pygame.draw.rect(self.screen, PANEL, (px, 0, PANEL_W, WINDOW_H))
        self.draw_text("CONTROLS", (px + 18, 18), ACCENT, self.small)
        mouse = pygame.mouse.get_pos()
        for button in self.buttons:
            button.draw(self.screen, self.small, mouse)

        y = TOP_H + 5 * 43 + 18
        self.draw_text("EDIT MODE", (px + 18, y), ACCENT, self.small)
        modes = [("Obstacle", "obstacle"), ("Set start", "start"), ("Set goal", "goal")]
        for i, (label, value) in enumerate(modes):
            color = ROBOT if self.mode == value else MUTED
            self.draw_text(("● " if self.mode == value else "○ ") + label,
                           (px + 18, y + 23 + i * 23), color, self.small)
        y += 100
        self.draw_text("PLANNER", (px + 18, y), ACCENT, self.small)
        for i, (label, value) in enumerate((("A*", "astar"), ("Dijkstra", "dijkstra"))):
            color = ROBOT if self.algorithm == value else MUTED
            self.draw_text(("● " if self.algorithm == value else "○ ") + label,
                           (px + 18, y + 23 + i * 23), color, self.small)
        y += 76
        self.draw_text("LEGEND", (px + 18, y), ACCENT, self.small)
        legend = [(START, "Start"), (GOAL, "Goal"), (OBSTACLE, "Obstacle"),
                  (EXPLORED, "Explored"), (PATH, "Path"), (ROBOT, "Robot")]
        for i, (color, label) in enumerate(legend):
            lx, ly = px + 18 + (i % 2) * 112, y + 24 + (i // 2) * 24
            pygame.draw.rect(self.screen, color, (lx, ly, 13, 13), border_radius=2)
            self.draw_text(label, (lx + 19, ly - 2), MUTED, self.small)

    def draw(self):
        self.screen.fill(BG)
        self.draw_text("AVA-NAV", (18, 12), TEXT, self.heading)
        self.draw_text("Autonomous navigation | A* and Dijkstra experiments",
                       (18, 48), MUTED, self.small)
        self.draw_grid()
        self.draw_panel()
        pygame.draw.rect(self.screen, (12, 16, 23),
                         (0, TOP_H + ROWS * CELL, WINDOW_W, BOTTOM_H))
        self.draw_text(self.message[:125], (14, TOP_H + ROWS * CELL + 18),
                       TEXT, self.small)
        pygame.display.flip()

    def handle_click(self, pos):
        for button in self.buttons:
            if button.rect.collidepoint(pos):
                button.action()
                return
        px = COLS * CELL
        if pos[0] >= px:
            y = pos[1]
            mode_y = TOP_H + 5 * 43 + 18
            if mode_y + 15 <= y <= mode_y + 84:
                index = min(2, max(0, (y - mode_y - 18) // 23))
                self.mode = ("obstacle", "start", "goal")[index]
            planner_y = mode_y + 100
            if planner_y + 15 <= y <= planner_y + 62:
                self.algorithm = "astar" if y < planner_y + 47 else "dijkstra"
            return
        cell = self.cell_from_mouse(pos)
        if cell:
            self.on_grid_click(cell)

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.plan()
                    elif event.key == pygame.K_a:
                        self.algorithm = "astar"
                    elif event.key == pygame.K_d:
                        self.algorithm = "dijkstra"
                    elif event.key == pygame.K_ESCAPE:
                        running = False
            self.update_animation()
            self.draw()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    AvaNavApp().run()
