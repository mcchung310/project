"""Step 2 of the pipeline: an interactive Streamlit story of the survey results.

Reads cache/survey_clean.csv (made by survey_cleaner.py) and walks someone with no
background in AI or research through what we asked, what we found, and why.

Run it with Run and Debug -> Streamlit Run: Current File, or:

    streamlit run code/survey_ui.py
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st

from survey_cleaner import AGREE, COMFORT, POSITIVE_COLS, reverse_code

CLEAN_FILE = "cache/survey_clean.csv"

GEN_ORDER = ["Gen Z", "Millennial", "Gen X", "Boomer"]
GEN_COLORS = {"Gen Z": "#257de0", "Millennial": "#f47230",
              "Gen X": "#00b894", "Boomer": "#f2a600"}
GEN_INFO = {"Gen Z": ("1997-2008", "18-29"), "Millennial": ("1981-1996", "30-45"),
            "Gen X": ("1965-1980", "46-61"), "Boomer": ("1946-1964", "62-80")}

STATEMENTS = {
    "att_fear": "I fear AI.",
    "att_trust": "I trust AI.",
    "att_destroy": "AI will destroy humankind.",
    "att_benefit": "AI will benefit humankind.",
    "att_jobs": "AI will cause many job losses.",
    "att_goodharm": "AI will do more good than harm for society.",
    "att_real": "AI makes it harder to know what's real online.",
}

TASKS = {
    "cf_recs": ("Recommending music, shows, or videos", "Everyday"),
    "cf_email": ("Writing emails for you", "Everyday"),
    "cf_jobscreen": ("Screening your job applications", "High stakes"),
    "cf_medical": ("Helping a doctor diagnose you", "High stakes"),
    "cf_driving": ("Driving a car you're in", "High stakes"),
    "cf_news": ("Writing a news article you read", "Creative / media"),
    "cf_actor": ("Playing a character in a TV show or movie", "Creative / media"),
}

FREQ_ORDER = ["Never", "Less than once a month", "A few times a month",
              "About once a week", "A few times a week", "About once a day",
              "Several times a day"]

CHAPTERS = ["1. Overview", "2. Who we asked", "3. How we measured it",
            "4. How we measured comfort", "5. Comfort Based on Task",
            "6. Takeaways", "7. Explore the data yourself"]


# ---------------------------------------------------------
# LOADING
# ---------------------------------------------------------
@st.cache_data
def load_survey(filename: str) -> pd.DataFrame:
    """Load the clean CSV that survey_cleaner.py saved in cache/."""
    return pd.read_csv(filename)


# ---------------------------------------------------------
# HELPER
# ---------------------------------------------------------
def bar_by_generation(df: pd.DataFrame, score: str, ylabel: str, you=None):
    """Bar chart of a score's average for each generation, with an optional dashed line for "you"."""
    figure, series1 = plt.subplots(figsize=(7, 4))
    sns.barplot(data=df, x="generation", y=score, hue="generation",
                order=GEN_ORDER, palette=GEN_COLORS, errorbar=None, ax=series1)
    for bars in series1.containers:
        series1.bar_label(bars, fmt="%.2f", label_type="center", color="#1a1a1a", fontweight="bold")
    if you is not None:
        series1.axhline(you, color="#333333", linestyle="--", linewidth=2, label=f"You ({you:.2f})")
        series1.legend(loc="upper right", frameon=False)
    series1.set_ylim(1, 5)
    series1.set_xlabel("")
    series1.set_ylabel(ylabel)
    sns.despine()
    return figure


