from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models import Question, User, Attempt
from admin.forms import QuestionForm
from functools import wraps
from sqlalchemy import func, or_

admin_bp = Blueprint('admin', __name__, url_prefix='/admin', template_folder='../templates/admin')

def admin_required(f):
    @wraps(f)
    @login_required
    def wrapped(*args, **kwargs):
        from flask_login import current_user
        if not getattr(current_user, 'is_admin', False):
            flash('Admin only', 'danger')
            return redirect(url_for('practice.practice'))
        return f(*args, **kwargs)
    return wrapped

@admin_bp.route('/')
@admin_required
def dashboard():
    user_count = User.query.count()
    question_count = Question.query.count()
    attempt_count = Attempt.query.count()
    recent_questions = Question.query.order_by(Question.created_at.desc()).limit(6).all()
    top_users = User.query.limit(6).all()
    recent_activity = []
    return render_template('admin/dashboard.html', user_count=user_count, question_count=question_count, attempt_count=attempt_count, recent_questions=recent_questions, top_users=top_users, recent_activity=recent_activity, score_trend_labels=['Day 1','Day 2','Day 3'], score_trend_values=[70,75,78])

@admin_bp.route('/questions')
@admin_required
def questions():
    q = request.args.get('q','').strip()
    query = Question.query
    if q:
        kw = f"%{q}%"
        query = query.filter(or_(Question.question.ilike(kw), Question.expected_answer.ilike(kw)))
    page = int(request.args.get('page',1))
    pagination = query.order_by(Question.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/questions.html', questions=pagination.items, pagination=pagination, page_url=lambda p: url_for('admin.questions', page=p, q=q), current_filters={'q':q})

@admin_bp.route('/questions/add', methods=['GET','POST'])
@admin_required
def add_question():
    form = QuestionForm()
    if form.validate_on_submit():
        q = Question(category=form.category.data, difficulty=form.difficulty.data, question=form.question.data, expected_answer=form.expected_answer.data)
        db.session.add(q)
        db.session.commit()
        flash('Added','success')
        return redirect(url_for('admin.questions'))
    return render_template('admin/question_form.html', form=form, action='Add')

@admin_bp.route('/users')
@admin_required
def users():
    page = int(request.args.get('page',1))
    pagination = User.query.order_by(User.id.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/users.html', users=pagination.items, pagination=pagination, page_url=lambda p: url_for('admin.users', page=p))
