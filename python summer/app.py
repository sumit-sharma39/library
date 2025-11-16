from flask import Flask,render_template,request,redirect,url_for,session,send_file,flash
from werkzeug.security import generate_password_hash,check_password_hash
from models import db,User,Student,Book,Issue
from config import SQLALCHEMY_DATABASE_URI,SECRET_KEY
from datetime import datetime,timedelta
from utils import generate_qr,generate_barcode
import os,pandas as pd
app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']=SQLALCHEMY_DATABASE_URI
app.config['SECRET_KEY']=SECRET_KEY
db.init_app(app)
FINE_PER_DAY=5.0
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        u=User(username='admin',password_hash=generate_password_hash('admin'))
        db.session.add(u);db.session.commit()
@app.route('/')
def index():
    if session.get('user'):return redirect(url_for('dashboard'))
    return redirect(url_for('login'))
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        uname=request.form['username'];pwd=request.form['password']
        user=User.query.filter_by(username=uname).first()
        if user and check_password_hash(user.password_hash,pwd):
            session['user']=user.username;return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')
@app.route('/logout')
def logout():
    session.pop('user',None);return redirect(url_for('login'))
@app.route('/dashboard')
def dashboard():
    if not session.get('user'):return redirect(url_for('login'))
    books=Book.query.all();students=Student.query.all();issues=Issue.query.filter_by(return_date=None).all()
    return render_template('dashboard.html',books=books,students=students,issues=issues)
@app.route('/add_book',methods=['GET','POST'])
def add_book():
    if not session.get('user'):return redirect(url_for('login'))
    if request.method=='POST':
        title=request.form['title'];author=request.form.get('author');category=request.form.get('category')
        book_id=request.form['book_id'];copies=int(request.form.get('copies',1))
        b=Book(title=title,author=author,category=category,book_id=book_id,total_copies=copies,available_copies=copies)
        db.session.add(b);db.session.commit()
        qr=generate_qr(book_id,f"book_{b.id}_qr.png")
        barcode_p=generate_barcode(book_id,f"book_{b.id}_barcode.png")
        b.qr_path=qr;b.barcode_path=barcode_p;db.session.commit()
        return redirect(url_for('dashboard'))
    return render_template('add_book.html')
@app.route('/edit_book/<int:id>',methods=['GET','POST'])
def edit_book(id):
    if not session.get('user'):return redirect(url_for('login'))
    b=Book.query.get_or_404(id)
    if request.method=='POST':
        b.title=request.form['title'];b.author=request.form.get('author');b.category=request.form.get('category')
        copies=int(request.form.get('copies',b.total_copies));delta=copies-b.total_copies
        b.total_copies=copies;b.available_copies+=delta;db.session.commit();return redirect(url_for('dashboard'))
    return render_template('edit_book.html',book=b)
@app.route('/add_student',methods=['GET','POST'])
def add_student():
    if not session.get('user'):return redirect(url_for('login'))
    if request.method=='POST':
        name=request.form['name'];sid=request.form['student_id'];email=request.form.get('email')
        s=Student(name=name,student_id=sid,email=email);db.session.add(s);db.session.commit()
        generate_qr(sid,f"student_{s.id}_qr.png")
        return redirect(url_for('dashboard'))
    return render_template('add_student.html')
@app.route('/students')
def students():
    if not session.get('user'):return redirect(url_for('login'))
    students=Student.query.all();return render_template('students.html',students=students)
@app.route('/issue',methods=['GET','POST'])
def issue_book():
    if not session.get('user'):return redirect(url_for('login'))
    if request.method=='POST':
        book_id=request.form['book_id'];student_id=request.form['student_id'];due_days=int(request.form.get('due_days',14))
        book=Book.query.filter_by(book_id=book_id).first();student=Student.query.filter_by(student_id=student_id).first()
        if not book or not student or book.available_copies<1:
            return render_template('issue_book.html',error='Invalid or unavailable',books=Book.query.all(),students=Student.query.all())
        issue=Issue(book=book,student=student,issue_date=datetime.utcnow().date(),due_date=(datetime.utcnow().date()+timedelta(days=due_days)))
        book.available_copies-=1;db.session.add(issue);db.session.commit();return redirect(url_for('dashboard'))
    return render_template('issue_book.html',books=Book.query.all(),students=Student.query.all())
@app.route('/return/<int:issue_id>',methods=['GET','POST'])
def return_book(issue_id):
    if not session.get('user'):return redirect(url_for('login'))
    issue=Issue.query.get_or_404(issue_id)
    if request.method=='POST':
        issue.return_date=datetime.utcnow().date();days_late=(issue.return_date-issue.due_date).days
        fine=FINE_PER_DAY*days_late if days_late>0 else 0.0;issue.fine_paid=fine;issue.book.available_copies+=1;db.session.commit();return redirect(url_for('dashboard'))
    return render_template('return_book.html',issue=issue,fine_per_day=FINE_PER_DAY)
@app.route('/search')
def search():
    if not session.get('user'):return redirect(url_for('login'))
    q=request.args.get('q','');results=[]
    if q:results=Book.query.filter((Book.title.ilike(f"%{q}%"))|(Book.author.ilike(f"%{q}%"))|(Book.category.ilike(f"%{q}%"))|(Book.book_id.ilike(f"%{q}%"))).all()
    return render_template('search.html',results=results,q=q)
@app.route('/export_issues')
def export_issues():
    if not session.get('user'):return redirect(url_for('login'))
    issues=Issue.query.all();rows=[]
    for i in issues:
        rows.append({'book':i.book.title if i.book else '','student':i.student.name if i.student else '','issue_date':i.issue_date,'due_date':i.due_date,'return_date':i.return_date,'fine':i.fine_paid})
    df=pd.DataFrame(rows);path=os.path.join(os.path.dirname(__file__),'issues_report.csv');df.to_csv(path,index=False);return send_file(path,as_attachment=True)
if __name__=='__main__':
    app.run(debug=True)
