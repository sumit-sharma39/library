from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
db=SQLAlchemy()
class User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(80),unique=True,nullable=False)
    password_hash=db.Column(db.String(200),nullable=False)
class Student(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(120),nullable=False)
    student_id=db.Column(db.String(50),unique=True,nullable=False)
    email=db.Column(db.String(120))
class Book(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    title=db.Column(db.String(200),nullable=False)
    author=db.Column(db.String(200))
    category=db.Column(db.String(100))
    book_id=db.Column(db.String(100),unique=True,nullable=False)
    total_copies=db.Column(db.Integer,default=1)
    available_copies=db.Column(db.Integer,default=1)
    qr_path=db.Column(db.String(300))
    barcode_path=db.Column(db.String(300))
class Issue(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    book_id_fk=db.Column(db.Integer,db.ForeignKey('book.id'))
    student_id_fk=db.Column(db.Integer,db.ForeignKey('student.id'))
    issue_date=db.Column(db.Date,default=datetime.utcnow)
    due_date=db.Column(db.Date)
    return_date=db.Column(db.Date,nullable=True)
    fine_paid=db.Column(db.Float,default=0.0)
    book=db.relationship('Book',backref='issues')
    student=db.relationship('Student',backref='issues')
