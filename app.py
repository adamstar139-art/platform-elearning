#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
منصة التعلم والدعوة — Streamlit + Supabase (PostgreSQL)
جمعية التعلم الإلكتروني + جمعية الدعوة والتعليم للغات الأفريقية

النشر: Streamlit Community Cloud، والبيانات دائمة في Supabase.
سر الاتصال DATABASE_URL يوضع في Streamlit Secrets فقط، لا في الكود.
بدون DATABASE_URL تعمل محليًا على SQLite للتجربة فقط.
"""
import hashlib
import hmac
import os
import secrets as py_secrets
import sqlite3
import string

import streamlit as st

# ---------------------------------------------------------------- اللغات
LANGS = {
    "ar": {"name": "العربية", "platform": "منصة التعلم والدعوة",
           "assoc": "جمعية التعلم الإلكتروني وجمعية الدعوة والتعليم للغات الأفريقية",
           "login": "تسجيل الدخول", "logout": "خروج", "back": "رجوع", "home": "الرئيسية",
           "admin": "مدير", "teacher": "معلم", "student": "طالب",
           "username": "اسم المستخدم / رقم الجوال", "password": "كلمة المرور / الرقم السري",
           "name": "الاسم", "mobile": "رقم الجوال", "nationality": "الجنسية",
           "subject": "المادة", "association": "الجمعية", "both": "الجمعيتان",
           "create_teacher": "إنشاء معلم", "teachers": "المعلمون", "classes": "الفصول",
           "create_class": "إنشاء فصل", "class_name": "اسم الفصل", "invite": "رابط دعوة الطلاب",
           "register": "تسجيل طالب جديد", "with_teacher": "مع المعلم", "join": "إرسال والانضمام",
           "assignments": "الواجبات", "quizzes": "الاختبارات", "live": "الحصص المباشرة (زوم)",
           "videos": "دروس الفيديو", "interactive": "أنشطة تفاعلية", "create": "إنشاء",
           "title": "العنوان", "desc": "الوصف / السؤال", "due": "موعد التسليم",
           "submit": "تسليم", "answer": "إجابتك", "score": "الدرجة", "students": "الطلاب",
           "grades": "الدرجات والتسليمات", "welcome": "أهلًا بك", "settings": "الإعدادات",
           "features": "حسابات مدير ومعلم وطالب، فصول، واجبات، اختبارات مصححة تلقائيًا، حصص زوم، دروس فيديو وأنشطة تفاعلية."},
    "en": {"name": "English", "platform": "Learning & Da'wah Platform",
           "assoc": "E-Learning Association & Da'wah and Education for African Languages Association",
           "login": "Log in", "logout": "Log out", "back": "Back", "home": "Home",
           "admin": "Admin", "teacher": "Teacher", "student": "Student",
           "username": "Username / Mobile", "password": "Password / PIN",
           "name": "Name", "mobile": "Mobile number", "nationality": "Nationality",
           "subject": "Subject", "association": "Association", "both": "Both associations",
           "create_teacher": "Create teacher", "teachers": "Teachers", "classes": "Classes",
           "create_class": "Create class", "class_name": "Class name", "invite": "Student invite link",
           "register": "New student registration", "with_teacher": "With teacher", "join": "Submit and join",
           "assignments": "Assignments", "quizzes": "Quizzes", "live": "Live classes (Zoom)",
           "videos": "Video lessons", "interactive": "Interactive activities", "create": "Create",
           "title": "Title", "desc": "Description / Question", "due": "Due date",
           "submit": "Submit", "answer": "Your answer", "score": "Score", "students": "Students",
           "grades": "Grades & submissions", "welcome": "Welcome", "settings": "Settings",
           "features": "Admin, teacher and student accounts, classes, assignments, auto-graded quizzes, Zoom classes, video lessons and interactive activities."},
    "fr": {"name": "Français", "platform": "Plateforme d'Apprentissage et de Da'wah",
           "assoc": "Association d'E-Learning et Association de Da'wah et d'Éducation pour les Langues Africaines",
           "login": "Se connecter", "logout": "Déconnexion", "back": "Retour", "home": "Accueil",
           "admin": "Administrateur", "teacher": "Enseignant", "student": "Étudiant",
           "username": "Nom d'utilisateur / Mobile", "password": "Mot de passe / Code PIN",
           "name": "Nom", "mobile": "Numéro de mobile", "nationality": "Nationalité",
           "subject": "Matière", "association": "Association", "both": "Les deux associations",
           "create_teacher": "Créer un enseignant", "teachers": "Enseignants", "classes": "Classes",
           "create_class": "Créer une classe", "class_name": "Nom de la classe", "invite": "Lien d'invitation",
           "register": "Inscription d'un nouvel étudiant", "with_teacher": "Avec l'enseignant", "join": "Envoyer et rejoindre",
           "assignments": "Devoirs", "quizzes": "Quiz", "live": "Cours en direct (Zoom)",
           "videos": "Leçons vidéo", "interactive": "Activités interactives", "create": "Créer",
           "title": "Titre", "desc": "Description / Question", "due": "Date limite",
           "submit": "Envoyer", "answer": "Votre réponse", "score": "Note", "students": "Étudiants",
           "grades": "Notes et envois", "welcome": "Bienvenue", "settings": "Paramètres",
           "features": "Comptes administrateur, enseignant et étudiant, classes, devoirs, quiz corrigés automatiquement, cours Zoom, vidéos et activités interactives."},
    "pt": {"name": "Português", "platform": "Plataforma de Aprendizagem e Da'wah",
           "assoc": "Associação de E-Learning e Associação de Da'wah e Educação para Línguas Africanas",
           "login": "Entrar", "logout": "Sair", "back": "Voltar", "home": "Início",
           "admin": "Administrador", "teacher": "Professor", "student": "Aluno",
           "username": "Usuário / Celular", "password": "Senha / PIN",
           "name": "Nome", "mobile": "Número de celular", "nationality": "Nacionalidade",
           "subject": "Disciplina", "association": "Associação", "both": "Ambas as associações",
           "create_teacher": "Criar professor", "teachers": "Professores", "classes": "Turmas",
           "create_class": "Criar turma", "class_name": "Nome da turma", "invite": "Link de convite",
           "register": "Registro de novo aluno", "with_teacher": "Com o professor", "join": "Enviar e entrar",
           "assignments": "Tarefas", "quizzes": "Testes", "live": "Aulas ao vivo (Zoom)",
           "videos": "Aulas em vídeo", "interactive": "Atividades interativas", "create": "Criar",
           "title": "Título", "desc": "Descrição / Pergunta", "due": "Prazo",
           "submit": "Enviar", "answer": "Sua resposta", "score": "Nota", "students": "Alunos",
           "grades": "Notas e envios", "welcome": "Bem-vindo", "settings": "Configurações",
           "features": "Contas de administrador, professor e aluno, turmas, tarefas, testes corrigidos automaticamente, aulas Zoom, vídeos e atividades interativas."},
}

# ---------------------------------------------------------------- قاعدة البيانات
def _secret(key, default=""):
    try:
        return str(st.secrets.get(key, "") or os.environ.get(key, default))
    except Exception:
        return os.environ.get(key, default)

DATABASE_URL = _secret("DATABASE_URL")
IS_POSTGRES = DATABASE_URL.startswith(("postgres://", "postgresql://"))
SQLITE_PATH = os.environ.get("PLATFORM_SQLITE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "platform_local.db"))

def _connect():
    if IS_POSTGRES:
        import psycopg
        from psycopg.rows import dict_row
        return psycopg.connect(DATABASE_URL, row_factory=dict_row, autocommit=True)
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def query(sql, params=(), fetch="all"):
    """SQL بعلامات ? — تُحوَّل إلى %s في PostgreSQL. fetch: all|one|none|id"""
    if IS_POSTGRES:
        sql = sql.replace("?", "%s")
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if fetch == "id":
            row = cur.fetchone()
            result = row["id"] if isinstance(row, dict) else row[0]
        elif fetch == "one":
            row = cur.fetchone()
            result = dict(row) if row else None
        elif fetch == "all":
            result = [dict(r) for r in cur.fetchall()]
        else:
            result = None
        if not IS_POSTGRES:
            conn.commit()
        return result
    finally:
        conn.close()

POSTGRES_DDL = [
    """CREATE TABLE IF NOT EXISTS users(
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        role text NOT NULL CHECK(role IN ('admin','teacher','student')),
        name text NOT NULL, login text NOT NULL UNIQUE, password_hash text NOT NULL,
        mobile text, nationality text, subject text, association text,
        created_at timestamptz NOT NULL DEFAULT now())""",
    """CREATE TABLE IF NOT EXISTS classes(
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        name text NOT NULL, teacher_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        invite_code text NOT NULL UNIQUE, association text,
        created_at timestamptz NOT NULL DEFAULT now())""",
    """CREATE TABLE IF NOT EXISTS enrollments(
        student_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        class_id bigint NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
        created_at timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY(student_id, class_id))""",
    """CREATE TABLE IF NOT EXISTS items(
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        class_id bigint NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
        kind text NOT NULL CHECK(kind IN ('assignment','quiz','live','video','interactive')),
        title text NOT NULL, body text, url text, extra text, due text,
        created_at timestamptz NOT NULL DEFAULT now())""",
    """CREATE TABLE IF NOT EXISTS submissions(
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        item_id bigint NOT NULL REFERENCES items(id) ON DELETE CASCADE,
        student_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        answer text, score text, feedback text,
        created_at timestamptz NOT NULL DEFAULT now())""",
    """CREATE TABLE IF NOT EXISTS attendance(
        id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        item_id bigint NOT NULL REFERENCES items(id) ON DELETE CASCADE,
        student_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        created_at timestamptz NOT NULL DEFAULT now(),
        UNIQUE(item_id, student_id))""",
    "CREATE INDEX IF NOT EXISTS idx_classes_teacher ON classes(teacher_id)",
    "CREATE INDEX IF NOT EXISTS idx_items_class ON items(class_id, kind)",
    "CREATE INDEX IF NOT EXISTS idx_submissions_item ON submissions(item_id)",
    "CREATE INDEX IF NOT EXISTS idx_enrollments_class ON enrollments(class_id)",
]
SQLITE_DDL = [s.replace("bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY", "INTEGER PRIMARY KEY")
                .replace("bigint", "INTEGER").replace("timestamptz", "TEXT")
                .replace("DEFAULT now()", "DEFAULT CURRENT_TIMESTAMP") for s in POSTGRES_DDL]

def pw_hash(password):
    salt = py_secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
    return f"pbkdf2${salt}${digest}"

def pw_check(password, stored):
    try:
        _, salt, digest = stored.split("$", 2)
        calc = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
        return hmac.compare_digest(calc, digest)
    except Exception:
        return False

def init_db():
    for stmt in (POSTGRES_DDL if IS_POSTGRES else SQLITE_DDL):
        query(stmt, fetch="none")
    if IS_POSTGRES:
        # منع الوصول العام عبر anon/authenticated؛ الاتصال المباشر من Streamlit فقط
        for table in ("users", "classes", "enrollments", "items", "submissions", "attendance"):
            query(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY", fetch="none")
    if not query("SELECT id FROM users WHERE role='admin' LIMIT 1", fetch="one"):
        username = _secret("ADMIN_USERNAME", "admin") or "admin"
        password = _secret("ADMIN_PASSWORD", "admin123") or "admin123"
        query("INSERT INTO users(role,name,login,password_hash) VALUES('admin','المدير',?,?)",
              (username, pw_hash(password)), fetch="none")

# ---------------------------------------------------------------- منطق المنصة
def authenticate(login, password):
    user = query("SELECT * FROM users WHERE login=?", (login.strip(),), fetch="one")
    return user if user and pw_check(password, user["password_hash"]) else None

def create_teacher(name, mobile, pin, subject, association):
    name, mobile = name.strip(), mobile.strip()
    if not name or not mobile or not pin:
        raise ValueError("املأ كل الحقول المطلوبة: الاسم ورقم الجوال والرقم السري")
    if len(pin) < 4:
        raise ValueError("الرقم السري يجب أن يكون ٤ أرقام على الأقل")
    if query("SELECT id FROM users WHERE login=?", (mobile,), fetch="one"):
        raise ValueError("رقم الجوال مسجل من قبل، جرّب رقمًا آخر")
    return query("INSERT INTO users(role,name,login,password_hash,mobile,subject,association) "
                 "VALUES('teacher',?,?,?,?,?,?) RETURNING id",
                 (name, mobile, pw_hash(pin), mobile, subject.strip(), association), fetch="id")

def create_class(name, teacher_id, association):
    if not name.strip():
        raise ValueError("اكتب اسم الفصل")
    alphabet = string.ascii_uppercase + string.digits
    for _ in range(20):
        code = "".join(py_secrets.choice(alphabet) for _ in range(8))
        if not query("SELECT id FROM classes WHERE invite_code=?", (code,), fetch="one"):
            break
    return query("INSERT INTO classes(name,teacher_id,invite_code,association) VALUES(?,?,?,?) RETURNING id",
                 (name.strip(), teacher_id, code, association), fetch="id")

def class_by_invite(code):
    return query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id "
                 "WHERE c.invite_code=?", ((code or "").strip().upper(),), fetch="one")

def register_student(code, name, mobile, nationality):
    """يرجع (student, pin_or_None, class_row). pin=None يعني طالب موجود أصلًا."""
    cls = class_by_invite(code)
    if not cls:
        raise ValueError("رابط الدعوة غير صحيح")
    name, mobile, nationality = name.strip(), mobile.strip(), nationality.strip()
    if not name or not mobile or not nationality:
        raise ValueError("املأ الاسم ورقم الجوال والجنسية")
    existing = query("SELECT * FROM users WHERE login=?", (mobile,), fetch="one")
    if existing:
        if existing["role"] != "student":
            raise ValueError("رقم الجوال مسجل لحساب آخر")
        student, pin = existing, None
    else:
        pin = "".join(py_secrets.choice(string.digits) for _ in range(6))
        sid = query("INSERT INTO users(role,name,login,password_hash,mobile,nationality) "
                    "VALUES('student',?,?,?,?,?) RETURNING id",
                    (name, mobile, pw_hash(pin), mobile, nationality), fetch="id")
        student = query("SELECT * FROM users WHERE id=?", (sid,), fetch="one")
    if IS_POSTGRES:
        query("INSERT INTO enrollments(student_id,class_id) VALUES(?,?) ON CONFLICT DO NOTHING",
              (student["id"], cls["id"]), fetch="none")
    else:
        query("INSERT OR IGNORE INTO enrollments(student_id,class_id) VALUES(?,?)",
              (student["id"], cls["id"]), fetch="none")
    return student, pin, cls

def create_item(class_id, kind, title, body="", url="", extra="", due=""):
    if not title.strip():
        raise ValueError("اكتب العنوان")
    return query("INSERT INTO items(class_id,kind,title,body,url,extra,due) VALUES(?,?,?,?,?,?,?) RETURNING id",
                 (class_id, kind, title.strip(), body, url, extra, due), fetch="id")

def submit_answer(item_id, student_id, answer, score=None):
    return query("INSERT INTO submissions(item_id,student_id,answer,score) VALUES(?,?,?,?) RETURNING id",
                 (item_id, student_id, answer, score), fetch="id")

def grade_quiz(item, chosen_index):
    """extra بصيغة: خيار١|خيار٢|...#رقم_الصحيحة_يبدأ_من_١"""
    options, _, correct = (item.get("extra") or "").partition("#")
    opts = [o for o in options.split("|") if o.strip()]
    try:
        correct_idx = int(correct) - 1
    except ValueError:
        correct_idx = -1
    ok = chosen_index == correct_idx
    return opts, ok, ("1/1" if ok else "0/1")

