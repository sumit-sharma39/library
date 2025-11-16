import qrcode,barcode
from barcode.writer import ImageWriter
from config import QR_FOLDER,BARCODE_FOLDER
import os
def generate_qr(data,filename):
    path=os.path.join(QR_FOLDER,filename)
    img=qrcode.make(data)
    img.save(path)
    return path
def generate_barcode(data,filename):
    cls=barcode.get_barcode_class('code128')
    base=os.path.join(BARCODE_FOLDER,filename.replace('.png',''))
    cls(data,writer=ImageWriter()).save(base)
    return base+'.png'
