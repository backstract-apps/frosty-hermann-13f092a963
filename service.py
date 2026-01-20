from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import random
import asyncio
from pathlib import Path


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    from fastapi import HTTPException

    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=422,
                    detail=f"Improper format in datetime: {date_string}",
                )
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            pass

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                pass

        raise HTTPException(
            status_code=422,
            detail=f"Improper format in datetime: {date_string}. Expected YYYY-MM-DD or DD-MM-YYYY",
        )


async def get_numbers_a(request: Request, db: Session):

    query = db.query(models.NumbersA)

    numbers_a_all = query.all()
    numbers_a_all = (
        [new_data.to_dict() for new_data in numbers_a_all]
        if numbers_a_all
        else numbers_a_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_a_all": numbers_a_all},
    }
    return res


async def get_courses(request: Request, db: Session):

    query = db.query(models.Courses)

    courses_all = query.all()
    courses_all = (
        [new_data.to_dict() for new_data in courses_all] if courses_all else courses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_all": courses_all},
    }
    return res


async def put_courses_course_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCoursesCourseId,
):
    course_id: Union[int, float] = raw_data.course_id
    course_name: str = raw_data.course_name
    description: str = raw_data.description
    created_at: datetime.datetime = raw_data.created_at

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.course_id == course_id))
    courses_edited_record = query.first()

    if courses_edited_record:
        for key, value in {
            "course_id": course_id,
            "created_at": created_at,
            "course_name": course_name,
            "description": description,
        }.items():
            setattr(courses_edited_record, key, value)

        db.commit()

        db.refresh(courses_edited_record)

        courses_edited_record = (
            courses_edited_record.to_dict()
            if hasattr(courses_edited_record, "to_dict")
            else vars(courses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_edited_record": courses_edited_record},
    }
    return res


async def put_students_student_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentsStudentId,
):
    student_id: Union[int, float] = raw_data.student_id
    name: str = raw_data.name
    email: str = raw_data.email
    age: Union[int, float] = raw_data.age
    course_id: Union[int, float] = raw_data.course_id
    created_at: str = convert_to_datetime(raw_data.created_at)

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.student_id == student_id))
    students_edited_record = query.first()

    if students_edited_record:
        for key, value in {
            "age": age,
            "name": name,
            "email": email,
            "course_id": course_id,
            "created_at": created_at,
            "student_id": student_id,
        }.items():
            setattr(students_edited_record, key, value)

        db.commit()

        db.refresh(students_edited_record)

        students_edited_record = (
            students_edited_record.to_dict()
            if hasattr(students_edited_record, "to_dict")
            else vars(students_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_edited_record": students_edited_record},
    }
    return res


async def post_students(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudents,
):
    name: str = raw_data.name

    header_authorization: str = request.headers.get("header-authorization")
    email: str = raw_data.email

    header_authorization: str = request.headers.get("header-authorization")
    age: Union[int, float] = raw_data.age

    header_authorization: str = request.headers.get("header-authorization")
    created_at: str = convert_to_datetime(raw_data.created_at)

    header_authorization: str = request.headers.get("header-authorization")
    course_id: Union[int, float] = raw_data.course_id

    header_authorization: str = request.headers.get("header-authorization")

    record_to_be_added = {
        "age": age,
        "name": name,
        "email": email,
        "course_id": course_id,
        "created_at": created_at,
    }
    new_students = models.Students(**record_to_be_added)
    db.add(new_students)
    db.commit()
    db.refresh(new_students)
    students_inserted_record = new_students.to_dict()

    import datetime
    import jwt

    secret_key = """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiYWRtaW4iOnRydWUsImlhdCI6MTUxNjIzOTAyMn0.KMUFsIDTnFmyG3nMiGM6H9FNFUROf3wh7SmqJp-QV30"""
    bs_jwt_payload = {
        "exp": int(
            (
                datetime.datetime.utcnow() + datetime.timedelta(seconds=100000)
            ).timestamp()
        ),
        "data": students_inserted_record,
    }

    jwt_secret_keys = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "cookies": request.headers.get("cookie"),
            "students_inserted_record": students_inserted_record,
        },
    }
    return res


async def post_courses(
    request: Request,
    db: Session,
    raw_data: schemas.PostCourses,
):
    course_name: str = raw_data.course_name
    description: str = raw_data.description
    created_at: datetime.datetime = raw_data.created_at

    record_to_be_added = {
        "created_at": created_at,
        "course_name": course_name,
        "description": description,
    }
    new_courses = models.Courses(**record_to_be_added)
    db.add(new_courses)
    db.commit()
    db.refresh(new_courses)
    courses_inserted_record = new_courses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_inserted_record": courses_inserted_record},
    }
    return res


async def delete_courses_course_id(
    request: Request, db: Session, course_id: Union[int, float]
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.course_id == course_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        courses_deleted = record_to_delete.to_dict()
    else:
        courses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_deleted": courses_deleted},
    }
    return res


async def post_numbers_b(
    request: Request,
    db: Session,
    raw_data: schemas.PostNumbersB,
):
    num3: Union[int, float] = raw_data.num3
    num4: Union[int, float] = raw_data.num4

    record_to_be_added = {"num3": num3, "num4": num4}
    new_numbers_b = models.NumbersB(**record_to_be_added)
    db.add(new_numbers_b)
    db.commit()
    db.refresh(new_numbers_b)
    numbers_b_inserted_record = new_numbers_b.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_b_inserted_record": numbers_b_inserted_record},
    }
    return res


