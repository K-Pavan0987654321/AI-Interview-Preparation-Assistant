#!/usr/bin/env python3
from app import create_app, db
from app.models import User
import os

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin', email='admin@example.com', is_admin=True)
        u.set_password('ChangeMe123!')
        db.session.add(u)
        db.session.commit()
        print('Created admin user (admin / ChangeMe123!)')
    else:
        print('Admin user exists')
