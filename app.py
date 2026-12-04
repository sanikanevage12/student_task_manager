from multiprocessing import connection

from flask import Flask, request, render_template, redirect, session

from db_config import get_database_connection

#create Flask application 
app = Flask(__name__)

app.secret_key = 'student_task_manager'


#login page
@app.route('/login', methods=['GET', 'POST'])
def login():

        if request.method == 'POST':

            username = request.form['username']
            password = request.form['password']

            # Create database connection
            connection = get_database_connection()

            # Create cursor object
            cursor = connection.cursor(dictionary=True)

            query = """
            SELECT * FROM users
            WHERE username = %s AND password = %s
            """

            cursor.execute(query, (username, password))

            user = cursor.fetchone()

            cursor.close()

            connection.close()

            # Check if user is authenticated
            if user:

                session['user_id'] = user['user_id']
                session['full_name'] = user['full_name']

            # if user present in session redirect to the dashboard
                return redirect('/')

            else:

                return render_template(
                'login.html',
                error='Invalid Username or Password'
            )

        return render_template(
        'login.html',
        error=None
        )

#Logout page
@app.route('/logout')
def logout():
    session.clear()

    return redirect('/login')

#Dashboard (Home page)

@app.route('/')
def home():

    connection = get_database_connection()

    cursor = connection.cursor()
# -----------------------------
# Total Students
# -----------------------------

    cursor.execute("SELECT count(*) FROM students")

    total_students = cursor.fetchone()[0]

# -----------------------------
# Total Tasks
# -----------------------------
    cursor.execute("SELECT COUNT(*) FROM tasks")

    total_tasks = cursor.fetchone()[0]

# -----------------------------
# Total Attendance Records
# -----------------------------

    cursor.execute("SELECT COUNT(*) FROM attendance")

    total_attendance = cursor.fetchone()[0]

# -----------------------------
# Total Task Assignments
# -----------------------------

    cursor.execute("SELECT COUNT(*) FROM student_tasks")

    total_assignments = cursor.fetchone()[0]


# Close database connection

    cursor.close()

    connection.close()

# Load dashboard page
    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )

#Add Student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()
        cursor = connection.cursor()

        query="""
            INSERT INTO students (
            first_name, 
            last_name, 
            gender, 
            mobile_number, 
            email, 
            course_name,
            admission_date
           ) 
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE()) 
            """
        cursor.execute(
            query, 
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name
            )
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    return render_template('add_student.html')

#All Students Page
@app.route('/students')
def students():
     connection = get_database_connection()

     cursor = connection.cursor(dictionary=True)

     query = "SELECT * FROM students"

     cursor.execute(query)

     student_list = cursor.fetchall()

     cursor.close()

     connection.close()

     return render_template(
          'students.html',
          students=student_list
          )

#Edit Student Page
@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor(dictionary=True)

    #Check form submission
    if request.method == 'POST':

        #Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

    #SQL update Query

        query="""
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
          """

        #Execute query
        cursor.execute(
            query,
            (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name,
            student_id
          )
          )

        # Save changes
        connection.commit()

        #close connection

        cursor.close()

        connection.close()

        return redirect('/students')

        #Fetch existing student data

    query="""
        SELECT * FROM students WHERE student_id = %s
    """
    #execute query

    cursor.execute(query, (student_id,))

    #fetch single student
    student = cursor.fetchone()

    #close database connection
    cursor.close()

    connection.close()

    #load edit page
    return render_template(
     'edit_student.html', 
     student=student

  )

#Delete Student 
@app.route('/delete_student/<int:student_id>')  
def delete_student(student_id):

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor()

    #SQL delete Query
    query="""
        DELETE FROM students
          WHERE student_id = %s
    """
    # execute query

    cursor.execute(query, (student_id,))

    # Save changes
    connection.commit()

    # close database connection

    cursor.close()

    connection.close()

    # redirect to students list page 
    return redirect('/students')

# attendance page
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor(dictionary=True)

    #Save attendance deatails from the attendance form
    if request.method == 'POST':

        #Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remarks']

        #SQL insert Query into attendance table
        query="""
            INSERT INTO attendance 
            (
            student_id, 
            attendance_date, 
            attendance_status, 
            remarks
           ) 
            VALUES 
            (%s, %s, %s, %s) 
        """
        #Execute query
        cursor.execute(
            query, 
            (
                student_id, 
                attendance_date, 
                attendance_status, 
                remarks
            )
        )
        #save changes
        connection.commit()

        #redirect to attendance page
        return redirect('/attendance')
    
    #Fetch all students for the attendance form
    query = """
    SELECT * 
    FROM students
    ORDER BY first_name ASC
    """  

    cursor.execute(query)

    #fetch students
    student_list = cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    #load page
    return render_template(
        'attendance.html', 
        students=student_list
        )

