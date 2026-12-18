import os
import sys
import math
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio
from pygments.lexers import JavaLexer
from pygments.token import Token

print("Loading generator script...")

WIDTH = 1920
HEIGHT = 1080
FPS = 20
TOTAL_SECONDS = 300
TOTAL_FRAMES = TOTAL_SECONDS * FPS
OUTPUT_FILENAME = "BlogMVC_Project_5min_Windows.mp4"

# Fonts
FONT_CODE = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 15)
FONT_CODE_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\consolab.ttf", 15)
FONT_TERM = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 14)
FONT_TERM_LARGE = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 18)
FONT_TERM_LARGE_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\consolab.ttf", 18)
FONT_UI = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 13)
FONT_UI_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\segoeuib.ttf", 13)
FONT_UI_SMALL = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 11)
FONT_TITLE = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 12)

# Colors
C_VSCODE_BG = (30, 30, 30)         # #1E1E1E
C_TITLEBAR_BG = (24, 24, 24)       # #181818
C_ACTIVITY_BG = (51, 51, 51)       # #333333
C_SIDEBAR_BG = (37, 37, 38)        # #252526
C_STATUSBAR_BG = (0, 122, 204)     # #007ACC
C_TAB_ACTIVE_BG = (30, 30, 30)
C_TAB_INACTIVE_BG = (45, 45, 45)   # #2D2D2D
C_GUTTER_TEXT = (133, 133, 133)
C_TERMINAL_BG = (24, 24, 24)
C_TASKBAR_BG = (32, 32, 32)
C_TEXT_DEFAULT = (212, 212, 212)
C_TEXT_MUTED = (150, 150, 150)
C_BLUE_ACCENT = (0, 122, 204)

COLOR_MAP = {
    Token.Keyword: (86, 156, 214),
    Token.Keyword.Declaration: (86, 156, 214),
    Token.Keyword.Namespace: (86, 156, 214),
    Token.Keyword.Type: (78, 201, 176),
    Token.Name.Class: (78, 201, 176),
    Token.Name.Function: (220, 220, 170),
    Token.Literal.String: (206, 145, 120),
    Token.Literal.Number: (181, 206, 168),
    Token.Comment: (106, 153, 85),
    Token.Operator: (212, 212, 212),
    Token.Punctuation: (212, 212, 212),
    Token.Name: (156, 220, 254),
    Token.Name.Variable: (156, 220, 254),
}

def get_token_color(token_type):
    curr = token_type
    while curr:
        if curr in COLOR_MAP:
            return COLOR_MAP[curr]
        curr = curr.parent
    return C_TEXT_DEFAULT

FILES = {
    "BlogPost.java": {
        "folder": "model",
        "path": "model/BlogPost.java",
        "breadcrumb": "BlogMVC > model > BlogPost.java > BlogPost",
        "code": """package model;

public class BlogPost {
    private int id;
    private String title;
    private String content;

    public BlogPost(int id, String title, String content) {
        this.id = id;
        this.title = title;
        this.content = content;
    }

    public int getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public String getContent() {
        return content;
    }
}"""
    },
    "BlogView.java": {
        "folder": "view",
        "path": "view/BlogView.java",
        "breadcrumb": "BlogMVC > view > BlogView.java > BlogView",
        "code": """package view;

import model.BlogPost;

public class BlogView {
    public void displayBlog(BlogPost post) {
        System.out.println("----- BLOG POST -----");
        System.out.println("ID: " + post.getId());
        System.out.println("Title: " + post.getTitle());
        System.out.println("Content: " + post.getContent());
        System.out.println("---------------------");
    }
}"""
    },
    "BlogController.java": {
        "folder": "controller",
        "path": "controller/BlogController.java",
        "breadcrumb": "BlogMVC > controller > BlogController.java > BlogController",
        "code": """package controller;

import model.BlogPost;
import view.BlogView;

public class BlogController {
    private BlogPost model;
    private BlogView view;

    public BlogController(BlogPost model, BlogView view) {
        this.model = model;
        this.view = view;
    }

    public void updateView() {
        view.displayBlog(model);
    }
}"""
    },
    "MainApp.java": {
        "folder": "main",
        "path": "main/MainApp.java",
        "breadcrumb": "BlogMVC > main > MainApp.java > MainApp",
        "code": """package main;

import model.BlogPost;
import view.BlogView;
import controller.BlogController;

public class MainApp {
    public static void main(String[] args) {
        BlogPost post = new BlogPost(
            1,
            "MVC Architecture",
            "MVC separates application logic into Model, View, and Controller."
        );
        BlogView view = new BlogView();
        BlogController controller = new BlogController(post, view);
        controller.updateView();
    }
}"""
    }
}

