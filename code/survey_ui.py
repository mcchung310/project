"""Step 3 of the pipeline: an interactive Streamlit story of the survey results.

Reads the files the first two steps saved in cache/ and walks someone with no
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
SUMMARY_FILE = "cache/generation_summary.csv"
TESTS_FILE = "cache/significance_tests.csv"
TASKS_FILE = "cache/task_comfort.csv"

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

CHAPTERS = ["1. Start here", "2. Who we asked", "3. How we measured it",
            "4. How we measured comfort", "5. Who's most skeptical?",
            "6. Is it a real difference?", "7. It depends on the task",
            "8. Does using AI change things?", "9. What it all means",
            "10. Explore the data yourself"]


# ---------------------------------------------------------
# LOADING
# ---------------------------------------------------------
@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    """Load one of the CSVs the pipeline saved in cache/."""
    return pd.read_csv(filename)


def load_everything():
    """Load all four cache files, or stop the app with instructions if 
    one is missing."""
    try:
        return (load_csv(CLEAN_FILE), load_csv(SUMMARY_FILE),
                load_csv(TESTS_FILE), load_csv(TASKS_FILE))
    except FileNotFoundError:
        st.error("Some data files are missing. From the repo root, run:\n\n"
                 "`python code/survey_cleaner.py` then `python code/survey_stats.py`")
        st.stop()


# ---------------------------------------------------------
# SMALL HELPERS
# ---------------------------------------------------------
def bar_by_generation(df: pd.DataFrame, score: str, ylabel: str, you=None):
    """Bar chart of a score's average per generation, with a 95% range line on each bar."""
    figure, series1 = plt.subplots(figsize=(7, 4))
    sns.barplot(data=df, x="generation", y=score, hue="generation",
                order=GEN_ORDER, hue_order=GEN_ORDER, palette=GEN_COLORS,
                errorbar=("ci", 95), seed=0, err_kws={"linewidth": 1.5},
                ax=series1, legend=False)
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


def plain_p(p: float) -> str:
    """Translate a p-value into plain English."""
    if p < 0.05:
        return "Real difference (very unlikely to be luck)"
    if p < 0.10:
        return "Maybe (could be luck)"
    return "No clear difference (could easily be luck)"


def next_back_buttons():
    """Back / Next buttons that move between chapters using session state."""
    def go(step):
        st.session_state.chapter = CHAPTERS[CHAPTERS.index(st.session_state.chapter) + step]

    i = CHAPTERS.index(st.session_state.chapter)
    st.divider()
    left, right = st.columns(2)
    if i > 0:
        left.button("← Back", on_click=go, args=(-1,))
    if i < len(CHAPTERS) - 1:
        right.button("Next →", on_click=go, args=(1,), type="primary")


# ---------------------------------------------------------
# THE CHAPTERS
# ---------------------------------------------------------
def start_here(survey, summary):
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
    c2.info("💼 **Reading job applications** and deciding who gets an interview")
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
             "Click **Next** to explore the results.")


def who_we_asked(survey, summary):
    st.header("Who we asked")
    st.caption(f"**{len(survey)}** adults across four **generations**")
    table = summary.copy()
    table["Born"] = table["generation"].map(lambda g: GEN_INFO[g][0])
    table["Age now"] = table["generation"].map(lambda g: GEN_INFO[g][1])
    table["% of everyone"] = table["pct"].map(lambda p: f"{p:.0f}%")
    st.dataframe(table[["generation", "Born", "Age now", "n", "% of everyone"]]
                 .rename(columns={"generation": "Generation", "n": "People"}),
                 hide_index=True)

    smallest = summary.sort_values("n").iloc[0]
    st.warning(f"⚠️ **NOTE** that only **{int(smallest['n'])} {smallest['generation']}s** answered. "
               "With that few people, their averages can jump around a lot. "
               "Keep that in mind on every chart.")

    st.subheader("How we found people")
    st.write("We shared an online survey through texts, social media, and email. "
             "That's called a **convenience sample**: we asked people we could reach, not a random slice of the country. "
             "So the group leans a certain way:")
    c1, c2, c3 = st.columns(3)
    c1.metric("Women", f"{(survey['gender'] == 'Woman').mean() * 100:.0f}%")
    college = survey["education"].isin(["Bachelor's degree",
                                         "Graduate or professional degree (e.g., master's, PhD, JD, MD)"])
    c2.metric("Have a college degree", f"{college.mean() * 100:.0f}%")
    c3.metric("Work full-time", f"{(survey['employment'] == 'Employed full-time').mean() * 100:.0f}%")


