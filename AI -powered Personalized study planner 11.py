import streamlit as st
import pandas as pd
import json
import os
import hashlib
import plotly.express as px
from datetime import datetime, timedelta


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="AI Study Planner",
    page_icon="📚",
    layout="wide"
)


# =========================================================
# FILE CONSTANTS
# =========================================================

USERS_FILE = "users.json"
PROGRESS_FILE = "progress.json"
QUIZ_RESULTS_FILE = "quiz_results.json"


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def load_json_file(filename, default):
    """Safely load JSON data."""

    if not os.path.exists(filename):
        return default

    try:
        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as f:
            return json.load(f)

    except (
        json.JSONDecodeError,
        FileNotFoundError,
        OSError
    ):
        return default


def save_json_file(filename, data):
    """Save data to JSON file."""

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            data,
            f,
            indent=4
        )


# =========================================================
# USERS
# =========================================================

def load_users():
    return load_json_file(
        USERS_FILE,
        {}
    )


def save_users(users):
    save_json_file(
        USERS_FILE,
        users
    )


# =========================================================
# PROGRESS
# =========================================================

def load_all_progress():
    return load_json_file(
        PROGRESS_FILE,
        {}
    )


def save_progress(username, topics):

    all_progress = load_all_progress()

    all_progress[username] = topics

    save_json_file(
        PROGRESS_FILE,
        all_progress
    )


def get_user_progress(username):

    all_progress = load_all_progress()

    return all_progress.get(
        username,
        []
    )


# =========================================================
# QUIZ RESULTS
# =========================================================

def load_quiz_results():

    return load_json_file(
        QUIZ_RESULTS_FILE,
        {}
    )


def save_quiz_result(
    username,
    subject,
    score,
    total,
    percentage
):

    results = load_quiz_results()

    if username not in results:
        results[username] = []

    results[username].append({

        "subject": subject,

        "score": score,

        "total": total,

        "percentage": round(
            percentage,
            2
        ),

        "date": str(
            datetime.now()
        )
    })

    save_json_file(
        QUIZ_RESULTS_FILE,
        results
    )


def get_quiz_results(username):

    results = load_quiz_results()

    return results.get(
        username,
        []
    )


# =========================================================
# SESSION STATE
# =========================================================

if "logged_in" not in st.session_state:

    st.session_state.logged_in = False


if "username" not in st.session_state:

    st.session_state.username = ""


if "full_name" not in st.session_state:

    st.session_state.full_name = ""


if "quiz_score" not in st.session_state:

    st.session_state.quiz_score = 0


if "quiz_total" not in st.session_state:

    st.session_state.quiz_total = 0


if "quiz_percentage" not in st.session_state:

    st.session_state.quiz_percentage = 0.0


# =========================================================
# AUTH PAGE
# =========================================================

