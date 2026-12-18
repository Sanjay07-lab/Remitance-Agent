import os
from PIL import Image, ImageDraw, ImageFont

USER_IMG_PATH = r"C:/Users/sanja/.gemini/antigravity/brain/c2bcc43a-b893-44f6-a7a6-3f38126c3e71/.user_uploaded/media_1792589600378_0a25f487.png"
base_img = Image.open(USER_IMG_PATH).convert("RGB")

w, h = base_img.size
print(f"Loaded user template: {w}x{h}")

draw = ImageDraw.Draw(base_img)

# Clear the editor area (from x=34 to 852, y=58 to 412)
C_EDITOR_BG = (24, 24, 24)
draw.rectangle([(34, 58), (851, 411)], fill=C_EDITOR_BG)

# Clear the tab row (from x=34 to 852, y=30 to 57)
C_TAB_BAR_BG = (24, 24, 24)
draw.rectangle([(34, 30), (851, 57)], fill=C_TAB_BAR_BG)

# Draw clean tab
FONT_UI = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 10)
FONT_CODE = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 11)

# Tab 1: BlogPost.java (active)
draw.rectangle([(34, 30), (160, 57)], fill=(30, 30, 30))
draw.line([(34, 30), (160, 30)], fill=(0, 122, 204), width=1)
draw.text((45, 37), "☕ BlogPost.java", fill=(255, 255, 255), font=FONT_UI)
draw.text((145, 37), "×", fill=(160, 160, 160), font=FONT_UI)

# Inactive tabs
draw.rectangle([(161, 30), (280, 57)], fill=(24, 24, 24))
draw.text((170, 37), "☕ BlogView.java", fill=(140, 140, 140), font=FONT_UI)

draw.rectangle([(281, 30), (410, 57)], fill=(24, 24, 24))
draw.text((290, 37), "☕ BlogController.java", fill=(140, 140, 140), font=FONT_UI)

draw.rectangle([(411, 30), (520, 57)], fill=(24, 24, 24))
draw.text((420, 37), "☕ MainApp.java", fill=(140, 140, 140), font=FONT_UI)

# Draw some code in editor
sample_lines = [
    (1, "package model;", (86, 156, 214)),
    (2, "", (212, 212, 212)),
    (3, "public class BlogPost {", (86, 156, 214)),
    (4, "    private int id;", (156, 220, 254)),
    (5, "    private String title;", (156, 220, 254)),
    (6, "    private String content;", (156, 220, 254)),
    (7, "", (212, 212, 212)),
    (8, "    public BlogPost(int id, String title, String content) {", (220, 220, 170)),
    (9, "        this.id = id;", (212, 212, 212)),
    (10, "        this.title = title;", (212, 212, 212)),
    (11, "        this.content = content;", (212, 212, 212)),
    (12, "    }", (212, 212, 212)),
    (13, "}", (212, 212, 212)),
]

y_code = 68
for lnum, ltext, lcol in sample_lines:
    draw.text((42, y_code), str(lnum), fill=(100, 100, 100), font=FONT_CODE)
    draw.text((70, y_code), ltext, fill=lcol, font=FONT_CODE)
    y_code += 17

# In terminal area (x=34 to 852, y=438 to 585)
draw.rectangle([(34, 438), (851, 585)], fill=C_EDITOR_BG)

term_lines = [
    "PS C:\\Users\\sanja\\AppData\\Local\\Programs\\Microsoft VS Code> cd C:\\BlogMVC",
    "PS C:\\BlogMVC> javac model\\BlogPost.java view\\BlogView.java controller\\BlogController.java main\\MainApp.java",
    "PS C:\\BlogMVC> java main.MainApp",
    "----- BLOG POST -----",
    "ID: 1",
    "Title: MVC Architecture",
    "Content: MVC separates application logic into Model, View, and Controller.",
    "---------------------",
    "PS C:\\BlogMVC> "
]

y_term = 444
for tline in term_lines:
    if tline.startswith("----- BLOG POST -----") or tline.startswith("---------------------"):
        draw.text((42, y_term), tline, fill=(0, 204, 255), font=FONT_CODE)
    elif tline.startswith("PS C:\\"):
        draw.text((42, y_term), tline, fill=(240, 240, 240), font=FONT_CODE)
    else:
        draw.text((42, y_term), tline, fill=(255, 255, 255), font=FONT_CODE)
    y_term += 15

base_img.save("test_matched_frame.png")
print("Saved test_matched_frame.png successfully.")
