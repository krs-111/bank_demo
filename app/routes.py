from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import or_

from . import db
from .models import Account, Purchase, Transfer, User


bp = Blueprint("bank", __name__)


def _get_account(user_id: int) -> Account:
    account = Account.query.filter_by(user_id=user_id).first()
    if account is None:
        abort(404, description="Account not found")
    return account


@db.event.listens_for(User, "after_insert")
def create_account(mapper, connection, target):
    connection.execute(
        Account.__table__.insert(),
        {"user_id": target.id, "balance": 0},
    )


@bp.before_app_first_request
def ensure_accounts():
    # Ensure accounts exist for existing users (if any created programmatically)
    for user in User.query.all():
        if not user.account:
            account = Account(user_id=user.id, balance=0)
            db.session.add(account)
    db.session.commit()


@bp.route("/")
def index():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("index.html", users=users)


@bp.route("/users", methods=["POST"])
def register_user():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not username or not password:
        flash("Username and password are required", "error")
        return redirect(url_for("bank.index"))

    if User.query.filter_by(username=username).first():
        flash("Username already exists", "error")
        return redirect(url_for("bank.index"))

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    flash(f"User {username} registered with a new account.", "success")
    return redirect(url_for("bank.view_user", user_id=user.id))


@bp.route("/users/<int:user_id>")
def view_user(user_id):
    user = User.query.get_or_404(user_id)
    account = _get_account(user_id)

    transfers = (
        Transfer.query.filter(
            or_(
                Transfer.sender_account_id == account.id,
                Transfer.recipient_account_id == account.id,
            )
        )
        .order_by(Transfer.created_at.desc())
        .all()
    )

    purchases = (
        Purchase.query.filter_by(account_id=account.id)
        .order_by(Purchase.created_at.desc())
        .all()
    )

    other_users = (
        User.query.filter(User.id != user.id)
        .order_by(User.username)
        .all()
    )

    return render_template(
        "user_detail.html",
        user=user,
        account=account,
        transfers=transfers,
        purchases=purchases,
        other_users=other_users,
    )


@bp.route("/purchases", methods=["POST"])
def create_purchase():
    user_id = request.form.get("user_id", type=int)
    amount = request.form.get("amount", type=int)
    description = request.form.get("description", "").strip() or "Virtual point purchase"

    if amount is None or amount <= 0:
        flash("Purchase amount must be a positive integer", "error")
        return redirect(request.referrer or url_for("bank.index"))

    account = _get_account(user_id)
    account.balance += amount
    purchase = Purchase(account_id=account.id, amount=amount, description=description)

    db.session.add(purchase)
    db.session.commit()

    flash(f"Added {amount} points to {account.user.username}'s account.", "success")
    return redirect(url_for("bank.view_user", user_id=user_id))


@bp.route("/transfers", methods=["POST"])
def create_transfer():
    sender_id = request.form.get("sender_id", type=int)
    recipient_id = request.form.get("recipient_id", type=int)
    amount = request.form.get("amount", type=int)
    note = request.form.get("note", "").strip() or None

    if sender_id == recipient_id:
        flash("Cannot transfer points to the same account", "error")
        return redirect(request.referrer or url_for("bank.index"))

    if amount is None or amount <= 0:
        flash("Transfer amount must be a positive integer", "error")
        return redirect(request.referrer or url_for("bank.index"))

    sender_account = _get_account(sender_id)
    recipient_account = _get_account(recipient_id)

    if sender_account.balance < amount:
        flash("Insufficient points to complete the transfer", "error")
        return redirect(request.referrer or url_for("bank.index"))

    sender_account.balance -= amount
    recipient_account.balance += amount

    transfer = Transfer(
        sender_account_id=sender_account.id,
        recipient_account_id=recipient_account.id,
        amount=amount,
        note=note,
    )

    db.session.add(transfer)
    db.session.commit()

    flash(
        f"Transferred {amount} points from {sender_account.user.username} to {recipient_account.user.username}.",
        "success",
    )
    return redirect(url_for("bank.view_user", user_id=sender_id))
