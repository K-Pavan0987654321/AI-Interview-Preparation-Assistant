from flask import Blueprint, render_template, jsonify, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Question, Attempt
from datetime import datetime

practice_bp = Blueprint('practice', __name__)

@practice_bp.route('/practice')
def practice():
    q = Question.query.order_by(db.func.random()).first()
    return render_template('practice.html', question=q)

@practice_bp.route('/api/random_question')
def random_question_api():
    q = Question.query.order_by(db.func.random()).first()
    if not q:
        return jsonify({'error':'no questions'}), 404
    return jsonify({'id':q.id,'category':q.category,'difficulty':q.difficulty,'question':q.question})

@practice_bp.route('/practice/answer', methods=['POST'])
@login_required
def submit_answer():
    question_id = request.form.get('question_id')
    user_answer = request.form.get('answer','').strip()
    if not question_id or not user_answer:
        flash('Provide an answer','warning')
        return redirect(url_for('practice.practice'))
    q = Question.query.get(question_id)
    if not q:
        flash('Question not found','danger')
        return redirect(url_for('practice.practice'))
    att = Attempt(user_id=current_user.id, question_id=q.id, user_answer=user_answer)
    db.session.add(att)
    db.session.commit()
    return redirect(url_for('practice.evaluate', attempt_id=att.id))

@practice_bp.route('/practice/evaluate/<int:attempt_id>')
@login_required
def evaluate(attempt_id):
    att = Attempt.query.get_or_404(attempt_id)
    if att.user_id != current_user.id:
        flash('Not authorized','danger')
        return redirect(url_for('practice.practice'))
    q = Question.query.get(att.question_id)
    from evaluator import evaluate_answer
    score, feedback = evaluate_answer(att.user_answer or '', q.expected_answer or '')
    return render_template('evaluate.html', attempt=att, question=q, suggested_score=score, auto_feedback=feedback)