LEXER = JavaLexer()
TOKENIZED_CACHE = {k: list(LEXER.get_tokens(v["code"])) for k, v in FILES.items()}

def get_tokens_for_char_count(full_tokens, char_count):
    result = []
    accum = 0
    for tok_type, tok_val in full_tokens:
        if accum + len(tok_val) <= char_count:
            result.append((tok_type, tok_val))
            accum += len(tok_val)
        else:
            remaining = char_count - accum
            if remaining > 0:
                result.append((tok_type, tok_val[:remaining]))
                accum += remaining
            break
    return result

def draw_mouse_cursor(draw, x, y):
    pts = [
        (x, y),
        (x, y + 17),
        (x + 4, y + 13),
        (x + 8, y + 21),
        (x + 11, y + 20),
        (x + 7, y + 12),
        (x + 12, y + 12),
    ]
    shadow_pts = [(px + 1, py + 1) for px, py in pts]
    draw.polygon(shadow_pts, fill=(0, 0, 0, 120))
    draw.polygon(pts, outline=(0, 0, 0), fill=(255, 255, 255), width=1)

def draw_taskbar(draw):
    y_top = 1032
    draw.rectangle([(0, y_top), (WIDTH, HEIGHT)], fill=C_TASKBAR_BG)
    draw.line([(0, y_top), (WIDTH, y_top)], fill=(50, 50, 50), width=1)

    cx = 860
    # Start Logo
    draw.rectangle([(cx, y_top + 14), (cx + 8, y_top + 22)], fill=(0, 120, 215))
    draw.rectangle([(cx + 11, y_top + 14), (cx + 19, y_top + 22)], fill=(0, 120, 215))
    draw.rectangle([(cx, y_top + 25), (cx + 8, y_top + 33)], fill=(0, 120, 215))
    draw.rectangle([(cx + 11, y_top + 25), (cx + 19, y_top + 33)], fill=(0, 120, 215))

    # Search Icon
    cx += 36
    draw.ellipse([(cx, y_top + 16), (cx + 14, y_top + 30)], outline=(200, 200, 200), width=2)
    draw.line([(cx + 11, y_top + 27), (cx + 18, y_top + 34)], fill=(200, 200, 200), width=2)

    # File Explorer
    cx += 36
    draw.rectangle([(cx, y_top + 16), (cx + 20, y_top + 32)], fill=(234, 179, 8))
    draw.rectangle([(cx + 2, y_top + 13), (cx + 10, y_top + 16)], fill=(202, 138, 4))

    # VS Code
    cx += 36
    draw.rectangle([(cx, y_top + 14), (cx + 20, y_top + 34)], fill=(0, 102, 204))
    draw.line([(cx + 4, y_top + 17), (cx + 16, y_top + 31)], fill=(255, 255, 255), width=2)
    draw.line([(cx + 4, y_top + 31), (cx + 16, y_top + 17)], fill=(255, 255, 255), width=2)
    draw.rectangle([(cx + 5, y_top + 44), (cx + 15, y_top + 46)], fill=(0, 122, 204))

    # Terminal
    cx += 36
    draw.rectangle([(cx, y_top + 15), (cx + 22, y_top + 33)], fill=(20, 20, 20), outline=(100, 100, 100))
    draw.text((cx + 4, y_top + 15), ">_", fill=(255, 255, 255), font=FONT_UI_SMALL)

    # Edge
    cx += 36
    draw.ellipse([(cx, y_top + 14), (cx + 20, y_top + 34)], fill=(0, 120, 215))

    # System Tray
    draw.text((1720, y_top + 14), "ENG", fill=(200, 200, 200), font=FONT_UI_SMALL)
    draw.polygon([(1760, y_top + 22), (1765, y_top + 22), (1771, y_top + 17), (1771, y_top + 31), (1765, y_top + 26), (1760, y_top + 26)], fill=(200, 200, 200))
    draw.arc([(1780, y_top + 16), (1796, y_top + 32)], start=210, end=330, fill=(200, 200, 200), width=2)
    draw.text((1825, y_top + 7), "4:20 PM", fill=(240, 240, 240), font=FONT_UI_SMALL)
    draw.text((1825, y_top + 25), "20-10-2026", fill=(180, 180, 180), font=FONT_UI_SMALL)

