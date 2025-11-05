# OOP Python Quiz Application with Streamlit

## Project Overview

This project implements an **interactive quiz application** in Python using **Object-Oriented Programming (OOP)** principles and **Streamlit** for the graphical interface.  

The app allows users to:  

- Generate quizzes dynamically based on selected topics.  
- Answer single-choice and multiple-choice questions.  
- Receive immediate scoring feedback and visualizations.  
- Track progress across multiple quizzes.

The focus is on **OOP design**, **dynamic GUI**, and **scoring logic** for quizzes.

---

## Learning Objectives

By completing this project, I need to:

1. Apply OOP concepts such as classes, objects, encapsulation, and the singleton pattern.  
2. Work with dynamic user inputs in Streamlit.  
3. Implement scoring rules for different question types.  
4. Persist quiz state using `st.session_state`.  
5. (Optional) Visualize results using **Matplotlib** or **Seaborn**.

---

## Project Structure

* `app.py` – Starter Streamlit app (basic structure).
* `models.py` – Skeleton classes for quiz logic.
* `quiz_dataset.json` – Predefined quiz dataset in JSON format.
---

##  Implementation Steps

### 1. Model Architecture (`models.py`)

The models handle all data and business logic independently of the UI:

| Class | Responsibility (Business Logic) | Key Logic Detail |
| :--- | :--- | :--- |
| **`QuestionDataset`** | **Data Management & Singleton** | Implements the **Singleton Pattern** using `__new__` to ensure the `quiz_dataset.json` is loaded only once per app session. |
| **`Question`** | **Data Entity & Scoring Logic** | Enforces **Encapsulation**. Contains the **`calculate_score()`** method, applying the complex penalty formula based on internal data (`correct` vs. `user_answer`). |
| **`QuizGenerator`** | **Quiz Creation** | Filters questions by topic and uses **`random.sample()`** combined with `min(requested, available)` to guarantee **non-repeating questions** and correct quiz quantity. |
| **`QuizCorrector`** | **Process Coordination** | Its job is to **iterate** over the list of `Question` objects, call the individual `question.calculate_score()`, and return the overall sum. |

### 2. Streamlit UI and State Management (`app.py`)

The `QuizView` class acts as the Controller, coordinating data and managing the UI lifecycle using `st.session_state`.

| Component | Logic Function |
| :--- | :--- |
| **`QuizView`** | Initializes the models and defines methods corresponding to user actions. |
| **Session State** | The state (`quiz_questions`, `is_corrected`, `quiz_history`) persists across every Streamlit rerun. **Quiz history** is tracked here across multiple submissions. |
| **Submission Logic** | `submit_and_correct()` calls the `QuizCorrector`, updates `is_corrected = True`, tracks the result using **`_track_quiz_submission()`**, and calls **`st.rerun()`** to instantly switch the UI to the correction display mode. |
| **Mastery Tracking** | After submission, **`_show_mastery_viz()`** calculates the average score percentage for each topic covered in the history and displays a graphical representation using **Pandas and Seaborn** (after 3 quizzes). |
---

### 3. Scoring Rules

- **Single-choice**: 1 point if correct, 0 if incorrect.  
- **Multiple-choice**: proportional scoring formula:

$$
\text{score} = \max\left(0, \frac{|correct \cap selected|}{|correct|} - \frac{|selected - correct|}{|correct|}\right)
$$

This ensures partial credit for partially correct answers while penalizing wrong selections.

---

### 4. Optional Enhancements

- Highlight correct and incorrect answers with color coding.  
- Visualize quiz results with **bar charts** or **pie charts**.  
- Track **quiz history** across multiple sessions.  

---

## Deliverables

*\[The main application flow is managed by the QuizView class, mirroring the required instruction calls: reset_quiz(), select_fields(), generate_quiz(), show_quiz(), and submit_and_correct().]*

*\[The final submission requires screenshots illustrating the application's functionality. Capture and include the following images in your final zip file.]*

#### Screenshot 1: Quiz Interface and Submission

![](image/quiz_1.png)
![](image/quiz_1_1.png)

#### Screenshot 2: Scoring and Immediate Analysis

![](image/quiz_2.png)
![](image/quiz_3.png)
![](image/quiz_4.png)

#### Screenshot 3: Mastery Tracking
![](image/quiz_5.png)
![](image/quiz_6.png)

* *\[Image showing the **Topic Mastery Tracking** section, including the table of historical quiz results and the **Average Mastery Score by Topic** horizontal bar chart (visible after the third quiz submission).]*

***

---