# Attendance Reports Page
@app.route('/attendance_report')
def attendance_report():

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor(dictionary=True)

    # SQL query with INNER JOIN
    query = """
        SELECT 
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students 
            ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC
        """

    #execute query
    cursor.execute(query)

    #fetch records
    attendance_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'attendance_report.html', 
        attendance_records=attendance_list

    )


#Add Task Page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    #save task
    if request.method == 'POST':

        #Get form data

        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        #Create Database connection
        connection = get_database_connection()

        #Create course object
        cursor = connection.cursor()

        #SQL insert Query 

        query = """
            INSERT INTO tasks (
            task_name, 
            task_description, 
            due_date,
            maximum_marks
           ) 
            VALUES 
            (%s, %s, %s, %s) 
        """

        # execute query
        cursor.execute(
            query, 
            (
                task_name, 
                task_description, 
                due_date,
                maximum_marks
            )
        )

        #save changes
        connection.commit()

        #close connection
        cursor.close()

        connection.close()

        return redirect('/tasks')
    
    return render_template('add_task.html')

#task list page
@app.route('/tasks')
def tasks():

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor(dictionary=True)

    #SQL query to retrieve all tasks
    query = """
    SELECT * FROM tasks
    ORDER BY task_id DESC
    """
    #execute query
    cursor.execute(query)

    #fetch tasks list
    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'tasks.html', 
        tasks=task_list
        )

#assign task to student 
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    #Create Database connection
    connection = get_database_connection()

    #Create course object
    cursor = connection.cursor(dictionary=True)

    #save assignment
    if request.method == 'POST':

        #Get form data
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        submission_date = request.form['submission_date']
        remarks = request.form['remarks']

        #SQL insert Query into student_tasks table
        query="""
            INSERT INTO student_tasks 
            (
            student_id, 
            task_id, 
            submission_status, 
            marks_obtained,
            submission_date,
            remarks
           ) 
            VALUES 
            (%s, %s, %s, %s, CURDATE(), %s) 
        """
        #Execute query
        cursor.execute(
            query, 
            (
                student_id, 
                task_id, 
                submission_status, 
                marks_obtained,
                remarks
            )
        )
        #save changes
        connection.commit()

        #redirect page to the student task report page
        return redirect('/student_tasks')
    
    #fetch studnets list
    cursor.execute("""
    SELECT * FROM students 
    ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    #fetch tasks list
    cursor.execute("""
    SELECT * FROM tasks
    ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #load page
    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )

#Student task report page
@app.route('/student_tasks')
def student_tasks():

    #Create Database connection
    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    #sql query with multiple joins
    query = """
        SELECT 
        
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,
            
            students.first_name,
            students.last_name,
            
            tasks.task_name,
            tasks.maximum_marks
            
        FROM student_tasks 
        INNER JOIN students 
            ON student_tasks.student_id = students.student_id
        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id
            
        ORDER BY student_tasks.student_task_id DESC  
    """
    
    #Execute query
    cursor.execute(query)
    
    #Fetch student tasks report
    task_records = cursor.fetchall()
    
    #Close connection
    cursor.close()
    
    connection.close()
    
    #Load page
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )

#Attendance summary page
@app.route('/attendance_summary')
def attendance_summary():

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL summary query
    query = """
        SELECT
            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,

            SUM(
                CASE
                    WHEN attendance_status = 'Absent'
                    THEN 1
                    ELSE 0
                END
            ) AS total_absent,

            SUM(
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
                END
            ) AS total_leave    
                 
        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC
    """

    #Execute query
    cursor.execute(query)

    #fetch attendance records
    attendance_summary_records = cursor.fetchall()
        
    #Close connection
    cursor.close()
        
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )

#Student performance report 
@app.route('/performance_report')
def performance_report():

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True) 

    #SQL query with GROUP BY and aggregate functions
    query = """
        SELECT
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN student_tasks.submission_status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks

            FROM students

            LEFT JOIN student_tasks
                ON students.student_id = student_tasks.student_id

            GROUP BY 
            students.student_id, 
            students.first_name, 
            students.last_name, 
            students.course_name

            ORDER BY total_marks DESC
"""

    #Execute query
    cursor.execute(query)
    
    #fetch performance records
    performance_records = cursor.fetchall()
            
    #Close connection
    cursor.close()
            
    connection.close()
    
    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )

    
if __name__ == '__main__':
    app.run(debug=True)