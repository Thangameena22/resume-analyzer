import customtkinter as ctk
from tkinter import filedialog
from PIL import Image
import PyPDF2
import sqlite3
from reportlab.pdfgen import canvas
import matplotlib.pyplot as plt
import os

# ---------------- APP CONFIG ---------------- #

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("1200x700")
app.title("AI Resume Analyzer PRO")
app.resizable(True, True)

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

icon = os.path.join(ASSETS, "icon.ico")
bg_img = os.path.join(ASSETS, "bg.jpg")
splash_img = os.path.join(ASSETS, "splash.png")

if os.path.exists(icon):
    try:
        app.iconbitmap(icon)
    except:
        pass

# ---------------- DATABASE ---------------- #

def db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS history(
        username TEXT,
        score INTEGER,
        skills TEXT
    )
    """)

    conn.commit()
    return conn


# ---------------- GLOBAL ---------------- #

user = ""
score_val = 0

skills = [
    "python","java","sql","html","css","javascript",
    "react","git","github","flask","api","database"
]

main = None
score_label = None
skills_frame = None


# ---------------- CLEAR ---------------- #

def clear():
    for w in app.winfo_children():
        w.destroy()


# ---------------- SPLASH ---------------- #

def splash():
    clear()

    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    img = ctk.CTkImage(Image.open(splash_img), size=(1200,700))
    ctk.CTkLabel(frame, image=img, text="").pack()

    app.after(2000, login)


# ---------------- LOGIN ---------------- #

def login():
    clear()

    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    bg = ctk.CTkImage(Image.open(bg_img), size=(1200,700))
    ctk.CTkLabel(frame, image=bg, text="").place(x=0,y=0)

    box = ctk.CTkFrame(frame, width=350, height=400)
    box.place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(box, text="LOGIN",
                 font=("Arial", 24, "bold")).pack(pady=20)

    global u, p, status

    u = ctk.CTkEntry(box, placeholder_text="Username")
    u.pack(pady=10)

    p = ctk.CTkEntry(box, placeholder_text="Password", show="*")
    p.pack(pady=10)

    ctk.CTkButton(box, text="Login", command=login_user).pack(pady=10)
    ctk.CTkButton(box, text="Register", command=register).pack()

    status = ctk.CTkLabel(box, text="")
    status.pack()


def login_user():
    global user

    conn = db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                (u.get(), p.get()))

    if cur.fetchone():
        user = u.get()
        dashboard()
    else:
        status.configure(text="Invalid Login ❌")


def register():
    conn = db()
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO users VALUES (?,?)",
                    (u.get(), p.get()))
        conn.commit()
        status.configure(text="Registered ✅")
    except:
        status.configure(text="User Exists ❌")


# ---------------- CHATBOT (IMPROVED AI) ---------------- #

def bot(msg):
    msg = msg.lower()

    if "hello" in msg or "hi" in msg:
        return "👋 Hello! I can help improve your resume."

    if "resume" in msg:
        return "📄 Keep 1 page resume + add real projects + GitHub link."

    if "ats" in msg:
        return "📊 Add Python + SQL + Flask + Projects + keywords."

    if "job" in msg:
        return "💼 Try: Python Developer, Backend Developer, Data Analyst."

    if "score" in msg:
        return "🔥 Improve skills match + add projects = higher ATS score."

    return "Ask: resume / ats / job / score"


# ---------------- ANALYZE ---------------- #

def analyze():
    global score_val

    file = filedialog.askopenfilename(filetypes=[("PDF","*.pdf")])
    if not file:
        return

    text = ""
    pdf = PyPDF2.PdfReader(file)

    for p in pdf.pages:
        if p.extract_text():
            text += p.extract_text().lower()

    found = [s for s in skills if s in text]
    missing = [s for s in skills if s not in text]

    score_val = int((len(found)/len(skills))*100)

    score_label.configure(text=f"{score_val}%")

    show_skills(found, missing)
    save_history(found)


# ---------------- SAVE HISTORY ---------------- #

def save_history(found):
    conn = db()
    cur = conn.cursor()
    cur.execute("INSERT INTO history VALUES (?,?,?)",
                (user, score_val, ", ".join(found)))
    conn.commit()


# ---------------- SKILLS UI (CLEAN CARDS) ---------------- #

def show_skills(found, missing):

    for w in skills_frame.winfo_children():
        w.destroy()

    box1 = ctk.CTkFrame(skills_frame, fg_color="#111827")
    box1.pack(pady=10, fill="x")

    ctk.CTkLabel(box1, text="FOUND SKILLS",
                 text_color="lightgreen",
                 font=("Arial", 16,"bold")).pack()

    for s in found:
        ctk.CTkLabel(box1, text=f"✔ {s}",
                     text_color="lightgreen").pack()

    box2 = ctk.CTkFrame(skills_frame, fg_color="#111827")
    box2.pack(pady=10, fill="x")

    ctk.CTkLabel(box2, text="MISSING SKILLS",
                 text_color="red",
                 font=("Arial", 16,"bold")).pack()

    for s in missing:
        ctk.CTkLabel(box2, text=f"✖ {s}",
                     text_color="red").pack()


# ---------------- CHART (FRONT FIXED) ---------------- #

def chart():
    plt.figure()
    plt.pie([score_val, 100-score_val],
            labels=["Score","Gap"],
            autopct="%1.1f%%")
    plt.title("ATS SCORE")
    plt.show()


# ---------------- EXPORT ---------------- #

def export():
    pdf = canvas.Canvas("report.pdf")
    pdf.drawString(200,800,"AI Resume Report")
    pdf.drawString(100,750,f"User: {user}")
    pdf.drawString(100,730,f"Score: {score_val}%")
    pdf.save()


# ---------------- HISTORY POPUP ---------------- #

def history():

    pop = ctk.CTkToplevel(app)
    pop.geometry("600x500")
    pop.title("History")
    pop.lift()
    pop.attributes("-topmost", True)

    box = ctk.CTkTextbox(pop, width=550, height=450)
    box.pack(pady=10)

    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM history WHERE username=?", (user,))
    rows = cur.fetchall()

    for r in rows:
        box.insert("end", f"Score: {r[1]}% | Skills: {r[2]}\n\n")


# ---------------- CHAT POPUP (ADVANCED AI) ---------------- #

def chat():

    pop = ctk.CTkToplevel(app)
    pop.geometry("600x500")
    pop.title("AI Chatbot")
    pop.lift()
    pop.attributes("-topmost", True)

    box = ctk.CTkTextbox(pop, height=350)
    box.pack(pady=10)

    entry = ctk.CTkEntry(pop, width=400)
    entry.pack()

    def send():
        msg = entry.get()

        box.insert("end", f"\nYou: {msg}\n")
        box.insert("end", f"AI: {bot(msg)}\n")
        entry.delete(0,"end")

    ctk.CTkButton(pop, text="Send", command=send).pack(pady=10)


# ---------------- DASHBOARD (FIXED FULL UI) ---------------- #

def dashboard():
    clear()

    # SIDEBAR
    side = ctk.CTkFrame(app, width=240, fg_color="#0b1220")
    side.pack(side="left", fill="y")

    ctk.CTkLabel(side, text="🤖 AI Resume",
                 font=("Arial", 20, "bold")).pack(pady=30)

    ctk.CTkButton(side, text="Analyze Resume",
                  command=analyze).pack(pady=10, fill="x", padx=10)

    ctk.CTkButton(side, text="History",
                  command=history).pack(pady=10, fill="x", padx=10)

    ctk.CTkButton(side, text="AI Chatbot",
                  command=chat).pack(pady=10, fill="x", padx=10)

    # MAIN SCROLLABLE AREA (FIXED)
    global main, score_label, skills_frame

    main = ctk.CTkScrollableFrame(app, fg_color="#0f172a")
    main.pack(side="right", fill="both", expand=True)

    ctk.CTkLabel(main,
                 text=f"Welcome {user}",
                 font=("Arial", 28, "bold")).pack(pady=20)

    box = ctk.CTkFrame(main, width=250, height=140,
                       fg_color="#2563eb", corner_radius=20)
    box.pack(pady=10)
    box.pack_propagate(False)

    score_label = ctk.CTkLabel(box, text="0%",
                              font=("Arial", 40, "bold"),
                              text_color="white")
    score_label.pack()

    ctk.CTkButton(main, text="Upload Resume PDF",
                  command=analyze).pack(pady=10)

    ctk.CTkButton(main, text="Show Chart",
                  command=chart).pack(pady=5)

    ctk.CTkButton(main, text="Export PDF",
                  command=export,
                  fg_color="green").pack(pady=5)

    skills_frame = ctk.CTkScrollableFrame(main, width=900, height=300)
    skills_frame.pack(pady=10)


# ---------------- START ---------------- #

splash()
app.mainloop()