def draw_vscode_chrome(draw, active_tab_name, open_tabs, breadcrumb_text):
    draw.rectangle([(0, 0), (WIDTH, 1032)], fill=C_VSCODE_BG)

    # Title Bar
    draw.rectangle([(0, 0), (WIDTH, 35)], fill=C_TITLEBAR_BG)
    draw.line([(0, 35), (WIDTH, 35)], fill=(45, 45, 45), width=1)
    
    draw.text((15, 8), "Visual Studio Code", fill=(0, 122, 204), font=FONT_UI_BOLD)
    draw.text((150, 8), "File    Edit    Selection    View    Go    Run    Terminal    Help", fill=(180, 180, 180), font=FONT_TITLE)
    
    title_text = f"{active_tab_name} - BlogMVC - Visual Studio Code"
    draw.text((750, 8), title_text, fill=(200, 200, 200), font=FONT_TITLE)

    draw.text((1830, 8), "—", fill=(200, 200, 200), font=FONT_TITLE)
    draw.text((1865, 8), "□", fill=(200, 200, 200), font=FONT_TITLE)
    draw.text((1900, 8), "✕", fill=(200, 200, 200), font=FONT_TITLE)

    # Activity Bar
    draw.rectangle([(0, 35), (48, 1008)], fill=C_ACTIVITY_BG)
    draw.rectangle([(0, 45), (3, 85)], fill=(255, 255, 255))
    draw.rectangle([(15, 52), (33, 76)], outline=(255, 255, 255), width=2)
    draw.rectangle([(18, 48), (26, 52)], fill=(255, 255, 255))
    
    draw.ellipse([(17, 105), (31, 119)], outline=(140, 140, 140), width=2)
    draw.line([(28, 116), (34, 122)], fill=(140, 140, 140), width=2)

    # Sidebar (Explorer)
    draw.rectangle([(48, 35), (290, 1008)], fill=C_SIDEBAR_BG)
    draw.line([(290, 35), (290, 1008)], fill=(45, 45, 45), width=1)
    
    draw.text((65, 48), "EXPLORER", fill=(187, 187, 187), font=FONT_UI_SMALL)
    draw.text((260, 48), "...", fill=(187, 187, 187), font=FONT_UI_SMALL)

    draw.text((65, 75), "▾  BLOGMVC", fill=(220, 220, 220), font=FONT_UI_BOLD)

    folders = [
        ("▾  controller", [("BlogController.java", "BlogController.java" == active_tab_name)]),
        ("▾  main", [("MainApp.java", "MainApp.java" == active_tab_name)]),
        ("▾  model", [("BlogPost.java", "BlogPost.java" == active_tab_name)]),
        ("▾  view", [("BlogView.java", "BlogView.java" == active_tab_name)])
    ]

    curr_y = 102
    for folder_title, items in folders:
        draw.text((75, curr_y), folder_title, fill=(200, 200, 200), font=FONT_UI)
        curr_y += 24
        for item_name, is_item_active in items:
            if is_item_active:
                draw.rectangle([(48, curr_y - 2), (290, curr_y + 20)], fill=(55, 55, 61))
            
            # Draw crisp Java icon (red/orange page with 'J')
            ix, iy = 95, curr_y + 2
            draw.rectangle([(ix, iy), (ix + 11, iy + 14)], fill=(224, 102, 102))
            draw.text((ix + 2, iy - 1), "J", fill=(255, 255, 255), font=FONT_UI_SMALL)

            color = (255, 255, 255) if is_item_active else (204, 204, 204)
            draw.text((115, curr_y), item_name, fill=color, font=FONT_UI)
            curr_y += 24

    # Tabs bar
    draw.rectangle([(290, 35), (WIDTH, 70)], fill=(37, 37, 38))
    draw.line([(290, 70), (WIDTH, 70)], fill=(45, 45, 45), width=1)

    tab_x = 290
    tab_width = 160
    for tname in open_tabs:
        is_active = (tname == active_tab_name)
        tab_bg = C_TAB_ACTIVE_BG if is_active else C_TAB_INACTIVE_BG
        draw.rectangle([(tab_x, 35), (tab_x + tab_width, 70)], fill=tab_bg)
        if is_active:
            draw.line([(tab_x, 35), (tab_x + tab_width, 35)], fill=C_BLUE_ACCENT, width=2)
        
        # Tab icon
        tix, tiy = tab_x + 12, 47
        draw.rectangle([(tix, tiy), (tix + 11, tiy + 14)], fill=(224, 102, 102))
        draw.text((tix + 2, tiy - 1), "J", fill=(255, 255, 255), font=FONT_UI_SMALL)

        t_color = (255, 255, 255) if is_active else (150, 150, 150)
        draw.text((tab_x + 30, 45), tname, fill=t_color, font=FONT_UI)
        draw.text((tab_x + tab_width - 20, 45), "×", fill=(150, 150, 150), font=FONT_UI)
        draw.line([(tab_x + tab_width, 35), (tab_x + tab_width, 70)], fill=(40, 40, 40), width=1)
        tab_x += tab_width

    # Breadcrumbs
    draw.rectangle([(290, 70), (WIDTH, 92)], fill=C_VSCODE_BG)
    draw.line([(290, 92), (WIDTH, 92)], fill=(40, 40, 40), width=1)
    draw.text((310, 72), breadcrumb_text, fill=(160, 160, 160), font=FONT_UI_SMALL)

    # Status Bar
    draw.rectangle([(0, 1008), (WIDTH, 1032)], fill=C_STATUSBAR_BG)
    draw.text((15, 1012), "main*  ↻ 0 ↓ 0 ↑", fill=(255, 255, 255), font=FONT_UI_SMALL)
    draw.text((1550, 1012), "Ln 1, Col 1    Spaces: 4    UTF-8    CRLF    Java", fill=(255, 255, 255), font=FONT_UI_SMALL)

