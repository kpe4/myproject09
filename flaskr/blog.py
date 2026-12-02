import sqlite3
from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)
from werkzeug.exceptions import abort

from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint('blog', __name__)

@bp.route('/')
def index():
    db = get_db()
    user_id = g.user['id'] if g.user else None
    sort = request.args.get('sort', 'new')
    search = request.args.get('search', '').strip()

    if sort not in ('new', 'old'):
        sort = 'new'

    order = 'DESC' if sort == 'new' else 'ASC'

    posts = db.execute(
        'SELECT p.id, title, body, created, author_id, username,'
        ' (SELECT COUNT(*) FROM post_like pl WHERE pl.post_id = p.id) AS like_count,'
        ' (SELECT COUNT(*) FROM post_like pl WHERE pl.post_id = p.id AND pl.user_id = ?) AS liked'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' WHERE p.title LIKE ?'
        f' ORDER BY created {order}',
        (user_id, f'%{search}%')
    ).fetchall()

    post_tags = {}

    for post in posts:
        post_tags[post['id']] = db.execute(
            'SELECT tag.name FROM tag'
            ' JOIN post_tag ON tag.id = post_tag.tag_id'
            ' WHERE post_tag.post_id = ?',
            (post['id'],)
        ).fetchall()

    return render_template('blog/index.html', posts=posts, post_tags=post_tags, sort=sort, search=search)

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    allowed_tags = ['Python', 'Flask', 'HTML', 'CSS', 'JavaScript', 'SQL']

    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        tags = request.form['tags']
        error = None

        selected_tags = [tag.strip() for tag in tags.split(',') if tag.strip()]

        if not title:
            error = 'Title is required.'
        elif any(tag.lower() not in [t.lower() for t in allowed_tags] for tag in selected_tags):
            error = 'Такого тега не существует.'

        if error is not None:
            flash(error, 'error')
        else:
            db = get_db()

    try:
        db.execute(
            'INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)',
            (title, body, g.user['id'])
        )
        post_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

        for tag in selected_tags:
            tag = next(t for t in allowed_tags if t.lower() == tag.lower())
            db.execute(
                'INSERT OR IGNORE INTO tag (name) VALUES (?)',
                (tag,)
            )
            tag_id = db.execute(
                'SELECT id FROM tag WHERE name = ?',
                (tag,)
            ).fetchone()['id']
            db.execute(
                'INSERT OR IGNORE INTO post_tag (post_id, tag_id) VALUES (?, ?)',
                (post_id, tag_id)
            )

        db.commit()
    except sqlite3.Error:
        db.rollback()
        flash('Не удалось сохранить публикацию.', 'error')
        return redirect(url_for('blog.create'))

    return redirect(url_for('blog.index'))

    return render_template('blog/create.html')



def get_post(id, check_author=True):
    post = get_db().execute(
        'SELECT p.id, title, body, created, author_id, username'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' WHERE p.id = ?',
        (id,)
    ).fetchone()

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post['author_id'] != g.user['id']:
        abort(403)

    return post


@bp.route('/<int:id>/update', methods=('GET', 'POST'))
@login_required
def update(id):
    post = get_post(id)

    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        error = None

        if not title:
            error = 'Title is required.'

        if error is not None:
            flash(error, 'error')
        else:
            db = get_db()
            db.execute(
                'UPDATE post SET title = ?, body = ?'
                ' WHERE id = ?',
                (title, body, id)
            )
            db.commit()
            return redirect(url_for('blog.index'))

    return render_template('blog/update.html', post=post)


@bp.route('/<int:id>/delete', methods=('POST',))
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    db.execute('DELETE FROM post WHERE id = ?', (id,))
    db.commit()

    return redirect(url_for('blog.index'))


@bp.route('/<int:id>/like', methods=('POST',))
@login_required
def like(id):
    post = get_post(id, check_author=False)
    db = get_db()

    liked = db.execute(
        'SELECT id FROM post_like WHERE post_id = ? AND user_id = ?',
        (id, g.user['id'])
    ).fetchone()

    if liked is None:
        db.execute(
            'INSERT INTO post_like (post_id, user_id) VALUES (?, ?)',
            (id, g.user['id'])
        )
    else:
        db.execute(
            'DELETE FROM post_like WHERE post_id = ? AND user_id = ?',
            (id, g.user['id'])
        )

    db.commit()

    return redirect(url_for('blog.index'))

@bp.route('/user/<username>')
def user_posts(username):
    db = get_db()

    user = db.execute(
        'SELECT * FROM user WHERE username = ?',
        (username,)
    ).fetchone()

    if user is None:
        abort(404)

    posts = db.execute(
        'SELECT p.id, title, body, created, author_id, username,'
        ' (SELECT COUNT(*) FROM post_like pl WHERE pl.post_id = p.id) AS like_count'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' WHERE p.author_id = ?'
        ' ORDER BY created DESC',
        (user['id'],)
    ).fetchall()

    return render_template('blog/user_posts.html', user=user, posts=posts)
