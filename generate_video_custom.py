import os
import sys
import math
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio
from pygments.lexers import JavaLexer
from pygments.token import Token

print("Initializing Custom Matched Video Generator (1024x640)...")

USER_TEMPLATE_PATH = r"C:/Users/sanja/.gemini/antigravity/brain/c2bcc43a-b893-44f6-a7a6-3f38126c3e71/.user_uploaded/media_1792589600378_0a25f487.png"
OUTPUT_FILENAME = "BlogMVC_Project_5min_CustomOuter.mp4"

WIDTH = 1024
HEIGHT = 640
FPS = 20
TOTAL_SECONDS = 300
TOTAL_FRAMES = TOTAL_SECONDS * FPS

# Load Fonts
FONT_UI = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 10)
FONT_UI_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\segoeuib.ttf", 10)
FONT_CODE = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 11)
FONT_CODE_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\consolab.ttf", 11)
FONT_TERM = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 11)
FONT_TERM_BOLD = ImageFont.truetype("C:\\Windows\\Fonts\\consolab.ttf", 11)

# Syntax Highlight Colors (VS Code Dark+)
COLOR_MAP = {
    Token.Keyword: (86, 156, 214),            # #569CD6
    Token.Keyword.Declaration: (86, 156, 214),
    Token.Keyword.Namespace: (86, 156, 214),
    Token.Keyword.Type: (78, 201, 176),         # #4EC9B0
    Token.Name.Class: (78, 201, 176),          # #4EC9B0
    Token.Name.Function: (220, 220, 170),      # #DCDCAA
    Token.Literal.String: (206, 145, 120),      # #CE9178
    Token.Literal.Number: (181, 206, 168),      # #B5CEA8
    Token.Comment: (106, 153, 85),             # #6A9955
    Token.Operator: (212, 212, 212),
    Token.Punctuation: (212, 212, 212),
    Token.Name: (156, 220, 254),               # #9CDCFE
    Token.Name.Variable: (156, 220, 254),
}

def get_token_color(token_type):
    curr = token_type
    while curr:
        if curr in COLOR_MAP:
            return COLOR_MAP[curr]
        curr = curr.parent
    return (212, 212, 212)

