from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Expense, Group, GroupMember, User
from app.schemas import ExpenseCreate, ExpenseResponse

router = APIRouter(tags=["Expenses"])


@router.post("/expenses", response_model=ExpenseResponse, status_code=201)
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    # Check group exists
    group = db.query(Group).filter(Group.id == expense.group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # Check payer exists
    payer = db.query(User).filter(User.id == expense.paid_by).first()
    if not payer:
        raise HTTPException(status_code=404, detail="User not found")

    # Check group has at least one member
    member_count = db.query(GroupMember).filter(GroupMember.group_id == expense.group_id).count()
    if member_count == 0:
        raise HTTPException(status_code=400, detail="Group has no members")

    # Check payer is a member of the group
    is_member = (
        db.query(GroupMember)
        .filter(GroupMember.group_id == expense.group_id, GroupMember.user_id == expense.paid_by)
        .first()
    )
    if not is_member:
        raise HTTPException(status_code=400, detail="Payer is not a member of this group")

    # Create expense
    db_expense = Expense(
        group_id=expense.group_id,
        paid_by=expense.paid_by,
        amount=expense.amount,
        description=expense.description,
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)

    return ExpenseResponse(
        id=db_expense.id,
        group_id=db_expense.group_id,
        paid_by=db_expense.paid_by,
        paid_by_name=payer.name,
        amount=db_expense.amount,
        description=db_expense.description,
        created_at=str(db_expense.created_at),
    )


@router.get("/groups/{group_id}/expenses", response_model=list[ExpenseResponse])
def list_expenses(group_id: int, db: Session = Depends(get_db)):
    # Check group exists
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    expenses = db.query(Expense).filter(Expense.group_id == group_id).all()

    result = []
    for exp in expenses:
        payer = db.query(User).filter(User.id == exp.paid_by).first()
        result.append(
            ExpenseResponse(
                id=exp.id,
                group_id=exp.group_id,
                paid_by=exp.paid_by,
                paid_by_name=payer.name,
                amount=exp.amount,
                description=exp.description,
                created_at=str(exp.created_at),
            )
        )

    return result
