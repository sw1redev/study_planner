from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, DateField, SelectField, BooleanField
from wtforms.validators import DataRequired, Length, Email, EqualTo, Optional

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(3, 80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(6, 128)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

class TaskForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(1, 150)])
    subject = StringField('Subject', validators=[Optional(), Length(0,80)])
    description = TextAreaField('Description', validators=[Optional(), Length(0,2000)])
    due_date = DateField('Due date', validators=[Optional()], format='%Y-%m-%d')
    priority = SelectField('Priority', coerce=int, choices=[(1,'High'), (2,'Medium'), (3,'Low')])
    completed = BooleanField('Completed')
    submit = SubmitField('Save')