def render_editor(draw, full_tokens, char_count, cursor_visible=True, max_y=1008):
    tokens = get_tokens_for_char_count(full_tokens, char_count)
    start_x = 360
    start_y = 105
    line_h = 22
    gutter_w = 55
    gutter_x = 290

    draw.line([(gutter_x + gutter_w, 92), (gutter_x + gutter_w, max_y)], fill=(45, 45, 45), width=1)

    cur_line = 1
    cur_x = start_x
    cur_y = start_y

    draw.text((gutter_x + 30, cur_y), str(cur_line), fill=C_GUTTER_TEXT, font=FONT_CODE)

    last_x = cur_x
    last_y = cur_y

    for tok_type, tok_val in tokens:
        color = get_token_color(tok_type)
        parts = tok_val.split('\n')
        for i, part in enumerate(parts):
            if i > 0:
                cur_line += 1
                cur_x = start_x
                cur_y += line_h
                if cur_y > max_y - 25:
                    break
                draw.text((gutter_x + 30, cur_y), str(cur_line), fill=C_GUTTER_TEXT, font=FONT_CODE)
            if part:
                draw.text((cur_x, cur_y), part, fill=color, font=FONT_CODE)
                bbox = FONT_CODE.getbbox(part)
                cur_x += (bbox[2] - bbox[0])
            last_x = cur_x
            last_y = cur_y
        if cur_y > max_y - 25:
            break

    if cursor_visible and last_y <= max_y - 25:
        draw.rectangle([(last_x + 1, last_y + 1), (last_x + 3, last_y + 19)], fill=(255, 255, 255))

