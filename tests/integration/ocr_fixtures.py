import io
from PIL import Image,ImageDraw,ImageFont

def scan_bytes(text='Fictional supplier offer\nQuantity 10 units\nUnit price GBP 25.00\nTotal GBP 250.00\nVAT excluded. Warranty 24 months.'):
    image=Image.new('RGB',(1400,1600),'white');draw=ImageDraw.Draw(image);font=ImageFont.load_default(size=42)
    for i,line in enumerate(text.splitlines()):draw.text((90,100+i*160),line,font=font,fill='black')
    out=io.BytesIO();image.save(out,'PDF',resolution=150);image.close();return out.getvalue()

