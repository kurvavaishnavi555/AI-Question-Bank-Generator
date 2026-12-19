
import streamlit as st
import pandas as pd
import os
import json

from dotenv import load_dotenv
from google import genai

# ----------------------------------
# 1. LOAD API KEY
# ----------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

# ----------------------------------
# 2. PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AI Question Bank Generator",
    page_icon="📚",
    layout="wide"
)

# ----------------------------------
# 3. APPLICATION HEADER
# ----------------------------------

st.title("📚 AI Question Bank Generator")

st.write(
    "Generate questions mapped to Bloom's Taxonomy "
    "and Course Outcomes using Artificial Intelligence."
)

st.divider()

# ----------------------------------
# 4. INPUT FORM
# ----------------------------------

st.header("Enter Course Details")

col1, col2 = st.columns(2)

with col1:

    subject = st.text_input(
        "Subject Name",
        placeholder="Example: Python Programming"
    )

    topic = st.text_input(
        "Topic",
        placeholder="Example: Loops"
    )

    course_outcome = st.text_input(
        "Course Outcome",
        placeholder="Example: CO1 - Understand looping concepts"
    )

with col2:

    num_questions = st.number_input(
        "Number of Questions",
        min_value=1,
        max_value=30,
        value=5,
        step=1
    )

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Easy", "Medium", "Hard", "Mixed"]
    )

    question_type = st.selectbox(
        "Question Type",
        [
            "Multiple Choice Questions",
            "Short Answer",
            "Long Answer",
            "Mixed"
        ]
    )

st.divider()

# ----------------------------------
# 5. GENERATE QUESTIONS USING GEMINI
# ----------------------------------

if st.button("✨ Generate Questions", type="primary"):

    if not subject.strip():
        st.warning("Please enter the subject name.")

    elif not topic.strip():
        st.warning("Please enter the topic.")

    elif not course_outcome.strip():
        st.warning("Please enter the course outcome.")

    elif not API_KEY:
        st.error(
            "API key not found. Please check your .env file."
        )

    else:

        try:

            with st.spinner("Gemini AI is generating questions..."):

                client = genai.Client(api_key=API_KEY)

                prompt = f"""
You are an expert engineering college question paper setter.

Generate exactly {int(num_questions)} questions.

Subject: {subject}
Topic: {topic}
Course Outcome: {course_outcome}
Difficulty: {difficulty}
Question Type: {question_type}

Use the six levels of Bloom's Taxonomy:

1. Remember
2. Understand
3. Apply
4. Analyze
5. Evaluate
6. Create

Requirements:

- Questions must be technically correct.
- Questions must be relevant to the given topic.
- Questions must match the selected difficulty.
- Distribute Bloom's levels appropriately.
- Map every question to the provided course outcome.
- Include correct answers and clear explanations.
- For MCQs, provide exactly four options.
- For non-MCQ questions, use an empty options list.
- For mixed questions, include different question types.

Return a JSON object with a "questions" array.
Each question must contain:

question
bloom_level
difficulty
question_type
course_outcome
options
answer
explanation
"""

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json"
                    }
                )

                result = json.loads(response.text)

                questions = result.get("questions", [])

                if not isinstance(questions, list):
                    raise ValueError("Invalid question format returned.")

                if len(questions) != int(num_questions):
                    raise ValueError(
                        f"Expected {int(num_questions)} questions, "
                        f"but received {len(questions)}."
                    )

                required_fields = [
                    "question",
                    "bloom_level",
                    "difficulty",
                    "question_type",
                    "course_outcome",
                    "options",
                    "answer",
                    "explanation"
                ]

                for question in questions:

                    for field in required_fields:
                        if field not in question:
                            raise ValueError(
                                f"Missing field: {field}"
                            )

                st.session_state["questions"] = questions

                st.success(
                    "Questions generated successfully!"
                )

        except json.JSONDecodeError:
            st.error(
                "AI returned an invalid JSON response. "
                "Please try again."
            )

        except Exception as e:
            st.error(f"Generation failed: {e}")

# ----------------------------------
# 6. DISPLAY GENERATED QUESTIONS
# ----------------------------------

if "questions" in st.session_state:

    st.divider()

    st.header("📋 Generated Question Bank")

    questions = st.session_state["questions"]

    for index, q in enumerate(questions, start=1):

        with st.expander(
            f"Question {index}: {q['question']}"
        ):

            st.write(
                "**Bloom's Taxonomy:**",
                q["bloom_level"]
            )

            st.write(
                "**Difficulty:**",
                q["difficulty"]
            )

            st.write(
                "**Question Type:**",
                q["question_type"]
            )

            st.write(
                "**Course Outcome:**",
                q["course_outcome"]
            )

            if q["options"]:

                st.write("**Options:**")

                for option in q["options"]:
                    st.write(f"- {option}")

            st.write("**Answer:**", q["answer"])

            st.write(
                "**Explanation:**",
                q["explanation"]
            )

    # ----------------------------------
    # 7. DOWNLOAD QUESTION BANK
    # ----------------------------------

    st.divider()

    st.subheader("Download Question Bank")

    df = pd.DataFrame(questions)

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Questions as CSV",
        data=csv_data,
        file_name="AI_Question_Bank.csv",
        mime="text/csv"
    )

    st.success("Your question bank is ready!")