def show_auth_page():

    st.title(
        "📚 AI-Powered Personalized Study Planner"
    )

    st.write(
        "Please login or register to continue."
    )

    st.markdown("---")

    col1, col2, col3 = st.columns(
        [1, 1.5, 1]
    )

    with col2:

        st.subheader(
            "🔐 Authentication"
        )

        mode = st.radio(
            "Choose",
            [
                "Login",
                "Register"
            ],
            horizontal=True
        )

        username = st.text_input(
            "👤 Username"
        )

        password = st.text_input(
            "🔒 Password",
            type="password"
        )

        # =================================================
        # REGISTER
        # =================================================

        if mode == "Register":

            confirm_password = st.text_input(
                "🔒 Confirm Password",
                type="password"
            )

            full_name = st.text_input(
                "📛 Full Name"
            )

            if st.button(
                "✅ Register",
                use_container_width=True
            ):

                username_clean = username.strip()

                if (
                    not username_clean
                    or not password
                    or not full_name.strip()
                ):

                    st.error(
                        "Please fill in all fields."
                    )

                elif password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                elif len(password) < 6:

                    st.error(
                        "Password must be at least 6 characters."
                    )

                else:

                    users = load_users()

                    if username_clean in users:

                        st.error(
                            "Username already exists. "
                            "Please choose another."
                        )

                    else:

                        users[username_clean] = {

                            "password": hash_password(
                                password
                            ),

                            "full_name": full_name.strip(),

                            "created_at": str(
                                datetime.today().date()
                            )
                        }

                        save_users(users)

                        st.success(
                            "✅ Registration successful! "
                            "Please login."
                        )

        # =================================================
        # LOGIN
        # =================================================

        else:

            if st.button(
                "🚀 Login",
                use_container_width=True
            ):

                username_clean = username.strip()

                if (
                    not username_clean
                    or not password
                ):

                    st.error(
                        "Please enter username and password."
                    )

                else:

                    users = load_users()

                    if username_clean not in users:

                        st.error(
                            "Username not found. "
                            "Please register first."
                        )

                    elif (
                        users[username_clean]["password"]
                        != hash_password(password)
                    ):

                        st.error(
                            "Incorrect password. "
                            "Please try again."
                        )

                    else:

                        st.session_state.logged_in = True

                        st.session_state.username = (
                            username_clean
                        )

                        st.session_state.full_name = (
                            users[
                                username_clean
                            ]["full_name"]
                        )

                        st.success(
                            f"Welcome back, "
                            f"{users[username_clean]['full_name']}! 🎉"
                        )

                        st.rerun()


# =========================================================
# MAIN APP
# =========================================================

