#!/usr/bin/env python3
import csv, os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import db
from app.models import Question

CSV='questions.csv'
DB=os.environ.get('DATABASE_URL','sqlite:///database/app.db')

if __name__=='__main__':
    if not os.path.exists('database'):
        os.makedirs('database', exist_ok=True)
    engine = create_engine(DB, future=True)
    Session = sessionmaker(bind=engine)
    db.create_all()
    session = Session()
    if os.path.exists(CSV):
        with open(CSV,newline='',encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            count=0
            for row in reader:
                qtext = row.get('question') or row.get('Question')
                if not qtext: continue
                # skip duplicates
                if session.query(Question).filter(Question.question==qtext).first():
                    continue
                q = Question(category=row.get('category','general'), difficulty=row.get('difficulty','medium'), question=qtext, expected_answer=row.get('expected_answer',''))
                session.add(q)
                count+=1
            session.commit()
        print('Imported',count,'questions')
    else:
        print('CSV not found')