def mark_attendance(item_id, student_id):
    if IS_POSTGRES:
        query("INSERT INTO attendance(item_id,student_id) VALUES(?,?) ON CONFLICT DO NOTHING",
              (item_id, student_id), fetch="none")
    else:
        query("INSERT OR IGNORE INTO attendance(item_id,student_id) VALUES(?,?)",
              (item_id, student_id), fetch="none")

def visible_classes(user):
    if user["role"] == "admin":
        return query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id ORDER BY c.id DESC")
    if user["role"] == "teacher":
        return query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id "
                     "WHERE c.teacher_id=? ORDER BY c.id DESC", (user["id"],))
    return query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id "
                 "JOIN enrollments e ON e.class_id=c.id WHERE e.student_id=? ORDER BY c.id DESC", (user["id"],))

# ---------------------------------------------------------------- الواجهة
def t():
    return LANGS[st.session_state.get("lang", "ar")]

def go(view, **kw):
    st.session_state.view = view
    for k, v in kw.items():
        st.session_state[k] = v
    st.rerun()

def back_button(target="home"):
    if st.button("⬅ " + t()["back"], key=f"back_{target}_{st.session_state.get('view')}"):
        go(target)

def landing():
    x = t()
    st.title("🎓 " + x["platform"])
    st.subheader(x["assoc"])
    st.write(x["features"])
    st.write("👨‍💼 " + x["admin"] + "  •  👩‍🏫 " + x["teacher"] + "  •  🧑‍🎓 " + x["student"])
    c1, c2 = st.columns(2)
    if c1.button("🔐 " + x["login"], use_container_width=True, type="primary"):
        go("login")
    if c2.button("📝 " + x["register"], use_container_width=True):
        go("register")
    st.divider()
    st.subheader("🔬 " + x["interactive"])
    st.write("ما أكبر كوكب في النظام الشمسي؟" if st.session_state.lang == "ar"
             else "What is the largest planet in the Solar System?")
    choice = st.radio("", ["الأرض", "المشتري", "المريخ", "الزهرة"], key="science_q")
    if st.button(x["submit"], key="science_submit"):
        st.success("أحسنت! إجابة صحيحة ✅" if choice == "المشتري" else "إجابة غير صحيحة، حاول مرة أخرى")

