from flask import Blueprint, render_template, request, url_for
from app.models import Question
from sqlalchemy import or_, func

search_bp = Blueprint('search', __name__)

@search_bp.route('/search')
def search():
    category = (request.args.get('category') or '').strip()
    difficulty = (request.args.get('difficulty') or '').strip()
    keyword = (request.args.get('keyword') or '').strip()
    page = int(request.args.get('page',1))
    query = Question.query
    if category:
        query = query.filter(func.lower(Question.category)==category.lower())
    if difficulty:
        query = query.filter(func.lower(Question.difficulty)==difficulty.lower())
    if keyword:
        kw = f"%{keyword}%"
        query = query.filter(or_(Question.question.ilike(kw), Question.expected_answer.ilike(kw)))
    pagination = query.order_by(Question.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    def page_url(p):
        args = {}
        if category: args['category']=category
        if difficulty: args['difficulty']=difficulty
        if keyword: args['keyword']=keyword
        args['page']=p
        return url_for('search.search', **args)
    return render_template('search.html', results=pagination.items, pagination=pagination, page_url=page_url, categories=[], difficulties=[], current_filters={'category':category,'difficulty':difficulty,'keyword':keyword}, filters_applied=[])