def how_we_measured(survey, summary):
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

def how_we_measured_comfort(survey, summary):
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

    st.info("**Watch the direction.** The two scores run opposite ways:\n\n"
            "- **Skepticism score:** higher = *more* doubtful of AI\n"
            "- **Comfort score:** higher = *more* okay with AI\n\n"
            "So someone who doesn't trust AI would have a **high** skepticism score and a **low** comfort score.")

    st.subheader("🧪 Try it yourself")
    st.write("How comfortable would you be with AI doing each of these?")
    numbers = []
    for col, (text, kind) in TASKS.items():
        answer = st.select_slider(text, options=list(COMFORT.keys()),
                                  value="Moderately comfortable", key=f"comfort_{col}")
        numbers.append(COMFORT[answer])
    your_score = sum(numbers) / len(numbers)
    st.metric("Your comfort score", f"{your_score:.2f} / 5")
    st.pyplot(bar_by_generation(survey, "comfort_score", "Comfort score (1-5)", you=your_score))
    st.caption("Dashed line = your score  |  Bars = each generation's average from the survey")

def who_is_most_skeptical(survey, summary):
    st.header("Who's most...")
    choice = st.radio("", ["Skeptical?",
                           "Comfortable?"], horizontal=True)
    if choice.startswith("Skeptical"):
        score, label, col = "skep_score", "Skepticism score (1-5, higher = more doubtful)", "skep_mean"
    else:
        score, label, col = "comfort_score", "Comfort score (1-5, higher = more comfortable)", "comfort_mean"

    st.pyplot(bar_by_generation(survey, score, label))
    st.caption("The thin black line on each bar is a **95% range**: where the true average probably is. "
               "A longer line means fewer people or more disagreement, so less certainty.")

    ranked = summary.sort_values(col, ascending=False)
    top, bottom = ranked.iloc[0], ranked.iloc[-1]
    if score == "skep_score":
        st.write(f"- **Most skeptical:** {top['generation']} ({top[col]:.2f})\n"
                 f"- **Least skeptical:** {bottom['generation']} ({bottom[col]:.2f})")
    else:
        st.write(f"- **Most comfortable:** {top['generation']} ({top[col]:.2f})\n"
                 f"- **Least comfortable:** {bottom['generation']} ({bottom[col]:.2f})")
    gen_z = summary.set_index("generation").loc["Gen Z"]


def is_it_real(survey, summary, tests):
    st.header("Is it a real difference, or just luck?")
    st.write("Imagine flipping a coin 10 times and getting 6 heads. That doesn't prove the coin is "
             "rigged. Small differences can happen by chance. The same goes for survey averages: "
             "if we asked a different group of people, the numbers would shift a little.")
    st.write("So we ran a **statistical test**. It gives a **p-value**: the chance we'd see a "
             "difference this big if the generations were actually the same.")
    st.write("- **p below 0.05** (less than a 5% chance it's luck) → we call it a **real difference**\n"
             "- **p above 0.05** → it could just be luck")

    choice = st.radio("Test which score?", ["skep_score", "comfort_score"], horizontal=True,
                      format_func=lambda s: "Skepticism" if s == "skep_score" else "Comfort")
    rows = tests[tests["score"] == choice].copy()
    overall = rows.iloc[0]
    if overall["significant"]:
        st.success(f"**Step 1: Is there any difference between the 4 generations?** "
                   f"Yes (p = {overall['p_value']:.3f}). Something is going on.")
    else:
        st.warning(f"**Step 1: Is there any difference between the 4 generations?** "
                   f"Not clearly (p = {overall['p_value']:.3f}).")

    st.write("**Step 2: Which pairs are actually different?** We compared every pair. "
             "Because we ran 6 comparisons, we made the test stricter "
             "(called a *Holm correction*). The more times you flip the coin, the more likely a weird streak shows up.")
    pairs = rows.iloc[1:].copy()
    pairs["What it means"] = pairs["p_adjusted"].map(plain_p)
    st.dataframe(pairs[["comparison", "p_adjusted", "What it means"]]
                 .rename(columns={"comparison": "Comparison", "p_adjusted": "p-value (adjusted)"}),
                 hide_index=True)
    real = pairs[pairs["significant"]]["comparison"].tolist()
    if real:
        st.info("**Bottom line:** the only real gaps are " + ", ".join(f"**{r}**" for r in real) +
                ". Every other pair is close enough that it could be chance.")
    else:
        st.info("**Bottom line:** no single pair of generations is clearly different on this score.")


