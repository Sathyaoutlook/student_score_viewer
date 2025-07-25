from flask import Flask, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scores.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    class_name = db.Column(db.String(50), nullable=False)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject = db.Column(db.String(50), nullable=False)
    score = db.Column(db.Float, nullable=False)
    max_score = db.Column(db.Float, nullable=False)
    student = db.relationship('Student', backref='scores')

@app.route('/')
def index():
    students = Student.query.all()
    return render_template('index.html', students=students)

@app.route('/api/score/<int:student_id>')
def get_scores(student_id):
    student = Student.query.get_or_404(student_id)
    scores = Score.query.filter_by(student_id=student_id).all()
    return jsonify({
        'student': {
            'id': student.id,
            'name': student.name,
            'class': student.class_name
        },
        'scores': [{
            'subject': score.subject,
            'score': score.score,
            'max_score': score.max_score,
            'percentage': round((score.score / score.max_score) * 100, 2)
        } for score in scores]
    })

def create_sample_data():
    with app.app_context():
        db.create_all()
        
        if not Student.query.first():
            students = [
                Student(name='Alice Johnson', class_name='Grade 10A'),
                Student(name='Bob Smith', class_name='Grade 10B'),
                Student(name='Charlie Brown', class_name='Grade 10A')
            ]
            db.session.add_all(students)
            db.session.commit()
            
            scores = [
                Score(student_id=1, subject='Mathematics', score=85, max_score=100),
                Score(student_id=1, subject='Science', score=92, max_score=100),
                Score(student_id=1, subject='English', score=78, max_score=100),
                Score(student_id=2, subject='Mathematics', score=72, max_score=100),
                Score(student_id=2, subject='Science', score=88, max_score=100),
                Score(student_id=2, subject='English', score=95, max_score=100),
                Score(student_id=3, subject='Mathematics', score=90, max_score=100),
                Score(student_id=3, subject='Science', score=85, max_score=100),
                Score(student_id=3, subject='English', score=82, max_score=100)
            ]
            db.session.add_all(scores)
            db.session.commit()

if __name__ == '__main__':
    create_sample_data()
    app.run(debug=True)