# ---------------------------------------------------------
# THE CHAPTERS
# ---------------------------------------------------------
def overview(survey):
    st.title("Do Younger People Trust AI More?")
    st.write("Most people assume the answer is yes since younger generations grew up on phones and the "
             "internet, and are therefore more versed and trusting in technology, so they must be fine with AI too ... Right? "
             "**The following study looks at if that's actually true.**")
    st.header("AI Defined")
    st.write("In 2026, AI can mean many things. So, for our survey, we gave one shared definition of generative AI:")
    st.write("Artificial Intelligence (AI) is a broad term for computer systems that can perform tasks with human-like "
             "intelligence, such as understanding language, recognizing images, learning from data, reasoning, and "
             "making decisions. Modern AI often works by finding patterns in large amounts of data and using those "
             "patterns to generate predictions or responses.")
    st.caption("Stanford Institute for Human-Centered Artificial "
               "Intelligence. (n.d.). What is artificial intelligence (AI)? Retrieved November 3, 2026, "
               "from https://hai.stanford.edu/ai-definitions/what-is-artificial-intelligence-ai")
    c1, c2, c3 = st.columns(3)
    c1.info("🎵 **Picking your next song** on Spotify or the next video on TikTok")
    c2.info("📄 **Reading job applications** and deciding who gets an interview")
    c3.info("🩺 **Helping doctors** spot illnesses in scans and test results")

    st.subheader("Why does it matter how people feel about it?")
    st.write("- AI gets things wrong sometimes, so people need to know **when to trust it and when to question it**.\n"
             "- If one age group trusts it too easily, that's who needs the most help learning to double-check it.\n"
             "- If one group doesn't trust it at all, they could miss out on tools that help.")
    st.subheader("Research Question")
    st.success("**How does skepticism toward AI differ across generations: "
               "Gen Z, Millennials, Gen X, and Boomers?**")
    st.caption("Skeptical = doubtful. Someone who's skeptical of AI doesn't fully trust it and wants proof before relying on it.")
    st.write(f"To find out, we surveyed **{len(survey)} adults**. "
             "Use the chapters in the sidebar to explore the results :)")


def survey_participants(survey):
    st.header("Survey Participants")
    st.caption(f"**{len(survey)}** adults across four **generations**")
    counts = survey["generation"].value_counts().reindex(GEN_ORDER)
    table = pd.DataFrame({
        "Generation": GEN_ORDER,
        "Born": [GEN_INFO[g][0] for g in GEN_ORDER],
        "Age now": [GEN_INFO[g][1] for g in GEN_ORDER],
        "People": counts.values,
        "% of everyone": [f"{n / len(survey) * 100:.0f}%" for n in counts.values],
    })
    st.dataframe(table, hide_index=True)

    smallest = counts.idxmin()
    st.warning(f"⚠️ **NOTE** that only **{counts.min()} {smallest}s** answered. "
               "With that few people, their averages can jump around a lot. "
               "Keep that in mind on every chart.")

    st.subheader("Sample")
    st.write("We shared an online survey through texts, social media, and email. "
             "That's called a **convenience sample**: we asked people we could reach, not a random slice of the country. "
             "So the group leans a certain way:")
    c1, c2, c3 = st.columns(3)
    c1.metric("Women", f"{(survey['gender'] == 'Woman').mean() * 100:.0f}%")
    college = survey["education"].isin(["Bachelor's degree",
                                         "Graduate or professional degree (e.g., master's, PhD, JD, MD)"])
    c2.metric("Have a college degree", f"{college.mean() * 100:.0f}%")
    c3.metric("Work full-time", f"{(survey['employment'] == 'Employed full-time').mean() * 100:.0f}%")


def how_we_measured(survey):
    st.header("How we measured skepticism")
    st.write("You can't measure skepticism with a ruler, so we asked people how much they agreed "
             "with statements about AI on a scale of 1-5 (**Likert scale**)")
    scale = pd.DataFrame({"Answer": list(AGREE.keys()), "Number": list(AGREE.values())})
    st.dataframe(scale, hide_index=True)

    st.subheader("Try it yourself")
    st.write("Answer the same 7 statements given to our participants and see where you'd land.")
    answers = {}
    for col, text in STATEMENTS.items():
        answers[col] = st.select_slider(text, options=list(AGREE.keys()),
                                        value="Neither agree nor disagree", key=f"quiz_{col}")
    numbers = {col: AGREE[a] for col, a in answers.items()}
    for col in POSITIVE_COLS:
        numbers[col] = reverse_code(numbers[col])
    your_score = sum(numbers.values()) / len(numbers)
    st.metric("Your skepticism score", f"{your_score:.2f} / 5")
    st.pyplot(bar_by_generation(survey, "skep_score", "Skepticism score (1-5)", you=your_score))
    st.caption("Dashed line = your score  |  Bars = each generation's average from the survey")