def depends_on_task(survey, summary, tasks):
    st.header("Comfort Task Breakdown")
    st.write("We asked how comfortable people would be letting AI do 7 different jobs, "
             "from **1 = not comfortable at all** to **5 = extremely comfortable**.")

    heat = tasks.copy()
    heat["task"] = heat["task"].map(lambda t: TASKS[t][0])
    heat = heat.set_index("task")
    heat = heat.loc[heat.mean(axis=1).sort_values(ascending=False).index]
    figure, series1 = plt.subplots(figsize=(8, 4.5))
    sns.heatmap(heat, annot=True, fmt=".1f", cmap="Blues", vmin=1, vmax=5,
                linewidths=2, linecolor="white", cbar_kws={"label": "Comfort (1-5)"}, ax=series1)
    series1.set_xlabel("")
    series1.set_ylabel("")
    st.pyplot(figure)
    st.caption("Darker = more comfortable. Tasks are sorted from most to least comfortable.")

    most, least = heat.index[0], heat.index[-1]
    st.write(f"- **Most comfortable:** {most}\n- **Least comfortable:** {least}")
    st.info("**The pattern:** every generation is fine with AI for small, everyday stuff, "
            "and gets a lot more nervous when a mistake could really hurt someone, like a car crash, "
            "a missed diagnosis, or losing out on a job.")

    st.subheader("Pick a task to compare")
    task = st.selectbox("Task", list(TASKS.keys()), format_func=lambda t: TASKS[t][0])
    st.caption(f"Type of task: **{TASKS[task][1]}**")
    st.pyplot(bar_by_generation(survey, task, "Comfort (1-5)"))

    st.subheader("The one thing almost everyone agrees on")
    real = survey.groupby("generation")["att_real"].mean().reindex(GEN_ORDER)
    agree_pct = (survey["att_real"] >= 4).mean() * 100
    st.write(f"*\"AI makes it harder to know what's real online.\"* **{agree_pct:.0f}%** of everyone "
             f"agreed or strongly agreed. Averages by generation ran from "
             f"{real.min():.2f} to {real.max():.2f} out of 5.")


def using_ai(survey, summary):
    st.header("Does using AI change how you feel about it?")
    st.write("Maybe it's not about age at all. Maybe people who use AI more just trust it more. "
             "Here's the average skepticism score based on how often people said they use AI:")
    by_use = (survey.groupby("ai_freq")["skep_score"].agg(["mean", "size"])
              .reindex([f for f in FREQ_ORDER if f in survey["ai_freq"].unique()]).reset_index())
    figure, series1 = plt.subplots(figsize=(7, 4))
    series1.barh(by_use["ai_freq"], by_use["mean"], color="#257de0", height=0.6)
    for y, (m, n) in enumerate(zip(by_use["mean"], by_use["size"])):
        series1.text(m + 0.05, y, f"{m:.2f}  (n={n})", va="center")
    series1.set_xlim(1, 5)
    series1.set_xlabel("Skepticism score (1-5)")
    series1.invert_yaxis()
    sns.despine()
    st.pyplot(figure)
    st.caption("n = number of people in that group.")

    daily = survey["ai_freq"].isin(["About once a day", "Several times a day"])
    know = survey["ai_know"].isin(["Very knowledgeable", "Extremely knowledgeable"])
    table = pd.DataFrame({
        "Use AI daily": daily.groupby(survey["generation"]).mean() * 100,
        "Say they know a lot about AI": know.groupby(survey["generation"]).mean() * 100,
    }).reindex(GEN_ORDER).round(0).astype(int).astype(str) + "%"
    st.dataframe(table)
    st.info("**What this suggests:** how familiar someone is with AI might matter more than their age. "
            "We didn't formally test this, so treat it as a lead, not a conclusion.")