def login_view():
    x = t(); back_button("home")
    st.header("🔐 " + x["login"])
    with st.form("login_form"):
        login = st.text_input(x["username"])
        password = st.text_input(x["password"], type="password")
        if st.form_submit_button(x["login"], type="primary"):
            user = authenticate(login, password)
            if user:
                st.session_state.user = user
                go("dashboard")
            st.error("بيانات الدخول غير صحيحة")

def register_view():
    x = t(); back_button("home")
    st.header("📝 " + x["register"])
    code = st.text_input("كود الدعوة / Invite code",
                         value=st.session_state.get("invite_code", ""))
    cls = class_by_invite(code) if code.strip() else None
    if code.strip() and not cls:
        st.error("رابط الدعوة غير صحيح")
    if cls:
        st.success(f"🏫 {cls['name']} — {x['with_teacher']}: {cls['teacher_name']}")
        with st.form("register_form"):
            name = st.text_input(x["name"])
            mobile = st.text_input(x["mobile"])
            nationality = st.text_input(x["nationality"])
            if st.form_submit_button(x["join"], type="primary"):
                try:
                    student, pin, _ = register_student(code, name, mobile, nationality)
                    if pin:
                        st.success(f"تم الانضمام إلى فصل {cls['name']} ✅ رقمك السري للدخول: {pin} — احفظه، ستدخل به مع رقم جوالك")
                    else:
                        st.success(f"تمت إضافتك إلى فصل {cls['name']} ✅ سجل دخولك برقم جوالك ورقمك السري السابق")
                except ValueError as e:
                    st.error(str(e))

