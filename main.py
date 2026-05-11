from math import ceil
from PIL import Image
import sys
import subprocess

inp = sys.argv[1]
out = sys.argv[2]

total_blocks = subprocess.run(['grep', 'Block count', inp], capture_output=True, text=True, check=True).stdout
free_blocks = subprocess.run(['grep', 'Free blocks', inp], capture_output=True, text=True, check=True).stdout

total_blocks = int(total_blocks.split(':')[1].strip())
free_blocks = free_blocks.split('\n')[1:]

asd = []
for l in free_blocks:
    if l.strip() == "": continue
    l = l.split(':')[1].strip()
    if l == "": continue
    for el in l.split(','):
        el = el.strip().split('-')
        if len(el) == 2:
            asd.append((int(el[0]), int(el[1])))
        elif len(el) == 1:
            asd.append((int(el[0]), int(el[0])))

free_blocks = asd

blocks_map = [False] * total_blocks
for a, b in free_blocks:
    b += 1
    blocks_map[a:b] = [True] * (b - a)

"""
<-> STR_WIDTH px
^
| STR_HEIGHT px stripe
v
^
| PAD_HEIGHT px pad
v
"""

STR_WIDTH = 1024
STR_HEIGHT = 64
PAD_HEIGHT = 3

USED_COLOR = (249, 0, 241)
FREE_COLOR = (0, 53, 132)

stripes_num = ceil(total_blocks / STR_WIDTH / STR_HEIGHT)

res_height = stripes_num * STR_HEIGHT + (stripes_num - 1) * PAD_HEIGHT

img = Image.new('RGB', (STR_WIDTH, res_height), 'black')
pixels = img.load()

# mark pixels
cur_block = 0
for cur_stripe in range(stripes_num):
    height_idx = (STR_HEIGHT + PAD_HEIGHT) * cur_stripe
    cur_w = 0
    cur_h = height_idx
    while cur_block < total_blocks and cur_w < STR_WIDTH:
        while cur_block < total_blocks and cur_h < height_idx + STR_HEIGHT:
            pixels[cur_w, cur_h] = FREE_COLOR if blocks_map[cur_block] else USED_COLOR
            cur_block += 1
            cur_h += 1
        cur_h = height_idx
        cur_w += 1

img.save(out)
