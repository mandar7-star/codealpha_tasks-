"""
TASK 2: Chatbot for FAQs
-------------------------
A simple FAQ chatbot that:
  - Stores a collection of FAQs (question + answer pairs)
  - Preprocesses text (lowercase, remove punctuation, tokenize, remove stopwords, lemmatize)
  - Matches the user's question to the most similar FAQ using TF-IDF + cosine similarity
  - Replies with the best matching answer
  - Includes a simple command-line chat UI (loop) — a Tkinter chat window is
    also provided at the bottom, commented in, if you want a GUI instead.

HOW TO RUN:
    1. Install required libraries:
         pip install nltk scikit-learn
    2. Run:
         python task2_faq_chatbot.py

The first time you run it, NLTK will download a couple of small data
packages (punkt, stopwords, wordnet) automatically.
"""

import string
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# One-time NLTK setup (downloads happen only once, then are cached)
# ---------------------------------------------------------------------------
for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet"]:
    try:
        nltk.data.find(f"tokenizers/{pkg}" if "punkt" in pkg else f"corpora/{pkg}")
    except LookupError:
        nltk.download(pkg, quiet=True)

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

STOP_WORDS = set(stopwords.words("english"))
LEMMATIZER = WordNetLemmatizer()


# ---------------------------------------------------------------------------
# STEP 1: Collect FAQs (question + answer pairs).
# Replace/expand this list with FAQs about YOUR topic or product.
# ---------------------------------------------------------------------------
FAQS = [
    {
        "question": "What are your business hours?",
        "answer": "We are open Monday to Saturday, 9 AM to 6 PM.",
    },
    {
        "question": "How can I reset my password?",
        "answer": "Go to the login page, click 'Forgot Password', and follow the instructions sent to your email.",
    },
    {
        "question": "Do you offer refunds?",
        "answer": "Yes, we offer a full refund within 7 days of purchase if you are not satisfied.",
    },
    {
        "question": "How do I contact customer support?",
        "answer": "You can email support@example.com or call our helpline at 1800-123-456.",
    },
    {
        "question": "What payment methods do you accept?",
        "answer": "We accept credit/debit cards, UPI, net banking, and popular wallets like Paytm and Google Pay.",
    },
    {
        "question": "Can I track my order?",
        "answer": "Yes, once your order is shipped you will receive a tracking link via email and SMS.",
    },
    {
        "question": "Is there a mobile app available?",
        "answer": "Yes, our app is available on both the Google Play Store and the Apple App Store.",
    },
    {
        "question": "How do I cancel my subscription?",
        "answer": "Go to Account Settings > Subscription > Cancel Subscription. It will remain active until the end of the billing cycle.",
    },
]


# ---------------------------------------------------------------------------
# STEP 2: Preprocess text (tokenize, remove stopwords/punctuation, lemmatize)
# ---------------------------------------------------------------------------
def preprocess(text: str) -> str:
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = word_tokenize(text)
    tokens = [LEMMATIZER.lemmatize(t) for t in tokens if t not in STOP_WORDS]
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# STEP 3: Match user question to the most similar FAQ using TF-IDF + cosine similarity
# ---------------------------------------------------------------------------
class FAQChatbot:
    def __init__(self, faqs):
        self.faqs = faqs
        self.questions_clean = [preprocess(f["question"]) for f in faqs]

        # Fit TF-IDF on the FAQ question bank once, at start-up.
        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = self.vectorizer.fit_transform(self.questions_clean)

    def get_response(self, user_input: str, threshold: float = 0.25):
        """
        STEP 4: Return the best matching FAQ answer, or a fallback message
        if nothing is similar enough (controlled by `threshold`).
        """
        cleaned = preprocess(user_input)
        if not cleaned.strip():
            return "Could you please rephrase your question?", 0.0

        user_vec = self.vectorizer.transform([cleaned])
        similarities = cosine_similarity(user_vec, self.faq_vectors)[0]

        best_idx = similarities.argmax()
        best_score = similarities[best_idx]

        if best_score < threshold:
            return ("Sorry, I couldn't find a matching answer for that. "
                    "Please try rephrasing, or contact support@example.com."), best_score

        return self.faqs[best_idx]["answer"], best_score


# ---------------------------------------------------------------------------
# Simple command-line chat UI
# ---------------------------------------------------------------------------
def run_cli_chat():
    bot = FAQChatbot(FAQS)
    print("=" * 55)
    print(" FAQ Chatbot  (type 'quit' or 'exit' to stop)")
    print("=" * 55)
    for f in FAQS:
        print(f"  • {f['question']}")
    print("-" * 55)

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit"):
            print("Bot: Goodbye! 👋")
            break

        answer, score = bot.get_response(user_input)
        print(f"Bot: {answer}   (confidence: {score:.2f})")


if __name__ == "__main__":
    run_cli_chat()



"""
import tkinter as tk

def run_gui_chat():
    bot = FAQChatbot(FAQS)
    root = tk.Tk()
    root.title("FAQ Chatbot")
    root.geometry("420x520")

    chat_log = tk.Text(root, state="disabled", wrap="word", bg="#f7f7f7")
    chat_log.pack(fill="both", expand=True, padx=8, pady=8)

    entry_frame = tk.Frame(root)
    entry_frame.pack(fill="x", padx=8, pady=8)

    entry = tk.Entry(entry_frame)
    entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def add_message(sender, msg):
        chat_log.config(state="normal")
        chat_log.insert(tk.END, f"{sender}: {msg}\\n\\n")
        chat_log.config(state="disabled")
        chat_log.see(tk.END)

    def send():
        user_msg = entry.get().strip()
        if not user_msg:
            return
        entry.delete(0, tk.END)
        add_message("You", user_msg)
        answer, _ = bot.get_response(user_msg)
        add_message("Bot", answer)

    send_btn = tk.Button(entry_frame, text="Send", command=send)
    send_btn.pack(side="right")
    entry.bind("<Return>", lambda event: send())

    add_message("Bot", "Hi! Ask me a question about our product/service.")
    root.mainloop()

# run_gui_chat()
"""