def how_we_measured_comfort(survey):
    st.header("How we measured comfort")
    st.write("Skepticism is about how people *feel* about AI in general. But we also wanted to know "
             "what they'd actually *let it do*. So we listed 7 real jobs AI can do and asked: "
             "**\"How comfortable would you be with AI doing this?\"**")
    st.write("Each answer turns into a number from 1 to 5:")
    scale = pd.DataFrame({"Answer": list(COMFORT.keys()), "Number": list(COMFORT.values())})
    st.dataframe(scale, hide_index=True)

    st.subheader("The 7 tasks")
    st.write("Some are small and everyday. Others are a much bigger deal if AI gets it wrong:")
    tasks = pd.DataFrame({"Task": [t[0] for t in TASKS.values()],
                          "Type of task": [t[1] for t in TASKS.values()]})
    st.dataframe(tasks, hide_index=True)

    st.info("**Scale Direction** ~ The two scores run opposite ways:\n\n"
            "- **Skepticism score:** higher = *more* doubtful of AI\n"
            "- **Comfort score:** higher = *more* okay with AI\n\n"
            "Someone who doesn't trust AI would have a **high** skepticism score and a **low** comfort score.")

    st.subheader("Try it yourself")
    st.write("How comfortable would you be with AI doing each of these?")
    numbers = []
    for col, (text, kind) in TASKS.items():
        answer = st.select_slider(text, options=list(COMFORT.keys()),
                                  value="Moderately comfortable", key=f"comfort_{col}")
        numbers.append(COMFORT[answer])
    your_score = sum(numbers) / len(numbers)
    st.metric("Your comfort score", f"{your_score:.2f} / 5")
    st.pyplot(bar_by_generation(survey, "comfort_score", "Comfort score (1-5)", you=your_score))
    st.caption("Dashed line = you. Bars = each generation's average.")


def depends_on_task(survey):
    st.header("Comfort Based on Task")
    st.write("We asked how comfortable people would be letting AI do 7 different jobs, "
             "from **1 = not comfortable at all** to **5 = extremely comfortable**.")

    # melt wide -> long, then pivot_table into a task x generation grid for the heatmap
    long_df = survey.melt(id_vars=["generation"], value_vars=list(TASKS),
                          var_name="task", value_name="comfort")
    long_df["task"] = long_df["task"].map(lambda t: TASKS[t][0])
    heat = long_df.pivot_table(values="comfort", index="task", columns="generation", aggfunc="mean")
    heat = heat[GEN_ORDER]
    heat = heat.loc[heat.mean(axis=1).sort_values(ascending=False).index]
   
    st.subheader("Pick a task to compare")
    task = st.selectbox("Task", list(TASKS.keys()), format_func=lambda t: TASKS[t][0])
    st.caption(f"Type of task: **{TASKS[task][1]}**")
    st.pyplot(bar_by_generation(survey, task, "Comfort (1-5)"))

    st.subheader("Bird's Eye View ~ Heatmap of Comfort by Task")
    figure, series1 = plt.subplots(figsize=(8, 4.5))
    sns.heatmap(heat, annot=True, fmt=".1f", cmap="Blues", vmin=1, vmax=5,
                linewidths=2, linecolor="white", cbar_kws={"label": "Comfort (1-5)"}, ax=series1)
    series1.set_xlabel("")
    series1.set_ylabel("")
    st.pyplot(figure)
    st.caption("Darker = more comfortable. Tasks are sorted from most to least comfortable.")

    st.write(f"- **Most comfortable:** {heat.index[0]}\n- **Least comfortable:** {heat.index[-1]}")
    st.info("**Pattern:** predictably, people across generation are generally more okay with AI for small, everyday stuff, "
            "but get more nervous when a mistake could really hurt someone, like a car crash, "
            "a missed diagnosis, or losing out on a job.")