def dashboard():
    x, user = t(), st.session_state.user
    st.header(f"{x['welcome']}، {user['name']} ({x[user['role']]})")
    classes = visible_classes(user)
    st.subheader("🏫 " + x["classes"])
    if not classes:
        st.info("لا توجد فصول بعد")
    for cls in classes:
        c1, c2 = st.columns([4, 1])
        c1.write(f"**{cls['name']}** — {x['with_teacher']}: {cls['teacher_name']}")
        if c2.button(x["classes"], key=f"open_class_{cls['id']}"):
            go("class", class_id=cls["id"])
    if user["role"] in ("admin", "teacher"):
        st.divider(); st.subheader("➕ " + x["create_class"])
        teachers = query("SELECT id,name FROM users WHERE role='teacher' ORDER BY name")
        with st.form("create_class_form"):
            name = st.text_input(x["class_name"])
            assoc = st.selectbox(x["association"], [x["both"], "جمعية التعلم الإلكتروني",
                                                     "جمعية الدعوة والتعليم للغات الأفريقية"])
            teacher_id = user["id"]
            if user["role"] == "admin":
                if teachers:
                    picked = st.selectbox(x["teacher"], teachers, format_func=lambda r: r["name"])
                    teacher_id = picked["id"]
                else:
                    st.warning("أنشئ معلمًا أولًا")
            if st.form_submit_button(x["create"], type="primary"):
                try:
                    if user["role"] == "admin" and not teachers:
                        raise ValueError("أنشئ معلمًا أولًا")
                    create_class(name, teacher_id, assoc)
                    st.success("تم إنشاء الفصل ✅"); st.rerun()
                except ValueError as e:
                    st.error(str(e))
    if user["role"] == "admin":
        st.divider(); st.subheader("👩‍🏫 " + x["create_teacher"])
        with st.form("create_teacher_form"):
            name = st.text_input(x["name"], key="ct_name")
            mobile = st.text_input(x["mobile"], key="ct_mobile")
            pin = st.text_input(x["password"], type="password", key="ct_pin")
            subject = st.text_input(x["subject"], key="ct_subject")
            assoc = st.selectbox(x["association"], [x["both"], "جمعية التعلم الإلكتروني",
                                                     "جمعية الدعوة والتعليم للغات الأفريقية"], key="ct_assoc")
            if st.form_submit_button(x["create_teacher"], type="primary"):
                try:
                    create_teacher(name, mobile, pin, subject, assoc)
                    st.success("تم إنشاء المعلم ✅"); st.rerun()
                except Exception as e:
                    st.error(str(e))
        st.subheader(x["teachers"])
        for row in query("SELECT name,mobile,subject,association FROM users WHERE role='teacher' ORDER BY name"):
            st.write(f"- {row['name']} — {row['subject'] or ''} — {row['association'] or ''}")
    st.divider(); st.subheader("⚙️ " + x["settings"])
    with st.form("change_pass_form"):
        new_pass = st.text_input("كلمة المرور الجديدة", type="password")
        if st.form_submit_button("تغيير كلمة المرور"):
            if len(new_pass) < 4:
                st.error("كلمة المرور يجب أن تكون ٤ أحرف على الأقل")
            else:
                query("UPDATE users SET password_hash=? WHERE id=?", (pw_hash(new_pass), user["id"]), fetch="none")
                st.success("تم تغيير كلمة المرور ✅")