def what_it_means(survey, summary, tests):
    st.header("What it all means")
    ranked = summary.sort_values("skep_mean", ascending=False)
    real = tests[(tests["score"] == "skep_score") & tests["significant"]
                 & tests["comparison"].str.contains(" vs ")]["comparison"].tolist()
    st.subheader("What we found")
    st.write(f"1. **Younger doesn't mean more trusting.** Gen Z was one of the most doubtful groups, "
             f"not the most relaxed.\n"
             f"2. **{ranked.iloc[-1]['generation']}s were the least skeptical.** "
             f"Real gaps: {', '.join(real) if real else 'none clearly'}.\n"
             f"3. **It depends on the task.** Everyone is more nervous about AI driving, diagnosing, "
             f"or judging job applications than about AI picking a song.\n"
             f"4. **Generations are more alike than different.** Most pairs weren't clearly different.")
    st.subheader("What we can't say (limitations)")
    small = summary.sort_values("n").iloc[0]
    st.write(f"- **Small, uneven groups.** Only {int(small['n'])} {small['generation']}s compared to "
             f"{int(summary['n'].max())} in the biggest group.\n"
             f"- **Not a random sample.** Mostly women and college grads we could reach online.\n"
             f"- **We didn't test other explanations.** Gender, education, or job could matter more than generation.")
    st.subheader("So what should people do?")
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
st.set_page_config(page_title="AI Skepticism Across Generations", page_icon="🤖")
survey, summary, tests, tasks = load_everything()

if "chapter" not in st.session_state:
    st.session_state.chapter = CHAPTERS[0]

st.sidebar.title("🤖 AI Skepticism Across Generations")
st.sidebar.caption("IST 414 survey, built into an IST 356 data pipeline")
st.sidebar.radio("Chapters", CHAPTERS, key="chapter")
with st.sidebar.expander("📖 Words to know"):
    st.write("**AI:** computer programs that make decisions or create things people used to do.\n\n"
             "**Skeptical:** doubtful; wants proof before trusting.\n\n"
             "**Generation:** people born around the same years.\n\n"
             "**Average (mean):** add everything up, divide by how many.\n\n"
             "**Likert scale:** an agree-to-disagree scale turned into numbers 1-5.\n\n"
             "**p-value:** the chance a difference is just luck. Under 0.05 = probably real.")

chapter = st.session_state.chapter
st.progress((CHAPTERS.index(chapter) + 1) / len(CHAPTERS), text=chapter)

if chapter == CHAPTERS[0]:
    start_here(survey, summary)
elif chapter == CHAPTERS[1]:
    who_we_asked(survey, summary)
elif chapter == CHAPTERS[2]:
    how_we_measured(survey, summary)
elif chapter == CHAPTERS[3]:
    how_we_measured_comfort(survey, summary)
elif chapter == CHAPTERS[4]:
    who_is_most_skeptical(survey, summary)
elif chapter == CHAPTERS[5]:
    is_it_real(survey, summary, tests)
elif chapter == CHAPTERS[6]:
    depends_on_task(survey, summary, tasks)
elif chapter == CHAPTERS[7]:
    using_ai(survey, summary)
elif chapter == CHAPTERS[8]:
    what_it_means(survey, summary, tests)
else:
    explore(survey)

next_back_buttons()