def render_terminal(draw, commands_and_output, prompt_cursor_visible=True):
    term_top = 680
    term_bottom = 1008
    term_left = 290
    draw.rectangle([(term_left, term_top), (WIDTH, term_bottom)], fill=C_TERMINAL_BG)
    draw.line([(term_left, term_top), (WIDTH, term_top)], fill=(60, 60, 60), width=1)

    header_h = 32
    draw.rectangle([(term_left, term_top), (WIDTH, term_top + header_h)], fill=(30, 30, 30))
    draw.line([(term_left, term_top + header_h), (WIDTH, term_top + header_h)], fill=(45, 45, 45), width=1)

    draw.text((term_left + 20, term_top + 8), "PROBLEMS  0", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    draw.text((term_left + 120, term_top + 8), "OUTPUT", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    draw.text((term_left + 190, term_top + 8), "DEBUG CONSOLE", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    
    draw.text((term_left + 305, term_top + 8), "TERMINAL", fill=(255, 255, 255), font=FONT_UI_SMALL)
    draw.line([(term_left + 305, term_top + header_h - 2), (term_left + 365, term_top + header_h - 2)], fill=C_BLUE_ACCENT, width=2)
    
    draw.text((term_left + 390, term_top + 8), "1: pwsh", fill=(180, 180, 180), font=FONT_UI_SMALL)
    draw.text((WIDTH - 130, term_top + 8), "+  v  🗑  ^  ✕", fill=(180, 180, 180), font=FONT_UI_SMALL)

    line_y = term_top + header_h + 10
    line_h = 20
    text_x = term_left + 15
    max_visible = (term_bottom - 20 - line_y) // line_h

    visible_lines = commands_and_output
    if len(commands_and_output) > max_visible:
        visible_lines = commands_and_output[-max_visible:]

    for line in visible_lines:
        if line_y > term_bottom - 20:
            break
        if line.startswith("PS C:\\BlogMVC>"):
            draw.text((text_x, line_y), "PS C:\\BlogMVC> ", fill=(240, 240, 240), font=FONT_TERM)
            bbox = FONT_TERM.getbbox("PS C:\\BlogMVC> ")
            cmd_x = text_x + (bbox[2] - bbox[0])
            cmd_text = line[len("PS C:\\BlogMVC> "):]
            draw.text((cmd_x, line_y), cmd_text, fill=(255, 255, 255), font=FONT_TERM)
        elif line.startswith("----- BLOG POST -----") or line.startswith("---------------------"):
            draw.text((text_x, line_y), line, fill=(220, 220, 220), font=FONT_TERM)
        elif line.startswith("ID:") or line.startswith("Title:") or line.startswith("Content:"):
            draw.text((text_x, line_y), line, fill=(255, 255, 255), font=FONT_TERM)
        else:
            draw.text((text_x, line_y), line, fill=(180, 180, 180), font=FONT_TERM)
        line_y += line_h

    if prompt_cursor_visible and visible_lines:
        last_line = visible_lines[-1]
        if last_line.startswith("PS C:\\BlogMVC>"):
            bbox = FONT_TERM.getbbox(last_line)
            cur_x = text_x + (bbox[2] - bbox[0])
            cur_y = line_y - line_h
            draw.rectangle([(cur_x + 1, cur_y + 2), (cur_x + 9, cur_y + 17)], fill=(200, 200, 200))

def render_maximized_terminal(draw, commands_and_output, prompt_cursor_visible=True):
    term_top = 35
    term_bottom = 1008
    term_left = 48
    draw.rectangle([(term_left, term_top), (WIDTH, term_bottom)], fill=(20, 20, 20))

    header_h = 36
    draw.rectangle([(term_left, term_top), (WIDTH, term_top + header_h)], fill=(32, 32, 32))
    draw.line([(term_left, term_top + header_h), (WIDTH, term_top + header_h)], fill=(50, 50, 50), width=1)

    draw.text((term_left + 25, term_top + 9), "PROBLEMS  0", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    draw.text((term_left + 140, term_top + 9), "OUTPUT", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    draw.text((term_left + 220, term_top + 9), "DEBUG CONSOLE", fill=C_TEXT_MUTED, font=FONT_UI_SMALL)
    
    draw.text((term_left + 350, term_top + 9), "TERMINAL", fill=(255, 255, 255), font=FONT_UI)
    draw.line([(term_left + 350, term_top + header_h - 2), (term_left + 420, term_top + header_h - 2)], fill=C_BLUE_ACCENT, width=2)
    
    draw.text((term_left + 445, term_top + 9), "1: pwsh (Maximized View)", fill=(180, 180, 180), font=FONT_UI_SMALL)
    draw.text((WIDTH - 140, term_top + 9), "+  v  🗑  v  ✕", fill=(180, 180, 180), font=FONT_UI_SMALL)

    line_y = term_top + header_h + 35
    line_h = 30
    text_x = term_left + 40

    for line in commands_and_output:
        if line.startswith("PS C:\\BlogMVC>"):
            draw.text((text_x, line_y), "PS C:\\BlogMVC> ", fill=(240, 240, 240), font=FONT_TERM_LARGE)
            bbox = FONT_TERM_LARGE.getbbox("PS C:\\BlogMVC> ")
            cmd_x = text_x + (bbox[2] - bbox[0])
            cmd_text = line[len("PS C:\\BlogMVC> "):]
            draw.text((cmd_x, line_y), cmd_text, fill=(255, 255, 255), font=FONT_TERM_LARGE)
        elif line.startswith("----- BLOG POST -----") or line.startswith("---------------------"):
            draw.text((text_x, line_y), line, fill=(0, 204, 255), font=FONT_TERM_LARGE_BOLD)
        elif line.startswith("ID:") or line.startswith("Title:") or line.startswith("Content:"):
            draw.text((text_x, line_y), line, fill=(255, 255, 255), font=FONT_TERM_LARGE)
        else:
            draw.text((text_x, line_y), line, fill=(180, 180, 180), font=FONT_TERM_LARGE)
        line_y += line_h

    if prompt_cursor_visible and commands_and_output:
        last_line = commands_and_output[-1]
        if last_line.startswith("PS C:\\BlogMVC>"):
            bbox = FONT_TERM_LARGE.getbbox(last_line)
            cur_x = text_x + (bbox[2] - bbox[0])
            cur_y = line_y - line_h
            draw.rectangle([(cur_x + 2, cur_y + 3), (cur_x + 11, cur_y + 24)], fill=(220, 220, 220))

def get_mouse_pos(t):
    """Calculate mouse cursor position at second t using natural easing."""
    if t < 5.0:
        return (960, 540)
    elif 5.0 <= t < 10.0:
        prog = (t - 5.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(960 + prog * (140 - 960)), int(540 + prog * (200 - 540)))
    elif 10.0 <= t < 15.0:
        return (140, 200) # Clicking BlogPost.java
    elif 15.0 <= t < 70.0:
        return (1100, 850) # Typing BlogPost.java
    elif 70.0 <= t < 75.0:
        prog = (t - 70.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(1100 + prog * (140 - 1100)), int(850 + prog * (224 - 850)))
    elif 75.0 <= t < 80.0:
        return (140, 224) # Clicking BlogView.java
    elif 80.0 <= t < 125.0:
        return (1100, 850) # Typing BlogView.java
    elif 125.0 <= t < 130.0:
        prog = (t - 125.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(1100 + prog * (140 - 1100)), int(850 + prog * (126 - 850)))
    elif 130.0 <= t < 135.0:
        return (140, 126) # Clicking BlogController.java
    elif 135.0 <= t < 175.0:
        return (1100, 850) # Typing BlogController.java
    elif 175.0 <= t < 180.0:
        prog = (t - 175.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(1100 + prog * (140 - 1100)), int(850 + prog * (150 - 850)))
    elif 180.0 <= t < 185.0:
        return (140, 150) # Clicking MainApp.java
    elif 185.0 <= t < 225.0:
        return (1100, 850) # Typing MainApp.java
    elif 225.0 <= t < 232.0:
        prog = (t - 225.0) / 7.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(1100 + prog * (500 - 1100)), int(850 + prog * (695 - 850)))
    elif 232.0 <= t < 262.0:
        return (1050, 920) # Inside terminal area
    elif 262.0 <= t < 265.0:
        prog = (t - 262.0) / 3.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(1050 + prog * (1820 - 1050)), int(920 + prog * (692 - 920)))
    else:
        return (1700, 950) # Parked at bottom right in maximized view

print("Starting video encoding loop...")
start_time = time.time()

# Pre-render base images for fast rendering
base_images = {}
for active_tab in ["BlogPost.java", "BlogView.java", "BlogController.java", "MainApp.java"]:
    bimg = Image.new("RGB", (WIDTH, HEIGHT), C_VSCODE_BG)
    bdraw = ImageDraw.Draw(bimg)
    draw_taskbar(bdraw)
    
    if active_tab == "BlogPost.java":
        open_tabs = ["BlogPost.java"]
    elif active_tab == "BlogView.java":
        open_tabs = ["BlogPost.java", "BlogView.java"]
    elif active_tab == "BlogController.java":
        open_tabs = ["BlogPost.java", "BlogView.java", "BlogController.java"]
    else:
        open_tabs = ["BlogPost.java", "BlogView.java", "BlogController.java", "MainApp.java"]
    
    draw_vscode_chrome(bdraw, active_tab, open_tabs, FILES[active_tab]["breadcrumb"])
    base_images[active_tab] = bimg

print("Base UI templates pre-rendered.")

# Full tree output lines for terminal
TREE_LINES = [
    "Folder PATH listing",
    "Volume serial number is 8A4F-3B21",
    "C:\\BLOGMVC",
    "├───controller",
    "│       BlogController.java",
    "├───main",
    "│       MainApp.java",
    "├───model",
    "│       BlogPost.java",
    "└───view",
    "        BlogView.java"
]

OUTPUT_LINES = [
    "----- BLOG POST -----",
    "ID: 1",
    "Title: MVC Architecture",
    "Content: MVC separates application logic into Model, View, and Controller.",
    "---------------------"
]

CMD_TREE = "tree /F"
CMD_JAVAC = "javac model\\BlogPost.java view\\BlogView.java controller\\BlogController.java main\\MainApp.java"
CMD_JAVA = "java main.MainApp"

# Open imageio writer
writer = imageio.get_writer(
    OUTPUT_FILENAME,
    fps=FPS,
    codec='libx264',
    pixelformat='yuv420p',
    macro_block_size=1,
    quality=8
)

print(f"Generating {TOTAL_FRAMES} frames ({TOTAL_SECONDS}s at {FPS} FPS)...")

for frame_idx in range(TOTAL_FRAMES):
    t = frame_idx / FPS
    cursor_visible = (int(t * 2) % 2 == 0)

    # Determine Scene and State
    if t < 75.0:
        # Scene 1 & 2: BlogPost.java
        active_tab = "BlogPost.java"
        total_chars = len(FILES["BlogPost.java"]["code"])
        if t < 15.0:
            char_count = 0
        elif t < 70.0:
            char_count = int(total_chars * ((t - 15.0) / 55.0))
        else:
            char_count = total_chars
        
        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)
        render_editor(draw, TOKENIZED_CACHE[active_tab], char_count, cursor_visible, max_y=1008)

    elif t < 130.0:
        # Scene 3: BlogView.java
        active_tab = "BlogView.java"
        total_chars = len(FILES["BlogView.java"]["code"])
        if t < 80.0:
            char_count = 0
        elif t < 125.0:
            char_count = int(total_chars * ((t - 80.0) / 45.0))
        else:
            char_count = total_chars

        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)
        render_editor(draw, TOKENIZED_CACHE[active_tab], char_count, cursor_visible, max_y=1008)

    elif t < 180.0:
        # Scene 4: BlogController.java
        active_tab = "BlogController.java"
        total_chars = len(FILES["BlogController.java"]["code"])
        if t < 135.0:
            char_count = 0
        elif t < 175.0:
            char_count = int(total_chars * ((t - 135.0) / 40.0))
        else:
            char_count = total_chars

        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)
        render_editor(draw, TOKENIZED_CACHE[active_tab], char_count, cursor_visible, max_y=1008)

    elif t < 230.0:
        # Scene 5: MainApp.java
        active_tab = "MainApp.java"
        total_chars = len(FILES["MainApp.java"]["code"])
        if t < 185.0:
            char_count = 0
        elif t < 225.0:
            char_count = int(total_chars * ((t - 185.0) / 40.0))
        else:
            char_count = total_chars

        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)
        render_editor(draw, TOKENIZED_CACHE[active_tab], char_count, cursor_visible, max_y=1008)

    elif t < 262.0:
        # Scene 6: Integrated Bottom Terminal Execution (230s to 262s = 32s)
        active_tab = "MainApp.java"
        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)
        render_editor(draw, TOKENIZED_CACHE[active_tab], len(FILES["MainApp.java"]["code"]), cursor_visible=False, max_y=680)

        term_lines = [
            "Windows PowerShell",
            "Copyright (C) Microsoft Corporation. All rights reserved.",
            ""
        ]

        if t < 233.0:
            term_lines.append("PS C:\\BlogMVC>")
        elif t < 243.0:
            typed_chars = int(len(CMD_JAVAC) * ((t - 233.0) / 10.0))
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVAC[:typed_chars]}")
        elif t < 246.0:
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVAC}")
            term_lines.append("PS C:\\BlogMVC>")
        elif t < 252.0:
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVAC}")
            typed_chars = int(len(CMD_JAVA) * ((t - 246.0) / 6.0))
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVA[:typed_chars]}")
        else:
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVAC}")
            term_lines.append(f"PS C:\\BlogMVC> {CMD_JAVA}")
            term_lines.extend(OUTPUT_LINES)
            term_lines.append("PS C:\\BlogMVC>")

        render_terminal(draw, term_lines, prompt_cursor_visible=cursor_visible)

    else:
        # Scene 7: Maximized High-Visibility Output View (262s to 300s = 38 full seconds!)
        active_tab = "MainApp.java"
        frame = base_images[active_tab].copy()
        draw = ImageDraw.Draw(frame)

        final_output_lines = [
            "Windows PowerShell",
            "Copyright (C) Microsoft Corporation. All rights reserved.",
            "",
            f"PS C:\\BlogMVC> {CMD_JAVAC}",
            f"PS C:\\BlogMVC> {CMD_JAVA}",
        ] + OUTPUT_LINES + ["PS C:\\BlogMVC>"]

        render_maximized_terminal(draw, final_output_lines, prompt_cursor_visible=cursor_visible)

    # Mouse cursor
    mx, my = get_mouse_pos(t)
    draw_mouse_cursor(draw, mx, my)

    # Append frame
    writer.append_data(np.array(frame))

    if (frame_idx + 1) % 500 == 0 or frame_idx == TOTAL_FRAMES - 1:
        elapsed = time.time() - start_time
        fps_gen = (frame_idx + 1) / elapsed
        percent = (frame_idx + 1) / TOTAL_FRAMES * 100
        print(f"Progress: {frame_idx + 1}/{TOTAL_FRAMES} frames ({percent:.1f}%) - Speed: {fps_gen:.1f} fps - Elapsed: {elapsed:.1f}s")

writer.close()
total_time = time.time() - start_time
print(f"Video generation completed in {total_time:.2f} seconds!")
print(f"Saved: {OUTPUT_FILENAME}")
