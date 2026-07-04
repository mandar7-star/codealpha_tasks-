"""
TASK 1: Language Translation Tool
-----------------------------------
A simple desktop GUI app that lets the user:
  - Enter text
  - Select a source language and a target language
  - Translate the text using an online translation API
  - View the translated text
  - Copy the result to clipboard (extra usability feature)

HOW TO RUN:
    1. Install the one required library:
         pip install deep-translator
    2. Run:
         python task1_translation_tool.py


"""

import tkinter as tk
from tkinter import ttk, messagebox
from deep_translator import GoogleTranslator


# ---------------------------------------------------------------------------
# STEP 1 & 2: List of supported languages + the translation function
# ---------------------------------------------------------------------------

# A handy subset of languages. deep_translator also has
# GoogleTranslator().get_supported_languages() if you want the full list.
LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja",
    "Arabic": "ar",
    "Russian": "ru",
    "Portuguese": "pt",
    "Italian": "it",
}


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """
    STEP 2 & 3: Send the text to a translation API and get the response.

    Using deep_translator's GoogleTranslator here (no API key needed).

    --- If you want to use the OFFICIAL Google Cloud Translate API instead ---
    from google.cloud import translate_v2 as translate
    client = translate.Client()  # needs GOOGLE_APPLICATION_CREDENTIALS env var
    result = client.translate(text, source_language=source_lang, target_language=target_lang)
    return result["translatedText"]

    --- If you want to use Microsoft Translator instead ---
    import requests, uuid
    endpoint = "https://api.cognitive.microsofttranslator.com/translate"
    params = {"api-version": "3.0", "from": source_lang, "to": target_lang}
    headers = {
        "Ocp-Apim-Subscription-Key": "<YOUR_KEY>",
        "Ocp-Apim-Subscription-Region": "<YOUR_REGION>",
        "Content-type": "application/json",
        "X-ClientTraceId": str(uuid.uuid4()),
    }
    body = [{"text": text}]
    resp = requests.post(endpoint, params=params, headers=headers, json=body)
    return resp.json()[0]["translations"][0]["text"]
    ---------------------------------------------------------------------------
    """
    if not text.strip():
        return ""
    translator = GoogleTranslator(source=source_lang, target=target_lang)
    return translator.translate(text)


# ---------------------------------------------------------------------------
# STEP 1 & 4: Simple Tkinter user interface
# ---------------------------------------------------------------------------

class TranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Language Translation Tool")
        self.root.geometry("600x480")
        self.root.resizable(False, False)

        title = tk.Label(root, text="🌐 Language Translation Tool",
                          font=("Segoe UI", 16, "bold"))
        title.pack(pady=10)

        # --- Language selection row ---
        lang_frame = tk.Frame(root)
        lang_frame.pack(pady=5)

        tk.Label(lang_frame, text="From:").grid(row=0, column=0, padx=5)
        self.source_lang = ttk.Combobox(lang_frame, values=list(LANGUAGES.keys()),
                                         state="readonly", width=18)
        self.source_lang.current(0)  # Auto Detect
        self.source_lang.grid(row=0, column=1, padx=5)

        tk.Label(lang_frame, text="To:").grid(row=0, column=2, padx=5)
        self.target_lang = ttk.Combobox(lang_frame, values=list(LANGUAGES.keys()),
                                         state="readonly", width=18)
        self.target_lang.current(1)  # English
        self.target_lang.grid(row=0, column=3, padx=5)

        # --- Input text box ---
        tk.Label(root, text="Enter text:").pack(anchor="w", padx=20)
        self.input_text = tk.Text(root, height=8, width=68, wrap="word")
        self.input_text.pack(padx=20, pady=5)

        # --- Buttons ---
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        translate_btn = tk.Button(btn_frame, text="Translate ➜",
                                   command=self.on_translate, bg="#4CAF50", fg="white",
                                   font=("Segoe UI", 10, "bold"), padx=10)
        translate_btn.grid(row=0, column=0, padx=10)

        clear_btn = tk.Button(btn_frame, text="Clear", command=self.on_clear)
        clear_btn.grid(row=0, column=1, padx=10)

        copy_btn = tk.Button(btn_frame, text="📋 Copy Result", command=self.on_copy)
        copy_btn.grid(row=0, column=2, padx=10)

        # --- Output text box ---
        tk.Label(root, text="Translated text:").pack(anchor="w", padx=20)
        self.output_text = tk.Text(root, height=8, width=68, wrap="word", bg="#f4f4f4")
        self.output_text.pack(padx=20, pady=5)

    def on_translate(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Empty input", "Please enter some text to translate.")
            return

        source_code = LANGUAGES[self.source_lang.get()]
        target_code = LANGUAGES[self.target_lang.get()]

        try:
            translated = translate_text(text, source_code, target_code)
        except Exception as e:
            messagebox.showerror("Translation failed", f"Something went wrong:\n{e}")
            return

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, translated)

    def on_clear(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)

    def on_copy(self):
        result = self.output_text.get("1.0", tk.END).strip()
        if result:
            self.root.clipboard_clear()
            self.root.clipboard_append(result)
            messagebox.showinfo("Copied", "Translated text copied to clipboard!")
        else:
            messagebox.showwarning("Nothing to copy", "Translate something first.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TranslatorApp(root)
    root.mainloop()