from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import mysql.connector
from passlib.context import CryptContext

app = FastAPI()

app.mount("/css", StaticFiles(directory="css"), name="css")
app.mount("/js", StaticFiles(directory="js"), name="js")
app.mount("/img", StaticFiles(directory="img"), name="img")
app.mount("/lib", StaticFiles(directory="lib"), name="lib")

templates = Jinja2Templates(directory="templates")

# Configuration passlib pour le hachage des mots de passe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Connexion à MySQL
def get_db_connection():
    return mysql.connector.connect(
        host="172.24.192.1",
        user="root",
        password="",
        database="finance_guard"
    )

# ==== SIGNUP ====

@app.get("/signup", response_class=HTMLResponse)
async def get_signup(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/signup")
async def post_signup(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    hashed_password = pwd_context.hash(password)

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password)
        )
        conn.commit()
        return RedirectResponse(url="/signin", status_code=303)
    except Exception as e:
        return templates.TemplateResponse("signup.html", {
            "request": request,
            "error": str(e)
        })
    finally:
        cursor.close()
        conn.close()

# ==== SIGNIN ====

@app.get("/signin", response_class=HTMLResponse)
async def get_signin(request: Request):
    return templates.TemplateResponse("signin.html", {"request": request})

@app.post("/signin")
async def post_signin(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        if user and pwd_context.verify(password, user['password']):
            response = RedirectResponse(url="/welcome", status_code=303)
            response.set_cookie(key="username", value=user["username"])
            return response
        else:
            return templates.TemplateResponse("signin.html", {
                "request": request,
                "error": "Email ou mot de passe incorrect"
            })
    finally:
        cursor.close()
        conn.close()

# ==== WELCOME ====

@app.get("/welcome", response_class=HTMLResponse)
async def welcome(request: Request):
    username = request.cookies.get("username")
    if not username:
        return RedirectResponse(url="/signin", status_code=303)

    with open("welcome.html", "r", encoding="utf-8") as f:
        content = f.read()

    content = content.replace("{{username}}", username)

    return HTMLResponse(content=content)

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("index.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/about", response_class=HTMLResponse)
async def about():
    with open("about.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/contact", response_class=HTMLResponse)
async def contact():
    with open("contact.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/package", response_class=HTMLResponse)
async def package():
    with open("package.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/service", response_class=HTMLResponse)
async def service():
    with open("service.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/team", response_class=HTMLResponse)
async def team():
    with open("team.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/signin", status_code=303)
    response.delete_cookie("username")
    return response
@app.get("/api_doc", response_class=HTMLResponse)
async def package():
    with open("api_doc.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)