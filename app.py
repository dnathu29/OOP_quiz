import streamlit as st
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
from models import QuestionDataset, QuizGenerator, QuizCorrector

# Session state keys configuration
quiz_state_key = "quiz_questions"
is_corrected_key = "is_corrected"
selected_fields_key = "selected_fields"
quiz_history_key = "quiz_history" 
num_questions = 10 
dataset_file = "quiz_dataset.json"


# Load dataset only once 
@st.cache_resource
def load_dataset():
    """Load dataset only once using Streamlit caching."""
    try:
        # QuestionDataset constructor handles Singleton logic internally
        return QuestionDataset(dataset_file)
    except Exception as e:
        st.error(f"Error loading dataset: {e}. Check if {dataset_file} exists.")
        st.stop()

dataset = load_dataset()


class QuizView:
    """
    Handles all Streamlit rendering and user interactions.
    """
    def __init__(self, dataset):
        self.dataset = dataset
        self.generator = QuizGenerator(dataset)
        self.corrector = QuizCorrector()
        self.all_tags = self.dataset.get_all_tags()
        
        # Initialize session state 
        if quiz_state_key not in st.session_state:
            self.reset_quiz()
        if quiz_history_key not in st.session_state:
             st.session_state[quiz_history_key] = []

    def reset_quiz(self):
        st.session_state[quiz_state_key] = []
        st.session_state[is_corrected_key] = False
        st.session_state[selected_fields_key] = []
        st.rerun() 

    def select_fields(self):
        st.session_state[selected_fields_key] = st.sidebar.multiselect(
            "1. Select Topics (Fields/Tags):",
            options=self.all_tags,
            default=st.session_state.get(selected_fields_key, []),
            key="field_selector"
        )
        st.sidebar.markdown("---")
        return st.session_state[selected_fields_key]

    def generate_quiz(self, selected_fields):
        """Generates a new quiz and stores it in session state."""
        # Make sure non-repeating and correct quantity sampling
        st.session_state[quiz_state_key] = self.generator.generate_quiz(selected_fields, num_questions)
        st.session_state[is_corrected_key] = False
        
        if not st.session_state[quiz_state_key]:
            st.warning("No questions found matching the selected tags.")
        else:
            st.success(f"Generated {len(st.session_state[quiz_state_key])} questions!")

    
    def show_quiz(self):
        """Renders the quiz questions and input widgets."""
        quiz = st.session_state.get(quiz_state_key, [])
        if not quiz:
            st.info("Select topics and click 'Generate Quiz' to start.")
            return

        is_corrected = st.session_state[is_corrected_key]
        
        for i, question in enumerate(quiz):
            st.markdown(f"### Question {i + 1}: *({question.mode.capitalize()} choice)*")
            st.write(question.question)
 
            if question.mode == 'single':
                widget_key = f"q_{i}_answer_single"
                
                selected = st.radio(
                    "Your Answer:",
                    options=question.choices,
                    index=None, 
                    key=widget_key,
                    disabled=is_corrected
                )
                if not is_corrected and selected is not None:
                    question.update_user_answer(selected)
                elif is_corrected:
                    self._show_correction(question)

            elif question.mode == 'multiple':
                user_selected = list(question.user_answer)
                st.markdown("Select all that apply:")   # Use markdown instead of multiselect for easy interaction
                
                for choice in question.choices:
                    widget_key = f"q_{i}_choice_{choice}"
                    default_checked = choice in user_selected

                    is_checked = st.checkbox(
                        choice,
                        value=default_checked,
                        key=widget_key,
                        disabled=is_corrected
                    )
                    
                    if not is_corrected:
                        if is_checked and choice not in user_selected:
                            user_selected.append(choice)
                        elif not is_checked and choice in user_selected:
                            user_selected.remove(choice)
                
                if not is_corrected:
                    question.update_user_answer(user_selected)
                elif is_corrected:
                    self._show_correction(question)

            st.markdown("---")


    def _show_correction(self, question):
        """Displays correction details for a single question (used after submission)."""
        score = question.score
        correct_str = ", ".join(question.correct)
        user_str = ", ".join(question.user_answer)
        
        if score == 1.0:
            st.markdown(f"**Result:** :green[100% Correct!] (Score: {score:.2f}/1.0)")
        elif score > 0:
            st.markdown(f"**Result:** :orange[Partially Correct!] (Score: {score:.2f}/1.0)")
        else:
            st.markdown(f"**Result:** :red[Incorrect/Zero Score.] (Score: {score:.2f}/1.0)")
            
        st.markdown(f"**Correct Answer(s):** :green[{correct_str}]")
        st.markdown(f"**You Selected:** :blue[{user_str if user_str else '(No selection)'}]")


    def _show_score_visualizations(self, quiz):
        """Generates and displays visualizations of the quiz results."""
        st.markdown("---")
        st.header("Quiz Results Analysis")

        total_score = sum(q.score for q in quiz)
        num_questions_total = len(quiz)

        df = pd.DataFrame([
            {"Question": f"Q{i+1}", "Score": q.score} 
            for i, q in enumerate(quiz)
        ])

        col1, col2 = st.columns(2)

        # Bar chart per question score
        with col1:
            st.subheader("Score Per Question")
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.barplot(x="Question", y="Score", data=df, ax=ax, palette="viridis")
            ax.set_ylim(0, 1.0)
            ax.set_title("Score Per Question (Max 1.0)")
            st.pyplot(fig)

        # Pie chart for total score
        with col2:
            st.subheader("Total Score Distribution")
            
            correct_count = total_score
            incorrect_count = num_questions_total - total_score
            
            data = pd.DataFrame({
                'Category': ['Total Score', 'Remaining Points'],
                'Value': [correct_count, incorrect_count]
            })
            
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.pie(
                data['Value'], 
                labels=data['Category'], 
                autopct='%1.1f%%', 
                startangle=90, 
                wedgeprops=dict(width=0.4),
                colors=sns.color_palette("pastel")[0:2]
            )
            ax.set_title(f"Total Score: {total_score:.2f} / {num_questions_total}")
            st.pyplot(fig)

    def _track_quiz_submission(self, quiz, total_score):
        """Stores the result of the current quiz in history."""
        
        topics = set()
        for q in quiz:
            topics.update(q.tags)
        
        total_possible = len(quiz)
        
        st.session_state[quiz_history_key].append({
            "quiz_id": len(st.session_state[quiz_history_key]) + 1,
            "score": total_score,
            "total_possible": total_possible,
            "topics": list(topics),
            "date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    def _show_mastery_viz(self):
        """Displays history table and the mastery chart."""
        history = st.session_state[quiz_history_key]
        st.markdown("---")
        st.header("Mastery Tracking (After 3 Quizzes)")

        # Display history table
        history_df = pd.DataFrame(history)
        if history_df.empty:
            st.info("No quiz history found.")
            return

        history_df['Mastery %'] = ((history_df['score'] / history_df['total_possible']) * 100).round(1)
        st.dataframe(history_df[['quiz_id', 'date', 'score', 'total_possible', 'Mastery %', 'topics']],
                     hide_index=True)

        # Display mastery chart
        if len(history) >= 3:
            st.subheader("Topic Mastery Analysis")
            
            topic_data = []
            for item in history:
                mastery_percentage = item['score'] / item['total_possible']
                for topic in item['topics']:
                    topic_data.append({'topic': topic, 'mastery': mastery_percentage})

            topic_df = pd.DataFrame(topic_data)
            
            # Calculate average mastery per topic
            mastery_summary = topic_df.groupby('topic')['mastery'].mean().reset_index()
            mastery_summary['mastery'] = (mastery_summary['mastery'] * 100).round(1) 

            # Horizontal bar chart
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.barplot(x='mastery', y='topic', data=mastery_summary.sort_values(by='mastery', ascending=False), ax=ax, palette='coolwarm')
            ax.set_xlim(0, 100)
            ax.set_xlabel("Average Mastery (%)")
            ax.set_ylabel("Topic")
            ax.set_title("Average Mastery Score by Topic")
            st.pyplot(fig)
        else:
            st.info(f"Complete {3 - len(history)} more quizzes to unlock the full mastery chart.")


    def submit_and_correct(self):
        """Corrects the quiz and displays the results."""
        quiz = st.session_state.get(quiz_state_key, [])
        if not quiz or st.session_state.get(is_corrected_key):
            st.warning("Quiz already corrected or not generated.")
            return

        # Calculate score and update state
        total_score = self.corrector.correct_quiz(quiz)
        st.session_state[is_corrected_key] = True

        # Track result in history
        self._track_quiz_submission(quiz, total_score)

        st.balloons()
        st.snow()
        st.success(f"## QUIZ COMPLETED! Your Total Score: {total_score:.2f} / {len(quiz)}!")
        
        # Show visualizations and history
        self._show_score_visualizations(quiz)
        self._show_mastery_viz() 
        
        st.rerun() 


# --- STREAMLIT APP ENTRY POINT ---
st.set_page_config(page_title="OOP Quiz Generator", layout="wide")
st.title("Interactive OOP Quiz Generator")

# Initialize QuizView
quiz_view = QuizView(dataset)

# Sidebar Controls 
st.sidebar.header("Quiz Controls")

# Reset button 
if st.sidebar.button("Reset Quiz History"):
    st.session_state[quiz_history_key] = []
    quiz_view.reset_quiz() # Reset current quiz state

st.sidebar.markdown("---")

# Field selection 
selected_fields = quiz_view.select_fields()

# Generate Quiz 
if st.sidebar.button("Generate Quiz"):
    quiz_view.generate_quiz(selected_fields)

# Show Quiz 
st.header("Your Quiz")
quiz_view.show_quiz()

# Correct Quiz 
if st.session_state.get(quiz_state_key):
    if st.session_state.get(is_corrected_key):
        # Display final score if corrected
        final_score = sum(q.score for q in st.session_state[quiz_state_key])
        num_q = len(st.session_state[quiz_state_key])
        st.header(f"Final Score: {final_score:.2f} / {num_q}")
        
        # Display visualizations again after rerun
        quiz_view._show_score_visualizations(st.session_state[quiz_state_key])
        quiz_view._show_mastery_viz()
        
    else:
        # Show submit button
        if st.button("Submit & Correct Quiz", type="primary"):
            quiz_view.submit_and_correct()