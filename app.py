from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import pickle
import os


app = Flask(__name__)

app.secret_key = "healthcare_secret_key"



# ================= DATABASE =================


db = mysql.connector.connect(

    host="localhost",
    user="root",
    password="Suriya@23",
    database="healthcare_ai"

)


cursor=db.cursor(dictionary=True, buffered=True)





# ================= LOGIN CHECK =================


def login_required(func):

    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect("/")

        return func(*args, **kwargs)


    wrapper.__name__ = func.__name__

    return wrapper







# ================= HOME =================


@app.route("/")
def home():

    return render_template("index.html")


# ================= REGISTER =================


@app.route("/register", methods=["POST"])
def register():


    name = request.form["name"]

    email = request.form["email"]

    password = request.form["password"]

    role = request.form["role"]



    # Check email already exists

    cursor.execute(

        "SELECT * FROM users WHERE email=%s",

        (email,)

    )


    existing_user = cursor.fetchone()



    if existing_user:


        return """
        <script>

        alert('Email already registered. Please login.');

        window.location.href='/';

        </script>
        """





    # Password encryption

    hashed_password = generate_password_hash(password)





    # Insert new user

    cursor.execute(

        """
        INSERT INTO users
        (name,email,password,role)

        VALUES(%s,%s,%s,%s)

        """,

        (
            name,
            email,
            hashed_password,
            role
        )

    )



    db.commit()





    return """
    <script>

    alert('Account created successfully. Please login.');

    window.location.href='/';

    </script>
    """





# ================= LOGIN =================


@app.route("/login", methods=["POST"])

def login():


    email=request.form["email"]

    password=request.form["password"]



    cursor.execute(

    "SELECT * FROM users WHERE email=%s",

    (email,)

    )


    user=cursor.fetchone()



    if user and check_password_hash(
        user["password"],
        password
    ):


        session["user_id"]=user["id"]

        session["name"]=user["name"]

        session["role"]=user["role"]



        return redirect("/dashboard")



    return redirect("/")









# ================= LOGOUT =================


@app.route("/logout")

def logout():

    session.clear()

    return redirect("/")









# ================= DASHBOARD =================


@app.route("/dashboard")

@login_required

def dashboard():


    return render_template(

        "dashboard.html",

        name=session["name"],

        role=session["role"]

    )









# ================= PATIENT PROFILE =================


@app.route("/patient_profile", methods=["GET","POST"])

@login_required

def patient_profile():


    if request.method=="POST":


        age=request.form["age"]

        gender=request.form["gender"]

        phone=request.form["phone"]

        blood=request.form["blood_group"]



        cursor.execute(

        """
        INSERT INTO patients
        (user_id,age,gender,phone,blood_group)

        VALUES(%s,%s,%s,%s,%s)

        """,

        (
        session["user_id"],
        age,
        gender,
        phone,
        blood
        )

        )


        db.commit()



        return redirect("/dashboard")



    return render_template("patient_profile.html")









# ================= DOCTOR PROFILE =================


@app.route("/doctor_profile", methods=["GET","POST"])

@login_required

def doctor_profile():


    if request.method=="POST":


        specialization=request.form["specialization"]

        experience=request.form["experience"]




        cursor.execute(

        """
        INSERT INTO doctors
        (user_id,specialization,experience)

        VALUES(%s,%s,%s)

        """,

        (
        session["user_id"],
        specialization,
        experience
        )

        )


        db.commit()


        return redirect("/dashboard")



    return render_template("doctor_profile.html")


# ================= BOOK APPOINTMENT =================

@app.route("/book_appointment",methods=["GET","POST"])
@login_required
def book_appointment():

    cursor.execute(
    """
    SELECT doctors.doctor_id,
    users.name,
    doctors.specialization
    FROM doctors
    JOIN users
    ON doctors.user_id=users.id
    """
    )

    doctors=cursor.fetchall()

    if request.method=="POST":

        doctor=request.form["doctor"]
        date=request.form["date"]
        time=request.form["time"]

        cursor.execute(
        """
        SELECT patient_id
        FROM patients
        WHERE user_id=%s
        """,
        (session["user_id"],)
        )

        patient=cursor.fetchone()

        if patient is None:
            return "Create patient profile first"


        cursor.execute(
        """
        INSERT INTO appointments
        (patient_id,doctor_id,appointment_date,appointment_time,status)
        VALUES(%s,%s,%s,%s,%s)
        """,
        (
        patient["patient_id"],
        doctor,
        date,
        time,
        "Pending"
        )
        )

        db.commit()

        return redirect("/my_appointments")


    return render_template(
    "book_appointment.html",
    doctors=doctors
    )