def show_main_app():

    username = st.session_state.username

    full_name = st.session_state.get(
        "full_name",
        username
    )


    # =====================================================
    # SIDEBAR
    # =====================================================

    st.sidebar.header(
        "👤 Student Details"
    )

    st.sidebar.write(
        f"**Logged in as:** {full_name}"
    )

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False

        st.session_state.username = ""

        st.session_state.full_name = ""

        st.rerun()


    st.sidebar.markdown("---")


    student_name = st.sidebar.text_input(
        "Display Name",
        value=full_name
    )


    study_hours = st.sidebar.slider(
        "Study Hours Per Day",
        min_value=1,
        max_value=10,
        value=2
    )


    exam_date = st.sidebar.date_input(
        "Exam Date",
        value=(
            datetime.today().date()
            + timedelta(days=30)
        )
    )


    # =====================================================
    # PAGE HEADER
    # =====================================================

    st.title(
        "📚 AI-Powered Personalized Study Planner"
    )

    st.write(
        f"Welcome, **{full_name}** 👋 | "
        "Personalized Learning Assistant"
    )

    st.markdown("---")


    # =====================================================
    # SUBJECTS
    # =====================================================

    st.header(
        "📖 Subjects"
    )

    subjects = st.text_area(
        "Enter Subjects (comma separated)",
        value=(
            "Python, SQL, Machine Learning"
        )
    )


    subject_list = [

        subject.strip()

        for subject in subjects.split(",")

        if subject.strip()
    ]


    # =====================================================
    # GENERATE TIMETABLE
    # =====================================================

    st.header(
        "🗓 Study Timetable"
    )


    if st.button(
        "Generate Timetable",
        use_container_width=True
    ):

        today = datetime.today().date()


        if not subject_list:

            st.error(
                "Please enter at least one subject."
            )


        elif exam_date <= today:

            st.error(
                "Please choose a future exam date."
            )


        else:

            plan = []

            current_date = today

            index = 0


            # Study until the day before exam

            while current_date < exam_date:

                plan.append({

                    "Date": current_date,

                    "Subject": (
                        subject_list[
                            index
                            % len(subject_list)
                        ]
                    ),

                    "Hours": study_hours
                })


                current_date += timedelta(
                    days=1
                )

                index += 1


            df = pd.DataFrame(
                plan
            )


            st.success(
                "✅ Timetable Generated Successfully!"
            )


            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )


            csv = df.to_csv(
                index=False
            )


            st.download_button(

                label="⬇ Download Timetable",

                data=csv,

                file_name="study_plan.csv",

                mime="text/csv"
            )


    # =====================================================
    # PROGRESS TRACKER
    # =====================================================

    st.header(
        "✅ Progress Tracker"
    )


    completed_topic = st.text_input(
        "Completed Topic"
    )


    if st.button(
        "Save Progress",
        use_container_width=True
    ):

        if completed_topic.strip():

            progress = get_user_progress(
                username
            )

            topic = completed_topic.strip()


            if topic not in progress:

                progress.append(
                    topic
                )

                save_progress(
                    username,
                    progress
                )

                st.success(
                    f"✅ '{topic}' Progress Saved!"
                )

            else:

                st.info(
                    "This topic is already in your progress."
                )

        else:

            st.warning(
                "Please enter a completed topic."
            )


    # =====================================================
    # SHOW PROGRESS
    # =====================================================

    progress = get_user_progress(
        username
    )


    st.subheader(
        "Completed Topics"
    )


    if progress:

        for topic in progress:

            st.write(
                "✔",
                topic
            )

    else:

        st.info(
            "No topics completed yet."
        )


    # =====================================================
    # PERSONALIZED RECOMMENDATION
    # =====================================================

    st.header(
        "🤖 Personalized Recommendation Agent"
    )


    learning_path = [

        "Variables",

        "Operators",

        "Conditional Statements",

        "Loops",

        "Functions",

        "Lists",

        "Tuples",

        "Dictionary",

        "File Handling",

        "OOP",

        "Inheritance",

        "Polymorphism",

        "Encapsulation",

        "Abstraction",

        "SQL",

        "DDL",

        "DML",

        "DQL",

        "Joins",

        "Subqueries",

        "Views",

        "Indexes",

        "Count",

        "Sum",

        "Avg",

        "Supervised Learning",

        "Unsupervised Learning",

        "Deep Learning & Neural Networks",

        "Reinforcement Learning",

        "Decision Tree",

        "Random Forest",

        "Clustering",

        "K-Means Clustering"
    ]


    if progress:

        last_completed = progress[-1]


        if last_completed in learning_path:

            current_index = learning_path.index(
                last_completed
            )


            if current_index < len(learning_path) - 1:

                next_topic = learning_path[
                    current_index + 1
                ]


                st.success(

                    f"Completed: "
                    f"**{last_completed}** ✅\n\n"

                    f"Recommended Next Topic: "
                    f"🎯 **{next_topic}**"
                )


            else:

                st.balloons()

                st.success(
                    "🎉 Congratulations! "
                    "You completed the entire learning path."
                )


        else:

            st.warning(
                f"'{last_completed}' is not "
                "available in the predefined "
                "learning path."
            )

            st.info(
                "Start the learning path from: "
                "**Variables**"
            )


    else:

        st.info(
            "Start with: 🎯 **Variables**"
        )


    # =====================================================
    # QUIZ DATA
    # =====================================================

    st.header(
        "📝 Quiz Generator"
    )


    quiz_data = {


        # =================================================
        # PYTHON
        # =================================================

        "Python": [

            {

                "question":
                    "What is a variable?",

                "options": [

                    "A function",

                    "A container for data",

                    "A loop",

                    "A class"
                ],

                "answer":
                    "A container for data"
            },


            {

                "question":
                    "Which operator is used for multiplication in Python?",

                "options": [

                    "+",

                    "-",

                    "*",

                    "/"
                ],

                "answer":
                    "*"
            },


            {

                "question":
                    "Which statement is used to make decisions in Python?",

                "options": [

                    "for",

                    "while",

                    "if",

                    "def"
                ],

                "answer":
                    "if"
            },


            {

                "question":
                    "Which loop is used to iterate over a sequence?",

                "options": [

                    "if",

                    "for",

                    "def",

                    "class"
                ],

                "answer":
                    "for"
            },


            {

                "question":
                    "What is the purpose of a function?",

                "options": [

                    "Store data",

                    "Repeat code",

                    "Reuse a block of code",

                    "Create variables"
                ],

                "answer":
                    "Reuse a block of code"
            },


            {

                "question":
                    "Which data structure is ordered and mutable?",

                "options": [

                    "Tuple",

                    "List",

                    "Dictionary",

                    "Set"
                ],

                "answer":
                    "List"
            },


            {

                "question":
                    "Which data structure is ordered and immutable?",

                "options": [

                    "List",

                    "Dictionary",

                    "Tuple",

                    "Set"
                ],

                "answer":
                    "Tuple"
            },


            {

                "question":
                    "Which data structure stores data in key-value pairs?",

                "options": [

                    "List",

                    "Tuple",

                    "Dictionary",

                    "String"
                ],

                "answer":
                    "Dictionary"
            },


            {

                "question":
                    "Which function is commonly used to read data from a file?",

                "options": [

                    "write()",

                    "read()",

                    "append()",

                    "close()"
                ],

                "answer":
                    "read()"
            },


            {

                "question":
                    "What does OOP stand for?",

                "options": [

                    "Object Oriented Programming",

                    "Online Object Processing",

                    "Object Operating Program",

                    "Open Oriented Programming"
                ],

                "answer":
                    "Object Oriented Programming"
            },


            {

                "question":
                    "What is inheritance in OOP?",

                "options": [

                    "Creating multiple objects",

                    "Acquiring properties of another class",

                    "Hiding data",

                    "Defining functions"
                ],

                "answer":
                    "Acquiring properties of another class"
            },


            {

                "question":
                    "What is polymorphism?",

                "options": [

                    "One interface, many forms",

                    "Data hiding",

                    "Creating variables",

                    "Reading files"
                ],

                "answer":
                    "One interface, many forms"
            },


            {

                "question":
                    "What is encapsulation?",

                "options": [

                    "Looping",

                    "Bundling data and methods together",

                    "Reading files",

                    "Creating tuples"
                ],

                "answer":
                    "Bundling data and methods together"
            },


            {

                "question":
                    "What is abstraction?",

                "options": [

                    "Showing implementation details",

                    "Hiding complex implementation details",

                    "Creating dictionaries",

                    "Using loops"
                ],

                "answer":
                    "Hiding complex implementation details"
            }

        ],


        # =================================================
        # SQL
        # =================================================

        "SQL": [

            {

                "question":
                    "What does DDL stand for in SQL?",

                "options": [

                    "Data Definition Language",

                    "Data Development Language",

                    "Database Definition Language",

                    "Database Development Language"
                ],

                "answer":
                    "Data Definition Language"
            },


            {

                "question":
                    "Which SQL command is used to insert data into a table?",

                "options": [

                    "SELECT",

                    "UPDATE",

                    "INSERT",

                    "CREATE"
                ],

                "answer":
                    "INSERT"
            },


            {

                "question":
                    "Which SQL statement is used to retrieve data from a database?",

                "options": [

                    "GET",

                    "SELECT",

                    "FETCH",

                    "SHOW"
                ],

                "answer":
                    "SELECT"
            },


            {

                "question":
                    "Which JOIN returns only the matching records from both tables?",

                "options": [

                    "LEFT JOIN",

                    "RIGHT JOIN",

                    "FULL JOIN",

                    "INNER JOIN"
                ],

                "answer":
                    "INNER JOIN"
            },


            {

                "question":
                    "What is a subquery?",

                "options": [

                    "A table",

                    "A query inside another query",

                    "A database",

                    "A view"
                ],

                "answer":
                    "A query inside another query"
            },


            {

                "question":
                    "What is a view in SQL?",

                "options": [

                    "A physical table",

                    "A virtual table based on a query",

                    "A database",

                    "An index"
                ],

                "answer":
                    "A virtual table based on a query"
            },


            {

                "question":
                    "What is the purpose of an index in SQL?",

                "options": [

                    "To delete records",

                    "To improve query performance",

                    "To create tables",

                    "To insert records"
                ],

                "answer":
                    "To improve query performance"
            },


            {

                "question":
                    "Which SQL function is used to count the number of rows?",

                "options": [

                    "SUM()",

                    "AVG()",

                    "COUNT()",

                    "TOTAL()"
                ],

                "answer":
                    "COUNT()"
            },


            {

                "question":
                    "Which SQL function is used to calculate the total value of a column?",

                "options": [

                    "COUNT()",

                    "AVG()",

                    "SUM()",

                    "MAX()"
                ],

                "answer":
                    "SUM()"
            },


            {

                "question":
                    "Which SQL function is used to calculate the average value of a column?",

                "options": [

                    "COUNT()",

                    "SUM()",

                    "AVG()",

                    "MIN()"
                ],

                "answer":
                    "AVG()"
            }

        ],


        # =================================================
        # MACHINE LEARNING
        # =================================================

        "Machine Learning": [

            {

                "question":
                    "What is Supervised Learning?",

                "options": [

                    "Learning without labeled data",

                    "Learning with labeled data",

                    "Learning through rewards",

                    "Learning through clustering"
                ],

                "answer":
                    "Learning with labeled data"
            },


            {

                "question":
                    "Which type of learning works with unlabeled data?",

                "options": [

                    "Supervised Learning",

                    "Reinforcement Learning",

                    "Unsupervised Learning",

                    "Deep Learning"
                ],

                "answer":
                    "Unsupervised Learning"
            },


            {

                "question":
                    "What is Deep Learning primarily based on?",

                "options": [

                    "Decision Trees",

                    "Neural Networks",

                    "Databases",

                    "Indexes"
                ],

                "answer":
                    "Neural Networks"
            },


            {

                "question":
                    "What is the main idea of Reinforcement Learning?",

                "options": [

                    "Learning from labeled data",

                    "Learning from rewards and penalties",

                    "Learning from clusters",

                    "Learning from databases"
                ],

                "answer":
                    "Learning from rewards and penalties"
            },


            {

                "question":
                    "Which algorithm is commonly used for classification and regression tasks?",

                "options": [

                    "K-Means",

                    "Decision Tree",

                    "Clustering",

                    "PCA"
                ],

                "answer":
                    "Decision Tree"
            },


            {

                "question":
                    "What is a Random Forest?",

                "options": [

                    "A single decision tree",

                    "A collection of decision trees",

                    "A clustering algorithm",

                    "A neural network"
                ],

                "answer":
                    "A collection of decision trees"
            },


            {

                "question":
                    "What is the purpose of Clustering?",

                "options": [

                    "Predict labels",

                    "Group similar data points",

                    "Create neural networks",

                    "Train decision trees"
                ],

                "answer":
                    "Group similar data points"
            },


            {

                "question":
                    "Which algorithm is widely used for clustering?",

                "options": [

                    "Decision Tree",

                    "Random Forest",

                    "K-Means",

                    "Linear Regression"
                ],

                "answer":
                    "K-Means"
            },


            {

                "question":
                    "In K-Means Clustering, what does 'K' represent?",

                "options": [

                    "Number of clusters",

                    "Number of features",

                    "Number of trees",

                    "Number of labels"
                ],

                "answer":
                    "Number of clusters"
            },


            {

                "question":
                    "Which of the following is an example of Supervised Learning?",

                "options": [

                    "K-Means Clustering",

                    "Customer Segmentation",

                    "Email Spam Detection",

                    "Market Basket Analysis"
                ],

                "answer":
                    "Email Spam Detection"
            }

        ]

    }


    # =====================================================
    # QUIZ UI
    # =====================================================

    quiz_subject = st.selectbox(

        "Select Subject",

        list(
            quiz_data.keys()
        )
    )


    st.subheader(
        f"{quiz_subject} Quiz"
    )


    with st.form(
        key=f"quiz_form_{quiz_subject}"
    ):

        user_answers = []


        for i, question in enumerate(
            quiz_data[quiz_subject]
        ):

            answer = st.radio(

                question["question"],

                question["options"],

                index=None,

                key=(
                    f"{quiz_subject}"
                    f"_question_{i}"
                )
            )


            user_answers.append(
                answer
            )


        submitted = st.form_submit_button(
            "🚀 Submit Quiz"
        )


    # =====================================================
    # QUIZ RESULT
    # =====================================================

    if submitted:

        score = 0

        total = len(
            quiz_data[quiz_subject]
        )

        unanswered = 0


        st.subheader(
            "📋 Result"
        )


        for i, question in enumerate(
            quiz_data[quiz_subject]
        ):

            selected = user_answers[i]


            if selected is None:

                unanswered += 1

                st.warning(
                    f"Q{i + 1}: Not Answered ⚠️"
                )


            elif selected == question["answer"]:

                score += 1

                st.success(
                    f"Q{i + 1}: Correct ✅"
                )


            else:

                st.error(
                    f"Q{i + 1}: Wrong ❌"
                )

                st.write(
                    f"Your Answer: **{selected}**"
                )

                st.write(
                    f"Correct Answer: "
                    f"**{question['answer']}**"
                )


        percentage = (
            score / total
        ) * 100


        st.session_state.quiz_score = score

        st.session_state.quiz_total = total

        st.session_state.quiz_percentage = (
            percentage
        )


        save_quiz_result(

            username,

            quiz_subject,

            score,

            total,

            percentage
        )


        st.markdown("---")


        st.subheader(
            "🎯 Quiz Score"
        )


        st.metric(
            "Score",
            f"{score}/{total}"
        )


        st.progress(
            percentage / 100
        )


        st.write(
            f"Percentage: "
            f"**{percentage:.2f}%**"
        )


        if unanswered > 0:

            st.info(
                f"Unanswered Questions: "
                f"{unanswered}"
            )


        if percentage >= 60:

            st.success(
                "🎉 Congratulations! "
                "Keep Going!"
            )

        else:

            st.warning(
                "📚 Keep Practicing "
                "and Try Again!"
            )


    # =====================================================
    # LEARNING DASHBOARD
    # =====================================================

    st.header(
        "📊 Learning Dashboard"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Subjects",
            len(subject_list)
        )


    with col2:

        st.metric(
            "Completed Topics",
            len(progress)
        )


    with col3:

        st.metric(
            "Study Hours/Day",
            study_hours
        )


    # =====================================================
    # QUIZ PERFORMANCE
    # =====================================================

    st.subheader(
        "📈 Quiz Performance Analysis"
    )


    if st.session_state.quiz_total > 0:

        correct_answers = (
            st.session_state.quiz_score
        )


        wrong_answers = (

            st.session_state.quiz_total
            - st.session_state.quiz_score
        )


        chart_data = pd.DataFrame({

            "Result": [
                "Correct",
                "Wrong"
            ],

            "Count": [
                correct_answers,
                wrong_answers
            ]

        })


        fig = px.pie(

            chart_data,

            names="Result",

            values="Count",

            title="Quiz Result Distribution",

            hole=0.4
        )


        st.plotly_chart(
            fig,
            use_container_width=False
        )


        st.metric(

            "Quiz Percentage",

            f"{st.session_state.quiz_percentage:.2f}%"
        )


    else:

        st.info(
            "Take a quiz to see performance analytics."
        )


    # =====================================================
    # QUIZ HISTORY
    # =====================================================

    st.subheader(
        "📚 Quiz History"
    )


    quiz_history = get_quiz_results(
        username
    )


    if quiz_history:

        history_df = pd.DataFrame(
            quiz_history
        )


        history_df = history_df[
            [
                "date",
                "subject",
                "score",
                "total",
                "percentage"
            ]
        ]


        st.dataframe(

            history_df,

            use_container_width=True,

            hide_index=True
        )


    else:

        st.info(
            "No quiz history available yet."
        )


    # =====================================================
    # FOOTER
    # =====================================================

    st.markdown("---")


    st.write(
        f"Developed by {student_name} 🚀"
    )


# =========================================================
# APP ENTRY POINT
# =========================================================

if st.session_state.logged_in:

    show_main_app()

else:

    show_auth_page()