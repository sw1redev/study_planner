from flask import Flask, render_template, redirect, url_for, flash, request, abort
from config import Config
from models import db, User, Task
from forms import RegisterForm, LoginForm, TaskForm
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    login = LoginManager(app)
    login.login_view = 'login'

    @login.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.before_request
    def create_tables():
        db.create_all()

    @app.route('/')
    @login_required
    def index():
        q = request.args.get('q', '').strip()
        filter_status = request.args.get('status', 'all')
        subject = request.args.get('subject', '').strip()

        tasks = Task.query.filter_by(user_id=current_user.id)

        if q:
            tasks = tasks.filter(Task.title.ilike(f'%{q}%') | Task.description.ilike(f'%{q}%'))

        if subject:
            tasks = tasks.filter(Task.subject.ilike(f'%{subject}%'))

        if filter_status == 'done':
            tasks = tasks.filter_by(completed=True)
        elif filter_status == 'pending':
            tasks = tasks.filter_by(completed=False)

        # order: incomplete urgent first, then due date
        tasks = tasks.order_by(Task.completed.asc(), Task.priority.asc(), Task.due_date.asc().nulls_last(), Task.created_at.desc()).all()

        return render_template('index.html', tasks=tasks, q=q, filter_status=filter_status, subject=subject)

    @app.route('/register', methods=['GET','POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter((User.username==form.username.data) | (User.email==form.email.data)).first():
                flash('Користувач з таким імʼям або email вже існує.')
                return render_template('register.html', form=form)
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Реєстрація пройшла успішно. Увійдіть, будь ласка.')
            return redirect(url_for('login'))
        return render_template('register.html', form=form)

    @app.route('/login', methods=['GET','POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user is None or not user.check_password(form.password.data):
                flash('Невірне імʼя користувача або пароль')
                return render_template('login.html', form=form)
            login_user(user)
            return redirect(url_for('index'))
        return render_template('login.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Ви вийшли.')
        return redirect(url_for('login'))

    @app.route('/task/new', methods=['GET','POST'])
    @login_required
    def task_new():
        form = TaskForm()
        if form.validate_on_submit():
            t = Task(
                title=form.title.data,
                subject=form.subject.data,
                description=form.description.data,
                due_date=form.due_date.data,
                priority=form.priority.data,
                completed=form.completed.data or False,
                owner=current_user
            )
            db.session.add(t)
            db.session.commit()
            flash('Завдання створено.')
            return redirect(url_for('index'))
        return render_template('task_form.html', form=form, action='New')

    @app.route('/task/<int:task_id>/edit', methods=['GET','POST'])
    @login_required
    def task_edit(task_id):
        t = Task.query.get_or_404(task_id)
        if t.user_id != current_user.id:
            abort(403)
        form = TaskForm(obj=t)
        if form.validate_on_submit():
            form.populate_obj(t)
            db.session.commit()
            flash('Завдання оновлено.')
            return redirect(url_for('index'))
        return render_template('task_form.html', form=form, action='Edit')

    @app.route('/task/<int:task_id>/delete', methods=['POST'])
    @login_required
    def task_delete(task_id):
        t = Task.query.get_or_404(task_id)
        if t.user_id != current_user.id:
            abort(403)
        db.session.delete(t)
        db.session.commit()
        flash('Завдання видалено.')
        return redirect(url_for('index'))

    @app.route('/task/<int:task_id>/toggle', methods=['POST'])
    @login_required
    def task_toggle(task_id):
        t = Task.query.get_or_404(task_id)
        if t.user_id != current_user.id:
            abort(403)
        t.completed = not t.completed
        db.session.commit()
        return redirect(url_for('index'))

    @app.route('/task/<int:task_id>')
    @login_required
    def task_view(task_id):
        t = Task.query.get_or_404(task_id)
        if t.user_id != current_user.id:
            abort(403)
        return render_template('view_task.html', task=t)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