KIND_LABELS = {"assignment": "assignments", "quiz": "quizzes", "live": "live",
               "video": "videos", "interactive": "interactive"}

def class_view():
    x, user = t(), st.session_state.user
    back_button("dashboard")
    cls = query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id WHERE c.id=?",
                (st.session_state.class_id,), fetch="one")
    if not cls:
        st.error("الفصل غير موجود"); return
    st.header("🏫 " + cls["name"])
    st.write(f"{x['with_teacher']}: {cls['teacher_name']}")
    if user["role"] in ("admin", "teacher"):
        st.info(f"{x['invite']}: أضف في نهاية رابط المنصة `?invite={cls['invite_code']}` "
                f"وأرسله لطلابك. يسجل الطالب بالاسم ورقم الجوال والجنسية فقط وينضم تلقائيًا.")
        st.code(f"?invite={cls['invite_code']}")
        students = query("SELECT u.name,u.mobile,u.nationality FROM enrollments e JOIN users u ON u.id=e.student_id "
                         "WHERE e.class_id=? ORDER BY u.name", (cls["id"],))
        with st.expander(f"🧑‍🎓 {x['students']} ({len(students)})"):
            for s in students:
                st.write(f"- {s['name']} — {s['nationality'] or ''}")
    tabs = st.tabs([x[KIND_LABELS[k]] for k in KIND_LABELS])
    for tab, kind in zip(tabs, KIND_LABELS):
        with tab:
            items = query("SELECT * FROM items WHERE class_id=? AND kind=? ORDER BY id DESC", (cls["id"], kind))
            if not items:
                st.info("لا يوجد شيء بعد")
            for item in items:
                item_card(item, kind, user)
            if user["role"] in ("admin", "teacher"):
                with st.expander("➕ " + x["create"] + " — " + x[KIND_LABELS[kind]]):
                    with st.form(f"create_{kind}_{cls['id']}"):
                        title = st.text_input(x["title"])
                        body = st.text_area(x["desc"])
                        url = st.text_input("رابط زوم / فيديو") if kind in ("live", "video") else ""
                        extra = ""
                        if kind == "quiz":
                            options = st.text_input("الخيارات (افصل بينها بعلامة |)")
                            correct = st.number_input("رقم الإجابة الصحيحة (يبدأ من ١)", min_value=1, step=1)
                            extra = f"{options}#{int(correct)}"
                        if kind == "interactive":
                            extra = st.text_input("ظهر البطاقة / الإجابة")
                        due = st.text_input(x["due"]) if kind in ("assignment", "quiz", "live") else ""
                        if st.form_submit_button(x["create"], type="primary"):
                            try:
                                create_item(cls["id"], kind, title, body, url, extra, due)
                                st.success("تم الإنشاء ✅"); st.rerun()
                            except ValueError as e:
                                st.error(str(e))
    if user["role"] in ("admin", "teacher"):
        st.divider(); st.subheader("📊 " + x["grades"])
        rows = query("SELECT s.*, i.title, u.name AS student_name FROM submissions s "
                     "JOIN items i ON i.id=s.item_id JOIN users u ON u.id=s.student_id "
                     "WHERE i.class_id=? ORDER BY s.id DESC", (cls["id"],))
        if not rows:
            st.info("لا توجد تسليمات بعد")
        for r in rows:
            st.write(f"**{r['student_name']}** — {r['title']}: {r['answer'] or ''} "
                     f"({x['score']}: {r['score'] or '—'})")
            with st.form(f"grade_{r['id']}"):
                score = st.text_input(x["score"], value=r["score"] or "", key=f"score_{r['id']}")
                feedback = st.text_input("ملاحظة", value=r["feedback"] or "", key=f"fb_{r['id']}")
                if st.form_submit_button("حفظ الدرجة"):
                    query("UPDATE submissions SET score=?, feedback=? WHERE id=?",
                          (score, feedback, r["id"]), fetch="none")
                    st.success("تم الحفظ ✅"); st.rerun()

