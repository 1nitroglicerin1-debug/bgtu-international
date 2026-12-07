import re, glob

files = glob.glob('*.html') + glob.glob('pages/*.html')
no_bg = []
no_header = []
for f in files:
    try:
        t = open(f, encoding='utf-8').read()
    except Exception as e:
        print(f, 'READ ERROR', e)
        continue
    hero_tag_m = re.search(r'<section[^>]*class="[^"]*hero[^"]*"[^>]*>', t, re.I)
    if hero_tag_m:
        start = hero_tag_m.start()
        end_m = re.search(r'</section>', t[start:], re.I)
        hero_block = t[start:start + end_m.end()] if end_m else t[start:start+2000]
        has_bg_style = 'background-image' in hero_tag_m.group(0)
        has_bg_img_in_block = 'background-image' in hero_block
        has_abs_img = bool(re.search(r'<img[^>]*class="[^"]*absolute[^"]*"', hero_block)) or bool(re.search(r'<img[^>]*style="[^"]*position:\s*absolute', hero_block))
        if not (has_bg_style or has_bg_img_in_block or has_abs_img):
            no_bg.append(f)
    if 'header.js' not in t:
        no_header.append(f)

print('=== NO HERO BACKGROUND ===')
for f in no_bg:
    print(f)
print('=== NO header.js ===')
for f in no_header:
    print(f)