async def delete_students_student_id(
    request: Request, db: Session, student_id: Union[int, float]
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.student_id == student_id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        students_deleted = record_to_delete.to_dict()
    else:
        students_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_deleted": students_deleted},
    }
    return res


async def get_numbers_b(request: Request, db: Session):

    query = db.query(models.NumbersB)

    numbers_b_all = query.all()
    numbers_b_all = (
        [new_data.to_dict() for new_data in numbers_b_all]
        if numbers_b_all
        else numbers_b_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_b_all": numbers_b_all},
    }
    return res


async def put_numbers_a_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNumbersAId,
):
    id: Union[int, float] = raw_data.id
    num1: Union[int, float] = raw_data.num1
    num2: Union[int, float] = raw_data.num2

    query = db.query(models.NumbersA)
    query = query.filter(and_(models.NumbersA.id == id))
    numbers_a_edited_record = query.first()

    if numbers_a_edited_record:
        for key, value in {"id": id, "num1": num1, "num2": num2}.items():
            setattr(numbers_a_edited_record, key, value)

        db.commit()

        db.refresh(numbers_a_edited_record)

        numbers_a_edited_record = (
            numbers_a_edited_record.to_dict()
            if hasattr(numbers_a_edited_record, "to_dict")
            else vars(numbers_a_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_a_edited_record": numbers_a_edited_record},
    }
    return res


async def get_students_student_id(
    request: Request, db: Session, student_id: Union[int, float]
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.student_id == student_id))

    students_one = query.first()

    students_one = (
        (
            students_one.to_dict()
            if hasattr(students_one, "to_dict")
            else vars(students_one)
        )
        if students_one
        else students_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_one": students_one},
    }
    return res


async def get_numbers_b_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.NumbersB)
    query = query.filter(and_(models.NumbersB.id == id))

    numbers_b_one = query.first()

    numbers_b_one = (
        (
            numbers_b_one.to_dict()
            if hasattr(numbers_b_one, "to_dict")
            else vars(numbers_b_one)
        )
        if numbers_b_one
        else numbers_b_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_b_one": numbers_b_one},
    }
    return res


async def get_numbers_a_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.NumbersA)
    query = query.filter(and_(models.NumbersA.id == id))

    numbers_a_one = query.first()

    numbers_a_one = (
        (
            numbers_a_one.to_dict()
            if hasattr(numbers_a_one, "to_dict")
            else vars(numbers_a_one)
        )
        if numbers_a_one
        else numbers_a_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_a_one": numbers_a_one},
    }
    return res


async def post_numbers_a(
    request: Request,
    db: Session,
    raw_data: schemas.PostNumbersA,
):
    num1: Union[int, float] = raw_data.num1
    num2: Union[int, float] = raw_data.num2

    record_to_be_added = {"num1": num1, "num2": num2}
    new_numbers_a = models.NumbersA(**record_to_be_added)
    db.add(new_numbers_a)
    db.commit()
    db.refresh(new_numbers_a)
    numbers_a_inserted_record = new_numbers_a.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_a_inserted_record": numbers_a_inserted_record},
    }
    return res


async def put_numbers_b_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNumbersBId,
):
    id: Union[int, float] = raw_data.id
    num3: Union[int, float] = raw_data.num3
    num4: Union[int, float] = raw_data.num4

    query = db.query(models.NumbersB)
    query = query.filter(and_(models.NumbersB.id == id))
    numbers_b_edited_record = query.first()

    if numbers_b_edited_record:
        for key, value in {"id": id, "num3": num3, "num4": num4}.items():
            setattr(numbers_b_edited_record, key, value)

        db.commit()

        db.refresh(numbers_b_edited_record)

        numbers_b_edited_record = (
            numbers_b_edited_record.to_dict()
            if hasattr(numbers_b_edited_record, "to_dict")
            else vars(numbers_b_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_b_edited_record": numbers_b_edited_record},
    }
    return res


async def get_courses_course_id(
    request: Request, db: Session, course_id: Union[int, float]
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.course_id == course_id))

    courses_one = query.first()

    courses_one = (
        (
            courses_one.to_dict()
            if hasattr(courses_one, "to_dict")
            else vars(courses_one)
        )
        if courses_one
        else courses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_one": courses_one},
    }
    return res


async def delete_numbers_b_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.NumbersB)
    query = query.filter(and_(models.NumbersB.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        numbers_b_deleted = record_to_delete.to_dict()
    else:
        numbers_b_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_b_deleted": numbers_b_deleted},
    }
    return res


async def delete_numbers_a_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.NumbersA)
    query = query.filter(and_(models.NumbersA.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        numbers_a_deleted = record_to_delete.to_dict()
    else:
        numbers_a_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"numbers_a_deleted": numbers_a_deleted},
    }
    return res


async def get_students(request: Request, db: Session):
    header_authorization: str = request.headers.get("header-authorization")

    query = db.query(models.Students)

    students_all = query.all()
    students_all = (
        [new_data.to_dict() for new_data in students_all]
        if students_all
        else students_all
    )

    import jwt

    try:
        decode_jwt = jwt.decode(
            header_authorization,
            """eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiYWRtaW4iOnRydWUsImlhdCI6MTUxNjIzOTAyMn0.KMUFsIDTnFmyG3nMiGM6H9FNFUROf3wh7SmqJp-QV30""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"decode_jwt": decode_jwt, "students_all": students_all},
    }
    return res
