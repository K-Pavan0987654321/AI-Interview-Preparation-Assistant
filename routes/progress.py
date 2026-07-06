from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.models import Attempt
from app import db
from datetime import date
from sqlalchemy import func

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/progress')
@login_required
def progress_page():
    return render_template('progress.html')

@progress_bp.route('/api/progress-data')
@login_required
def progress_data():
    date_col = getattr(Attempt, 'interview_date', None) or getattr(Attempt, 'created_at', None)
    if date_col is None:
        rows = db.session.query(Attempt.id, Attempt.score).filter(Attempt.user_id==current_user.id, Attempt.score!=None).all()
        labels = [str(i+1) for i in range(len(rows))]
        scores = [float(r[1]) for r in rows]
        raw = [{'index':i+1,'id':r[0],'score':float(r[1])} for i,r in enumerate(rows)]
        return jsonify({'labels':labels,'scores':scores,'raw':raw})
    date_expr = func.date(date_col)
    rows = db.session.query(date_expr.label('day'), func.avg(Attempt.score).label('avg_score')).filter(Attempt.user_id==current_user.id, Attempt.score!=None).group_by(date_expr).order_by(date_expr).all()
    labels = [r[0].isoformat() if hasattr(r[0],'isoformat') else str(r[0]) for r in rows]
    scores = [round(float(r[1]),2) for r in rows]
    raw = [{'date':labels[i],'score':scores[i]} for i in range(len(labels))]
    return jsonify({'labels':labels,'scores':scores,'raw':raw})
