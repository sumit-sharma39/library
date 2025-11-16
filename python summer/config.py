import os
BASE_DIR=os.path.abspath(os.path.dirname(__file__))
SQLALCHEMY_DATABASE_URI='sqlite:///'+os.path.join(BASE_DIR,'database.db')
SECRET_KEY='change-me-please'
UPLOAD_FOLDER=os.path.join(BASE_DIR,'static')
QR_FOLDER=os.path.join(UPLOAD_FOLDER,'qr_codes')
BARCODE_FOLDER=os.path.join(UPLOAD_FOLDER,'barcodes')
os.makedirs(QR_FOLDER,exist_ok=True)
os.makedirs(BARCODE_FOLDER,exist_ok=True)