# ================= PATIENT APPOINTMENTS =================


@app.route("/my_appointments")

@login_required

def my_appointments():



    cursor.execute(

    """

    SELECT *

    FROM appointments

    WHERE patient_id IN

    (
    SELECT patient_id
    FROM patients
    WHERE user_id=%s
    )

    """,

    (session["user_id"],)

    )


    data=cursor.fetchall()



    return render_template(

        "my_appointments.html",

        appointments=data

    )









# ================= DOCTOR APPOINTMENTS =================


@app.route("/doctor_appointments")

@login_required

def doctor_appointments():



    cursor.execute(

    """

    SELECT *

    FROM appointments

    WHERE doctor_id IN

    (
    SELECT doctor_id
    FROM doctors
    WHERE user_id=%s
    )

    """,

    (session["user_id"],)

    )


    data=cursor.fetchall()



    return render_template(

        "doctor_appointments.html",

        appointments=data

    )









# ================= UPDATE STATUS =================


@app.route("/update_status/<int:id>/<status>")

@login_required

def update_status(id,status):


    cursor.execute(

    """

    UPDATE appointments

    SET status=%s

    WHERE appointment_id=%s

    """,

    (status,id)

    )


    db.commit()


    return redirect("/doctor_appointments")









# ================= AI PREDICTION =================

@app.route("/prediction", methods=["GET","POST"])
@login_required
def prediction():

    result = None


    if request.method == "POST":


        fever = int(request.form["fever"])
        cough = int(request.form["cough"])
        headache = int(request.form["headache"])
        fatigue = int(request.form["fatigue"])



        model = pickle.load(
            open("ml_model/disease_model.pkl","rb")
        )


        result = model.predict(
            [[
                fever,
                cough,
                headache,
                fatigue
            ]]
        )[0]


        # save temporarily
        session["prediction_result"] = str(result)



    return render_template(
        "prediction.html",
        result=result
    )

# ================= SAVE PREDICTION =================

@app.route("/save_prediction")
@login_required
def save_prediction():


    disease = session.get("prediction_result")


    print("DISEASE:", disease)


    if disease:


        cursor.execute(

        """
        INSERT INTO predictions
        (user_id,disease)

        VALUES(%s,%s)

        """,

        (
            session["user_id"],
            disease
        )

        )


        db.commit()



    return redirect("/history")


# ================= HISTORY =================

@app.route("/history")
@login_required
def history():


    cursor.execute(

    """
    SELECT disease, created_at
    FROM predictions
    WHERE user_id=%s
    ORDER BY created_at DESC

    """,

    (
        session["user_id"],
    )

    )


    records = cursor.fetchall()


    return render_template(
        "history.html",
        records=records
    )


# ================= ADMIN =================

@app.route("/admin_dashboard")
@login_required
def admin_dashboard():


    cursor.execute(
        "SELECT COUNT(*) AS total FROM users"
    )

    users = cursor.fetchone()["total"]




    cursor.execute(
        "SELECT COUNT(*) AS total FROM patients"
    )

    patients = cursor.fetchone()["total"]




    cursor.execute(
        "SELECT COUNT(*) AS total FROM doctors"
    )

    doctors = cursor.fetchone()["total"]




    cursor.execute(
        "SELECT COUNT(*) AS total FROM appointments"
    )

    appointments = cursor.fetchone()["total"]




    cursor.execute(
        "SELECT COUNT(*) AS total FROM predictions"
    )

    predictions = cursor.fetchone()["total"]




    return render_template(

        "admin_dashboard.html",

        users=users,

        patients=patients,

        doctors=doctors,

        appointments=appointments,

        predictions=predictions

    )






if __name__=="__main__":

    app.run(debug=True)