def item_card(item, kind, user):
    x = t()
    st.markdown(f"### {item['title']}")
    if item.get("body"):
        st.write(item["body"])
    if item.get("due"):
        st.caption(f"{x['due']}: {item['due']}")
    if kind == "video" and item.get("url"):
        try:
            st.video(item["url"])
        except Exception:
            st.link_button("▶ " + x["videos"], item["url"])
    if kind == "live" and item.get("url"):
        st.link_button("🎥 دخول حصة الزوم", item["url"])
        if user["role"] == "student" and st.button("تسجيل الحضور", key=f"att_{item['id']}"):
            mark_attendance(item["id"], user["id"]); st.success("تم تسجيل حضورك ✅")
    if kind == "interactive" and item.get("extra"):
        if st.button("إظهار الإجابة", key=f"reveal_{item['id']}"):
            st.success(item["extra"])
    if user["role"] == "student" and kind == "assignment":
        with st.form(f"submit_{item['id']}"):
            answer = st.text_area(x["answer"])
            if st.form_submit_button(x["submit"], type="primary"):
                submit_answer(item["id"], user["id"], answer)
                st.success("تم التسليم بنجاح ✅")
    if user["role"] == "student" and kind == "quiz":
        opts, _, _ = grade_quiz(item, -1)
        if opts:
            with st.form(f"quiz_{item['id']}"):
                chosen = st.radio(x["answer"], opts)
                if st.form_submit_button(x["submit"], type="primary"):
                    _, ok, score = grade_quiz(item, opts.index(chosen))
                    submit_answer(item["id"], user["id"], chosen, score)
                    st.success(f"أحسنت! إجابة صحيحة ✅ ({score})") if ok else st.error(f"إجابة غير صحيحة ({score})")
    st.divider()

