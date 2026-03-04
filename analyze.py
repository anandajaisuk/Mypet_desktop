import sys
from PIL import Image
import json

def analyze_image(path):
    try:
        img = Image.open(path).convert('RGBA')
        w, h = img.size
        print(f"Image size: {w}x{h}")
        alpha = img.split()[-1]
        
        # Find row boundaries (horizontal slicing)
        rows_with_pixels = []
        for y in range(h):
            row_alpha = [alpha.getpixel((x, y)) for x in range(w)]
            if any(a > 0 for a in row_alpha):
                rows_with_pixels.append(y)
                
        # Group into contiguous blocks
        row_blocks = []
        if rows_with_pixels:
            start = rows_with_pixels[0]
            prev = rows_with_pixels[0]
            for y in rows_with_pixels[1:]:
                if y != prev + 1:
                    row_blocks.append((start, prev))
                    start = y
                prev = y
            row_blocks.append((start, prev))
            
        print(f"Row blocks: {row_blocks}")
        
        # Sliced frames
        frames = []
        for r_start, r_end in row_blocks:
            cols_with_pixels = []
            for x in range(w):
                col_alpha = [alpha.getpixel((x, y)) for y in range(r_start, r_end + 1)]
                if any(a > 0 for a in col_alpha):
                    cols_with_pixels.append(x)
                    
            if not cols_with_pixels: continue
            
            c_start = cols_with_pixels[0]
            c_prev = c_start
            for x in cols_with_pixels[1:]:
                if x != c_prev + 1:
                    frames.append({"x": c_start, "y": r_start, "w": c_prev - c_start + 1, "h": r_end - r_start + 1})
                    c_start = x
                c_prev = x
            frames.append({"x": c_start, "y": r_start, "w": c_prev - c_start + 1, "h": r_end - r_start + 1})
            
        print(f"Found {len(frames)} frames by tight bounding box. Generating JSON...")
        
        with open('frames.json', 'w') as f:
            json.dump({"frames": frames}, f, indent=4)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    analyze_image("Generated Image February 24, 2026 - 2_25PM.jpg-Photoroom.png")
