from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Expense, GroupMember, User

router = APIRouter(tags=["Balances"])


@router.get("/balances")
def get_balances(db: Session = Depends(get_db)):
    # Raw debts: debts[(debtor_id, creditor_id)] = total amount
    debts = defaultdict(float)

    # Get all expenses
    expenses = db.query(Expense).all()

    for expense in expenses:
        # Get all members of this expense's group
        members = (
            db.query(GroupMember)
            .filter(GroupMember.group_id == expense.group_id)
            .all()
        )
        member_count = len(members)
        if member_count == 0:
            continue

        share = expense.amount / member_count

        for member in members:
            # Payer does not owe themselves
            if member.user_id == expense.paid_by:
                continue
            # member owes payer their share
            debts[(member.user_id, expense.paid_by)] += share

    # Net opposite debts
    netted = {}
    processed = set()

    for (debtor_id, creditor_id), amount in debts.items():
        pair = tuple(sorted((debtor_id, creditor_id)))
        if pair in processed:
            continue
        processed.add(pair)

        forward = debts.get((debtor_id, creditor_id), 0)
        reverse = debts.get((creditor_id, debtor_id), 0)
        net = forward - reverse

        if net > 0:
            # debtor still owes creditor
            netted[(debtor_id, creditor_id)] = round(net, 2)
        elif net < 0:
            # creditor actually owes debtor
            netted[(creditor_id, debtor_id)] = round(-net, 2)
        # if net == 0, they're even — skip

    # Build response: { "UserName": { "owes": { "OtherName": amount } } }
    # Pre-fetch all user names
    user_ids = set()
    for debtor_id, creditor_id in netted:
        user_ids.add(debtor_id)
        user_ids.add(creditor_id)

    # Handle empty user_ids case
    if user_ids:
        users = {u.id: u.name for u in db.query(User).filter(User.id.in_(user_ids)).all()}
    else:
        users = {}

    result = {}
    for (debtor_id, creditor_id), amount in netted.items():
        # Skip if user was deleted
        if debtor_id not in users or creditor_id not in users:
            continue
        
        debtor_name = users[debtor_id]
        creditor_name = users[creditor_id]

        if debtor_name not in result:
            result[debtor_name] = {"owes": {}}
        result[debtor_name]["owes"][creditor_name] = amount

    return result