def main():
    st.set_page_config(page_title="منصة التعلم والدعوة", page_icon="🎓", layout="wide")
    st.session_state.setdefault("lang", "ar")
    st.session_state.setdefault("view", "home")
    st.session_state.setdefault("user", None)
    invite = st.query_params.get("invite", "")
    if invite and not st.session_state.user:
        st.session_state.invite_code = invite
        if st.session_state.view == "home":
            st.session_state.view = "register"
    try:
        init_db()
    except Exception:
        st.error("تعذر الاتصال بقاعدة البيانات. تأكد من DATABASE_URL في Streamlit Secrets ومن تشغيل schema.sql في Supabase.")
        st.stop()
    if not IS_POSTGRES:
        st.warning("وضع التجربة المحلية (SQLite) — للنشر الدائم ضع DATABASE_URL الخاص بـ Supabase في Secrets.")
    with st.sidebar:
        st.title("🎓 " + t()["platform"])
        lang = st.selectbox("🌐", list(LANGS), index=list(LANGS).index(st.session_state.lang),
                            format_func=lambda k: LANGS[k]["name"])
        if lang != st.session_state.lang:
            st.session_state.lang = lang; st.rerun()
        if st.button("🏠 " + t()["home"], use_container_width=True):
            go("dashboard" if st.session_state.user else "home")
        if st.session_state.user:
            st.write(f"{st.session_state.user['name']} ({t()[st.session_state.user['role']]})")
            if st.button("🚪 " + t()["logout"], use_container_width=True):
                st.session_state.user = None; go("home")
    view = st.session_state.view
    if st.session_state.user and view in ("home", "login", "register"):
        view = "dashboard"
    if not st.session_state.user and view in ("dashboard", "class"):
        view = "login"
    {"home": landing, "login": login_view, "register": register_view,
     "dashboard": dashboard, "class": class_view}.get(view, landing)()

if __name__ == "__main__":
    main()
