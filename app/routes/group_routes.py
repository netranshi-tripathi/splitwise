from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.models import Group, GroupMember, User
from app.schemas import GroupCreate, GroupResponse, AddMemberRequest, MemberResponse

router = APIRouter(prefix="/groups", tags=["Groups"])


@router.post("/", response_model=GroupResponse, status_code=201)
def create_group(group: GroupCreate, db: Session = Depends(get_db)):
    db_group = Group(name=group.name)
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group


@router.delete("/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db)):
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")
    # Remove all memberships first
    db.query(GroupMember).filter(GroupMember.group_id == group_id).delete()
    db.delete(group)
    db.commit()
    return {"message": f"Group '{group.name}' deleted"}


@router.get("/", response_model=list[GroupResponse])
def list_groups(db: Session = Depends(get_db)):
    return db.query(Group).all()


@router.get("/count")
def count_groups(db: Session = Depends(get_db)):
    total = db.query(Group).count()
    return {"count": total}


@router.post("/{group_id}/members", status_code=201)
def add_member(group_id: int, req: AddMemberRequest, db: Session = Depends(get_db)):
    # Check group exists
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    # Check user exists
    user = db.query(User).filter(User.id == req.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Add member (unique constraint prevents duplicates)
    member = GroupMember(group_id=group_id, user_id=req.user_id)
    try:
        db.add(member)
        db.commit()
        db.refresh(member)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="User is already a member of this group")

    return {"message": f"{user.name} added to {group.name}", "group_id": group_id, "user_id": req.user_id}


@router.delete("/{group_id}/members/{user_id}")
def remove_member(group_id: int, user_id: int, db: Session = Depends(get_db)):
    # Check membership exists
    member = (
        db.query(GroupMember)
        .filter(GroupMember.group_id == group_id, GroupMember.user_id == user_id)
        .first()
    )
    if not member:
        raise HTTPException(status_code=404, detail="Membership not found")

    db.delete(member)
    db.commit()
    return {"message": f"User {user_id} removed from group {group_id}"}


@router.get("/{group_id}/members", response_model=list[MemberResponse])
def list_members(group_id: int, db: Session = Depends(get_db)):
    # Check group exists
    group = db.query(Group).filter(Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    members = (
        db.query(User)
        .join(GroupMember, GroupMember.user_id == User.id)
        .filter(GroupMember.group_id == group_id)
        .all()
    )
    return members
