# IST356 FINAL Project ~ Meena Chung

This final project turns survey data, collected from another iSchool class about AI Skepticism into a data pipeline and an interactive story for easy comprehension. In the survey, people answered questions about whether they fear or trust AI and how comfortable they'd be letting AI do things like write emails, screen job applications, or drive a car (using Likert Scales). This pipeline cleans the raw Google Forms export, turns the answers into numbers, builds a skepticism score and a comfort score for each person, and saves a clean CSV. Then, a Streamlit app walks the user through the results sectioned into "chapters" through an interactive style showcase. The app is written so someone with no background in AI, data or research can follow it. It answers the question: how does skepticism toward AI differ across Gen Z, Millennials, Gen X, and Boomers?

# How to Install and Run
1. Clone the repo and open it in VS Code in a container
2. Run the pipeline from the repository root ~ running "python code/survey_cleaner.py" first and "streamlit run code/survey_ui.py" next. OR run using the Run and Debug tab
3. Run the tests using "pytest tests" or testing tab

# Data Sources
1. AI attitudes survey collected through Google Forms in November 2026 and saved as data/survey_raw.xlsx. Participants were 18+ and gave consent. There are no names or emails in the data, and the pipeline drops the timestamp, consent column, and open-ended answers from the cleaned output. This export has 129 responses.

# AI Statement
I used Claude to help me with some of my code for this assignment to explain errors I ran into, such as starting off with loading the wrong data file which obviously was giving an error, a missing output folder, and pytest not finding my tests. I also used the code inside of VS Code to help me when writing the functions for the survey_cleaner. Also for some help with streamlit syntax - like setting up the sidebar that allowed me to have info on different pages and adding warning/note boxes and the sliders for the try it yourself part. 