def takeaways(survey):
    st.header("⭐ Takeaways ⭐")
    counts = survey["generation"].value_counts()
    st.subheader("What we found")
    st.write("1. **Younger doesn't mean more trusting.** Gen Z was one of the most doubtful groups, "
             "not the most relaxed.\n"
             "2. **Millennials were the least skeptical.** In our stats tests, Gen Z vs. Millennials "
             "was the only gap big enough that it wasn't likely to be chance.\n"
             "3. **It depends on the task.** Everyone is more nervous about AI driving, diagnosing, "
             "or judging job applications than about AI picking a song.\n"
             "4. **Generations are more alike than different.** Most pairs weren't clearly different.")
    st.subheader("Limitations")
    st.write(f"- **Small, uneven groups.** Only {counts.min()} {counts.idxmin()}s compared to "
             f"{counts.max()} {counts.idxmax()}s.\n"
             f"- **Not a random sample.** Mostly women and college grads we could reach online.\n"
             f"- **We didn't test other explanations.** Gender, education, or job could matter more than generation.")
    st.subheader("Recommendations")
    st.write("- **Don't assume young people will trust anything AI says.** Teach everyone how to check AI, at every age.\n"
             "- **Keep an eye on frequent users.** People who use AI the most may double-check it the least.\n"
             "- **Be upfront when AI is making big decisions** about health, jobs, or safety, since that's where people are most uneasy.")


def explore(survey):
    st.header("Explore the data yourself")
    picked = st.multiselect("Generations", GEN_ORDER, default=GEN_ORDER)
    filtered = survey[survey["generation"].isin(picked)]
    col = st.selectbox("Question", list(STATEMENTS) + list(TASKS),
                       format_func=lambda c: STATEMENTS.get(c) or TASKS[c][0])
    # % of each generation that gave each answer, so big and small groups compare fairly
    shares = (filtered.groupby("generation")[col].value_counts(normalize=True)
              .mul(100).reset_index(name="percent"))
    figure, series1 = plt.subplots(figsize=(7, 4))
    sns.barplot(data=shares, x=col, y="percent", hue="generation",
                hue_order=[g for g in GEN_ORDER if g in picked], palette=GEN_COLORS, ax=series1)
    series1.set_xlabel("Answer (1 = disagree / not comfortable, 5 = agree / very comfortable)")
    series1.set_ylabel("% of that generation")
    series1.legend(title="", frameon=False)
    sns.despine()
    st.pyplot(figure)
    st.dataframe(filtered)
    st.caption("This is the cleaned data from cache/survey_clean.csv. "
               "Timestamps and written answers were removed.")


# ---------------------------------------------------------
# PAGE LAYOUT
# ---------------------------------------------------------
st.set_page_config(page_title="AI Skepticism Across Generations")

try:
    survey = load_survey(CLEAN_FILE)
except FileNotFoundError:
    st.error(f"Can't find {CLEAN_FILE}. Run `python code/survey_cleaner.py` first.")
    st.stop()

st.sidebar.title("AI Skepticism Across Generations")
st.sidebar.caption("Research survey on skepticism, built into an interactive data pipeline")
chapter = st.sidebar.radio("Chapters", CHAPTERS)

if chapter == CHAPTERS[0]:
    overview(survey)
elif chapter == CHAPTERS[1]:
    survey_participants(survey)
elif chapter == CHAPTERS[2]:
    how_we_measured(survey)
elif chapter == CHAPTERS[3]:
    how_we_measured_comfort(survey)
elif chapter == CHAPTERS[4]:
    depends_on_task(survey)
elif chapter == CHAPTERS[5]:
    takeaways(survey)
else:
    explore(survey)