#from watchdog.observers.events import EVENT_TYPE_OPENED

from flask import Flask,render_template,request,redirect,session
import mysql.connector
from sentiments import second
import os
import pip

app=Flask(__name__)
app.secret_key=os.urandom(24)
app.register_blueprint(second)
 
#function to connect to the database 
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password="",  # Make sure this is correct
            database='users'
        )
        print("Database connection successful")  # Debugging print
        return conn
    except mysql.connector.Error as err:
        print("Database connection failed:", err)
        raise Exception("database connection failed")
   


@app.route('/')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/home')
def home():
    if 'user_id' in session:
        return render_template('home.html')
    else:
        return redirect('/')


@app.route('/login_validation', methods=['POST'])
def login_validation():
    email=request.form.get('email')
    password=request.form.get('password')

     # Debugging prints
    print("Received Email:", email)
    print("Received Password:", password)

    if not email or not password:
        return "Email and password are required", 400  # Bad Request
    
    try:
        conn=get_db_connection()
        cursor=conn.cursor()
        try:    
            cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
            #cursor.execute("SELECT * FROM users WHERE email = %s", (email))
            users = cursor.fetchall()
            #cursor.close()
            #conn.close()
            if users:
                session['user_id']=users[0][0]
                return redirect('/home')
            else:
                return redirect('/')
   
        finally:
          cursor.close()
          conn.close()
    except Exception as e: #7
        return f"An Error Occured: {str(e)}",500
   
@app.route('/add_user', methods=['POST'])
def add_user():
    name=request.form.get('uname')
    email = request.form.get('uemail')
    password = request.form.get('upassword')
    
    
    
    #if not email or not password or not name:
    #    return "Email,password and name are required", 400  # Bad Request
    
    conn=get_db_connection()
    cursor=conn.cursor()
    try: 
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))   
        users = cursor.fetchall()
        
        if users:
           session['user_id']=users[0][0]
           return redirect('/home')
        else:
           return redirect('/')
    except Exception as e: #7
        return f"An Error Occured: {str(e)}",500
    finally:
        cursor.close()
        conn.close()
@app.route('/test_db_connection')
def test_db_connection():
    try:
        conn = get_db_connection()
        if conn:
            conn.close()  # Close the connection after testing
            return "Database connection successful!", 200
        else:
            return "Database connection failed: Connection object is None", 500
    except Exception as e:
        return f"Database connection failed: {str(e)}", 500
        
   
   
@app.route('/logout')
def logout():
    session.pop('user_id',None) #use None as the default vaue to prevent keyerror
    return redirect('/')

if __name__=="__main__":
    app.run(debug=True)