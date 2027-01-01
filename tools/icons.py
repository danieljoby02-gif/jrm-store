# Makes the browser tab icon and phone icon from the red K tile of the Kitex logo. Run once: python3 tools/icons.py
from PIL import Image, ImageDraw
L = Image.open('static/kitex-logo.png').convert('RGBA')
k = Image.alpha_composite(Image.new('RGBA', L.size, 'white'), L).crop((20, 56, 116, 152)).resize((768, 768), Image.LANCZOS)
m = Image.new('L', (768, 768), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 767, 767), 120, fill=255)
r = k.copy(); r.putalpha(m)
r.resize((256, 256), Image.LANCZOS).save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
r.resize((192, 192), Image.LANCZOS).save('static/icon-192.png')
k.convert('RGB').resize((180, 180), Image.LANCZOS).save('apple-touch-icon.png')
