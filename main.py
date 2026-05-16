from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date

import models, auth
from database import engine, get_db, Base

Base.metadata.create_all(bind=engine)

app = FastAPI()
templates = Jinja2Templates(directory="templates")


# ─── Auth Routes ────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return RedirectResponse("/login")

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html")

@app.post("/register")
def register(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing:
        return templates.TemplateResponse(request, "register.html", {"error": "Username already exists"})
    user = models.User(username=username, hashed_password=auth.hash_password(password))
    db.add(user)
    db.commit()
    return RedirectResponse("/login", status_code=302)

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not auth.verify_password(password, user.hashed_password):
        return templates.TemplateResponse(request, "login.html", {"error": "Invalid credentials"})
    token = auth.create_token({"sub": username})
    response = RedirectResponse("/dashboard", status_code=302)
    response.set_cookie("access_token", token, httponly=True)
    return response

@app.get("/logout")
def logout():
    response = RedirectResponse("/login", status_code=302)
    response.delete_cookie("access_token")
    return response


# ─── Task Routes ────────────────────────────────────────────────

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    username = auth.get_current_user(request)
    if not username:
        return RedirectResponse("/login")
    user = db.query(models.User).filter(models.User.username == username).first()
    tasks = db.query(models.Task).filter(models.Task.owner_id == user.id).all()
    return templates.TemplateResponse(request, "dashboard.html", {"tasks": tasks, "username": username})

@app.post("/tasks/create")
def create_task(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    due_date: date = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db)
):
    username = auth.get_current_user(request)
    if not username:
        return RedirectResponse("/login")
    user = db.query(models.User).filter(models.User.username == username).first()
    task = models.Task(title=title, description=description, due_date=due_date, status=status, owner_id=user.id)
    db.add(task)
    db.commit()
    return RedirectResponse("/dashboard", status_code=302)

@app.post("/tasks/delete/{task_id}")
def delete_task(task_id: int, request: Request, db: Session = Depends(get_db)):
    username = auth.get_current_user(request)
    if not username:
        return RedirectResponse("/login")
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task:
        db.delete(task)
        db.commit()
    return RedirectResponse("/dashboard", status_code=302)

@app.get("/tasks/edit/{task_id}", response_class=HTMLResponse)
def edit_task_page(task_id: int, request: Request, db: Session = Depends(get_db)):
    username = auth.get_current_user(request)
    if not username:
        return RedirectResponse("/login")
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    return templates.TemplateResponse(request, "edit_task.html", {"task": task})

@app.post("/tasks/edit/{task_id}")
def edit_task(
    task_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    due_date: date = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db)
):
    username = auth.get_current_user(request)
    if not username:
        return RedirectResponse("/login")
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    task.title, task.description, task.due_date, task.status = title, description, due_date, status
    db.commit()
    return RedirectResponse("/dashboard", status_code=302)