FILES = {
    "BlogPost.java": """package model;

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
}""",

    "BlogView.java": """package view;

import model.BlogPost;

public class BlogView {
    public void displayBlog(BlogPost post) {
        System.out.println("----- BLOG POST -----");
        System.out.println("ID: " + post.getId());
        System.out.println("Title: " + post.getTitle());
        System.out.println("Content: " + post.getContent());
        System.out.println("---------------------");
    }
}""",

    "BlogController.java": """package controller;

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
}""",

    "MainApp.java": """package main;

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

LEXER = JavaLexer()
TOKENIZED_CACHE = {k: list(LEXER.get_tokens(v)) for k, v in FILES.items()}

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

# Load master template from user's uploaded image
master_template = Image.open(USER_TEMPLATE_PATH).convert("RGB")

# Pre-render base templates for each active file
base_templates = {}

TAB_ORDER = ["BlogPost.java", "BlogView.java", "BlogController.java", "MainApp.java"]

for active_file in TAB_ORDER:
    tpl = master_template.copy()
    draw = ImageDraw.Draw(tpl)

    # 1. Update Title Pill in center of top bar (x=335 to x=550, y=5 to y=25)
    draw.rectangle([(335, 5), (550, 25)], fill=(30, 30, 30), outline=(50, 50, 50), width=1)
    title_pill = f"{active_file} - BlogMVC - Visual Studio Code"
    draw.text((345, 8), title_pill, fill=(200, 200, 200), font=FONT_UI)

    # 2. Clear Tab Bar row (x=34 to 851, y=30 to 57)
    draw.rectangle([(34, 30), (851, 57)], fill=(24, 24, 24))

    # Render Tabs
    tab_x = 34
    for fname in TAB_ORDER:
        is_act = (fname == active_file)
        tab_w = 125
        bg_col = (30, 30, 30) if is_act else (24, 24, 24)
        draw.rectangle([(tab_x, 30), (tab_x + tab_w, 57)], fill=bg_col)
        if is_act:
            draw.line([(tab_x, 30), (tab_x + tab_w, 30)], fill=(0, 122, 204), width=2)
        
        # Tiny Java badge (red/orange box with J)
        jx, jy = tab_x + 8, 39
        draw.rectangle([(jx, jy), (jx + 9, jy + 11)], fill=(224, 102, 102))
        draw.text((jx + 2, jy - 1), "J", fill=(255, 255, 255), font=FONT_UI)

        txt_col = (255, 255, 255) if is_act else (140, 140, 140)
        draw.text((tab_x + 22, 36), fname, fill=txt_col, font=FONT_UI)
        draw.text((tab_x + tab_w - 15, 36), "×", fill=(140, 140, 140), font=FONT_UI)
        draw.line([(tab_x + tab_w, 30), (tab_x + tab_w, 57)], fill=(35, 35, 35), width=1)
        tab_x += tab_w

    # 3. Clear Editor area (x=34 to 851, y=58 to 411)
    draw.rectangle([(34, 58), (851, 411)], fill=(24, 24, 24))

    # 4. Clear Terminal body area (x=34 to 851, y=438 to 585)
    draw.rectangle([(34, 438), (851, 585)], fill=(24, 24, 24))

    base_templates[active_file] = tpl

print("Base templates created for all 4 files.")

def render_editor(draw, full_tokens, char_count, cursor_visible):
    tokens = get_tokens_for_char_count(full_tokens, char_count)
    start_x = 70
    start_y = 66
    line_h = 17
    gutter_x = 42

    cur_line = 1
    cur_x = start_x
    cur_y = start_y

    draw.text((gutter_x, cur_y), str(cur_line), fill=(100, 100, 100), font=FONT_CODE)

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
                if cur_y > 400:
                    break
                draw.text((gutter_x, cur_y), str(cur_line), fill=(100, 100, 100), font=FONT_CODE)
            if part:
                draw.text((cur_x, cur_y), part, fill=color, font=FONT_CODE)
                bbox = FONT_CODE.getbbox(part)
                cur_x += (bbox[2] - bbox[0])
            last_x = cur_x
            last_y = cur_y
        if cur_y > 400:
            break

    if cursor_visible and last_y <= 400:
        draw.rectangle([(last_x + 1, last_y + 1), (last_x + 2, last_y + 14)], fill=(255, 255, 255))

def render_terminal(draw, lines, prompt_cursor_visible):
    start_y = 442
    line_h = 15
    cur_y = start_y
    text_x = 42

    for line in lines:
        if cur_y > 575:
            break
        if line.startswith("----- BLOG POST -----") or line.startswith("---------------------"):
            draw.text((text_x, cur_y), line, fill=(0, 204, 255), font=FONT_TERM_BOLD)
        elif line.startswith("PS C:\\"):
            draw.text((text_x, cur_y), line, fill=(240, 240, 240), font=FONT_TERM)
        elif line.startswith("ID:") or line.startswith("Title:") or line.startswith("Content:"):
            draw.text((text_x, cur_y), line, fill=(255, 255, 255), font=FONT_TERM)
        else:
            draw.text((text_x, cur_y), line, fill=(200, 200, 200), font=FONT_TERM)
        cur_y += line_h

    if prompt_cursor_visible and lines:
        last_line = lines[-1]
        if last_line.startswith("PS C:\\"):
            bbox = FONT_TERM.getbbox(last_line)
            cur_x = text_x + (bbox[2] - bbox[0])
            draw.rectangle([(cur_x + 1, cur_y - line_h + 2), (cur_x + 7, cur_y - line_h + 13)], fill=(200, 200, 200))

def draw_mouse(draw, x, y):
    pts = [
        (x, y),
        (x, y + 14),
        (x + 3, y + 11),
        (x + 6, y + 17),
        (x + 9, y + 16),
        (x + 6, y + 10),
        (x + 10, y + 10),
    ]
    shadow_pts = [(px + 1, py + 1) for px, py in pts]
    draw.polygon(shadow_pts, fill=(0, 0, 0, 100))
    draw.polygon(pts, outline=(0, 0, 0), fill=(255, 255, 255), width=1)

def get_mouse_pos(t):
    if t < 5.0:
        return (500, 300)
    elif 5.0 <= t < 10.0:
        prog = (t - 5.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(500 + prog * (80 - 500)), int(300 + prog * (45 - 300)))
    elif 10.0 <= t < 15.0:
        return (80, 45) # Click BlogPost.java tab
    elif 15.0 <= t < 70.0:
        return (600, 350) # Typing BlogPost.java
    elif 70.0 <= t < 75.0:
        prog = (t - 70.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(600 + prog * (200 - 600)), int(350 + prog * (45 - 350)))
    elif 75.0 <= t < 80.0:
        return (200, 45) # Click BlogView.java tab
    elif 80.0 <= t < 125.0:
        return (600, 350) # Typing BlogView.java
    elif 125.0 <= t < 130.0:
        prog = (t - 125.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(600 + prog * (340 - 600)), int(350 + prog * (45 - 350)))
    elif 130.0 <= t < 135.0:
        return (340, 45) # Click BlogController.java tab
    elif 135.0 <= t < 175.0:
        return (600, 350) # Typing BlogController.java
    elif 175.0 <= t < 180.0:
        prog = (t - 175.0) / 5.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(600 + prog * (460 - 600)), int(350 + prog * (45 - 350)))
    elif 180.0 <= t < 185.0:
        return (460, 45) # Click MainApp.java tab
    elif 185.0 <= t < 225.0:
        return (600, 350) # Typing MainApp.java
    elif 225.0 <= t < 232.0:
        prog = (t - 225.0) / 7.0
        prog = 0.5 - 0.5 * math.cos(prog * math.pi)
        return (int(600 + prog * (200 - 600)), int(350 + prog * (425 - 350)))
    elif 232.0 <= t < 260.0:
        return (200, 425) # Inside terminal
    else:
        return (800, 500) # Resting unobtrusively while output is displayed

CMD_CD = "cd C:\\BlogMVC"
CMD_JAVAC = "javac model\\BlogPost.java view\\BlogView.java controller\\BlogController.java main\\MainApp.java"
CMD_JAVA = "java main.MainApp"

OUTPUT_LINES = [
    "----- BLOG POST -----",
    "ID: 1",
    "Title: MVC Architecture",
    "Content: MVC separates application logic into Model, View, and Controller.",
    "---------------------"
]

writer = imageio.get_writer(
    OUTPUT_FILENAME,
    fps=FPS,
    codec='libx264',
    pixelformat='yuv420p',
    macro_block_size=1,
    quality=8
)

print(f"Generating {TOTAL_FRAMES} frames ({TOTAL_SECONDS}s at {FPS} FPS)...")
start_time = time.time()

for frame_idx in range(TOTAL_FRAMES):
    t = frame_idx / FPS
    cursor_visible = (int(t * 2) % 2 == 0)

    # 1. Determine active file and typing progress
    if t < 75.0:
        active_tab = "BlogPost.java"
        total_chars = len(FILES["BlogPost.java"])
        if t < 15.0:
            char_count = 0
        elif t < 70.0:
            char_count = int(total_chars * ((t - 15.0) / 55.0))
        else:
            char_count = total_chars

    elif t < 130.0:
        active_tab = "BlogView.java"
        total_chars = len(FILES["BlogView.java"])
        if t < 80.0:
            char_count = 0
        elif t < 125.0:
            char_count = int(total_chars * ((t - 80.0) / 45.0))
        else:
            char_count = total_chars

    elif t < 180.0:
        active_tab = "BlogController.java"
        total_chars = len(FILES["BlogController.java"])
        if t < 135.0:
            char_count = 0
        elif t < 175.0:
            char_count = int(total_chars * ((t - 135.0) / 40.0))
        else:
            char_count = total_chars

    else:
        active_tab = "MainApp.java"
        total_chars = len(FILES["MainApp.java"])
        if t < 185.0:
            char_count = 0
        elif t < 225.0:
            char_count = int(total_chars * ((t - 185.0) / 40.0))
        else:
            char_count = total_chars

    frame = base_templates[active_tab].copy()
    draw = ImageDraw.Draw(frame)

    # Draw code in editor
    render_editor(draw, TOKENIZED_CACHE[active_tab], char_count, cursor_visible)

    # 2. Terminal state (starts at 225s, continues to 300s = 75 seconds!)
    term_lines = []
    initial_prompt = "PS C:\\Users\\sanja\\AppData\\Local\\Programs\\Microsoft VS Code>"

    if t < 225.0:
        term_lines = [initial_prompt]
    elif t < 232.0:
        typed = int(len(CMD_CD) * ((t - 225.0) / 7.0))
        term_lines = [f"{initial_prompt} {CMD_CD[:typed]}"]
    elif t < 235.0:
        term_lines = [
            f"{initial_prompt} {CMD_CD}",
            "PS C:\\BlogMVC>"
        ]
    elif t < 248.0:
        typed = int(len(CMD_JAVAC) * ((t - 235.0) / 13.0))
        term_lines = [
            f"{initial_prompt} {CMD_CD}",
            f"PS C:\\BlogMVC> {CMD_JAVAC[:typed]}"
        ]
    elif t < 252.0:
        # javac compiles
        term_lines = [
            f"{initial_prompt} {CMD_CD}",
            f"PS C:\\BlogMVC> {CMD_JAVAC}",
            "PS C:\\BlogMVC>"
        ]
    elif t < 260.0:
        typed = int(len(CMD_JAVA) * ((t - 252.0) / 8.0))
        term_lines = [
            f"{initial_prompt} {CMD_CD}",
            f"PS C:\\BlogMVC> {CMD_JAVAC}",
            f"PS C:\\BlogMVC> {CMD_JAVA[:typed]}"
        ]
    else:
        # 260s to 300s (FINAL 40 SECONDS!): Full compilation, execution, and output clearly displayed!
        term_lines = [
            f"{initial_prompt} {CMD_CD}",
            f"PS C:\\BlogMVC> {CMD_JAVAC}",
            f"PS C:\\BlogMVC> {CMD_JAVA}",
        ] + OUTPUT_LINES + ["PS C:\\BlogMVC>"]

    render_terminal(draw, term_lines, prompt_cursor_visible=cursor_visible)

    # Draw mouse
    mx, my = get_mouse_pos(t)
    draw_mouse(draw, mx, my)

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
