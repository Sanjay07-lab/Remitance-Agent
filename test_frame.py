import os
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (1920, 1080), (30, 30, 30))
draw = ImageDraw.Draw(img)

# Test fonts
font_consolas = ImageFont.truetype("C:\\Windows\\Fonts\\consola.ttf", 15)
font_segoe = ImageFont.truetype("C:\\Windows\\Fonts\\segoeui.ttf", 13)

draw.text((100, 100), "package model;", fill=(86, 156, 214), font=font_consolas)
draw.text((100, 130), "public class BlogPost {", fill=(86, 156, 214), font=font_consolas)
draw.text((100, 160), "PS C:\\BlogMVC> java main.MainApp", fill=(204, 204, 204), font=font_consolas)

img.save("test_frame.png")
print("Saved test_frame.png successfully, size:", img.size)
