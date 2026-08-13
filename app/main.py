from fastapi import FastAPI, Request, Form 
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from app.database import connection, cursor
from app.security import hash_password, verify_password
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# for adding session to login 
app.add_middleware(
                    SessionMiddleware,
                    secret_key= 'my_secret_key'
                    )
# for adding css to html page
app.mount("/static", StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
                                        request=request,
                                        name = 'home.html',
                                        context = {}

                                        )

# register
@app.get("/register")
def register(request: Request):

    return templates.TemplateResponse(
                                        request=request,
                                        name='register.html',
                                        context={}
                                    )

@app.post("/register")
def register_user(  
                    request: Request,
                    username:str = Form(...),
                    email: str = Form(...),
                    password: str = Form(...),
                    confirm_password: str = Form(...)
                    ):
    if password != confirm_password:
        return templates.TemplateResponse(
                                            request=request,
                                            name='register.html',
                                            context={
                                                'error': 'password mismatch'
                                                    }
                                        )
    
    cursor.execute("""
                    SELECT * FROM users
                    WHERE email = ?
                    """,
                    (email,)
                    )
    existing_user = cursor.fetchone()

    if existing_user:
        return templates.TemplateResponse(
                                            request=request,
                                            name = 'register.html',
                                            context = {
                                                        'error': 'email alraedy exists'
                                                }
                                        )

    hashed_pass = hash_password(password)

    cursor.execute("""
                    INSERT INTO users(
                    username, email, password)
                    VALUES (?,?,?)
                    """,
                    (username, email, hashed_pass)
                    )
    
    connection.commit()

    return RedirectResponse(
                            url='/login',
                            status_code = 303
                            )


# login
@app.get("/login")
def login(request:Request):
    return templates.TemplateResponse(
                                        request=request,
                                        name='login.html',
                                        context={}
                                    )

@app.post("/login")
def login_user(
                request:Request,
                email:str = Form(...),
                password:str = Form(...)
                ):
    
    cursor.execute("""
                    SELECT * FROM users
                    WHERE email = ?
                    """,
                    (email,)
                    )
    existing_user = cursor.fetchone()

    if not existing_user:
        return templates.TemplateResponse(
                                            request=request,
                                            name='login.html',
                                            context={
                                                'error': 'email or password error'
                                                }
                                            )

            
    if not verify_password(password, existing_user['password']):
        return templates.TemplateResponse(
                                            request=request,
                                            name='login.html',
                                            context={
                                                'error': 'email or password error'
                                                }
                                            ) 

    # adding in session
    request.session['user_id'] = existing_user['id']
    return RedirectResponse(
                            url='/dashboard',
                            status_code=303
                            )


@app.get("/dashboard")
def dashboard(request:Request):

    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code = 303
                                )
                                
    cursor.execute("""
                    SELECT * FROM users
                    WHERE id = ?
                    """,
                    (user_id,)
                    )
    user = cursor.fetchone()
    cursor.execute("""
                    SELECT SUM(amount) AS total_income
                    FROM transactions 
                    WHERE user_id =? AND type = ?
                    """,
                    (user_id, "income"))


    income = cursor.fetchone()
    total_income = income['total_income'] or 0

    cursor.execute("""
                SELECT SUM(amount) AS total_expense
                FROM transactions
                WHERE user_id = ? AND type = ?
                """,
                (user_id, "expense")
                )

    expense = cursor.fetchone()

    total_expense = expense["total_expense"] or 0

    balance = total_income - total_expense

    # get last 5 transctions to show in recent transaction
    cursor.execute("""
                    SELECT * FROM transactions
                    WHERE user_id = ?
                    ORDER BY id DESC 
                    LIMIT 5
                    """,
                    (user_id,)
                    )
    recent_transactions = cursor.fetchall()

    return templates.TemplateResponse(
                                        request=request,
                                        name='dashboard.html',
                                        context={
                                            'user': user,
                                            'total_income': total_income,
                                            'total_expense': total_expense,
                                            'balance': balance,
                                            'recent_transactions': recent_transactions
                                            }
                                        )


# transactuions
@app.get("/transactions/add")
def add_transactions_page(request: Request):
    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code=303
                                )

    return templates.TemplateResponse(
                                        request=request,
                                        name='add_transactions.html',
                                        context={}
                                        )

@app.post("/transactions/add")
def add_transaction(
                            request:Request,
                            type: str = Form(...),
                            amount: float = Form(...),
                            category: str = Form(...),
                            date:str = Form(...),
                            description: str = Form('')

                        ):

    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url = '/login',
                                status_code= 303
                                )

    cursor.execute("""
                    INSERT INTO transactions
                    (type,amount,category,date,description, user_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (type,amount, category, date, description, user_id)
                    )
    connection.commit()

    return RedirectResponse(
                            url='/transactions',
                            status_code=303
                            )

@app.get("/transactions")
def transactions(request:Request):
    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code=303
                                )

    cursor.execute("""
                    SELECT * FROM transactions
                    WHERE user_id = ?
                    """,
                    (user_id,)
                    )
    transactions = cursor.fetchall()
    
    return templates.TemplateResponse(
                                        request=request,
                                        name= 'transactions.html',
                                        context={
                                                    'transactions': transactions
                                                }
                                    )
# delete transaction
@app.post("/transactions/delete/{transaction_id}")
def delete_transaction(request:Request, transaction_id: int):

    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code = 303
                                )
    cursor.execute("""
                    DELETE FROM transactions
                    WHERE id= ? and user_id = ?
                    """,
                    (transaction_id, user_id)
                    )
    connection.commit()

    return RedirectResponse(
                            url='/transactions',
                            status_code= 303
                            )

# edit transaction
@app.get("/transactions/edit/{transaction_id}")
def edit_transaction_page(request:Request, transaction_id:int):
    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code=303
                                )

    cursor.execute("""
                    SELECT * FROM transactions
                    WHERE id=? AND user_id = ?

                    """,
                    (transaction_id, user_id)
                    )
    existing_transaction = cursor.fetchone()
    
    if not existing_transaction:
        return RedirectResponse(
                                url='/transactions',
                                status_code=303
                                )

    return templates.TemplateResponse(
                                        request=request,
                                        name='edit_transaction.html',
                                        context={
                                                    'transaction': existing_transaction
                                        }
                                    )

@app.post("/transactions/edit/{transaction_id}")
def update_transaction(
                        request:Request,
                        transaction_id:int,
                        type: str = Form(...),
                        amount: float = Form(...),
                        category: str = Form(...),
                        date: str = Form(...),
                        description: str = Form("")
                        ):

    user_id = request.session.get('user_id')

    if not user_id:
        return RedirectResponse(
                                url='/login',
                                status_code=303
                                )

    cursor.execute("""
                    UPDATE transactions
                    SET type =?, amount = ?, category = ?, date = ?, description = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (type, amount, category, date, description, transaction_id, user_id)
                    )

    connection.commit()

    return RedirectResponse(
                             url='/transactions',
                             status_code= 303
                            )


#LOGOUT
@app.get("/logout")
def logout(request:Request):

    request.session.clear()

    return RedirectResponse(
                            url='/',
                            status_code=303
                            )