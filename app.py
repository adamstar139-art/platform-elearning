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
    "ar": {"lang_name": "العربية", "platform": "منصة التعلم والدعوة",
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
           "report": "تقرير الطالب", "teacher_report": "تقرير المعلمين", "done": "المنجز",
           "total": "الإجمالي", "avg_score": "متوسط الدرجات", "lessons": "الدروس والمحتوى",
           "attendance": "الحضور", "features": "حسابات مدير ومعلم وطالب، فصول، واجبات، اختبارات مصححة تلقائيًا، حصص زوم، دروس فيديو وأنشطة تفاعلية."},
    "en": {"lang_name": "English", "platform": "Learning & Da'wah Platform",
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
           "report": "Student report", "teacher_report": "Teacher report", "done": "Completed",
           "total": "Total", "avg_score": "Average score", "lessons": "Lessons & content",
           "attendance": "Attendance",
           "features": "Admin, teacher and student accounts, classes, assignments, auto-graded quizzes, Zoom classes, video lessons and interactive activities."},
    "fr": {"lang_name": "Français", "platform": "Plateforme d'Apprentissage et de Da'wah",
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
           "report": "Rapport de l'étudiant", "teacher_report": "Rapport des enseignants", "done": "Terminé",
           "total": "Total", "avg_score": "Note moyenne", "lessons": "Leçons et contenu",
           "attendance": "Présence",
           "features": "Comptes administrateur, enseignant et étudiant, classes, devoirs, quiz corrigés automatiquement, cours Zoom, vidéos et activités interactives."},
    "pt": {"lang_name": "Português", "platform": "Plataforma de Aprendizagem e Da'wah",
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
           "report": "Relatório do aluno", "teacher_report": "Relatório dos professores", "done": "Concluído",
           "total": "Total", "avg_score": "Nota média", "lessons": "Aulas e conteúdo",
           "attendance": "Presença",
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

_POOL=None
def _pool():
    global _POOL
    if _POOL is None and IS_POSTGRES:
        try:
            from psycopg_pool import ConnectionPool
            from psycopg.rows import dict_row
            _POOL=ConnectionPool(DATABASE_URL, min_size=1, max_size=10, timeout=10,
                                 kwargs={"row_factory":dict_row,"autocommit":True,"connect_timeout":10})
        except Exception:
            _POOL=False
    return _POOL or None

def _clear_cache():
    try: cached_query.clear()
    except Exception: pass

def query(sql, params=(), fetch="all"):
    """SQL بعلامات ? — تُحوَّل إلى %s في PostgreSQL. fetch: all|one|none|id"""
    if IS_POSTGRES:
        sql = sql.replace("?", "%s")
    pool=_pool()
    conn = pool.getconn() if pool else _connect()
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
        if fetch=="none" or sql.lstrip().upper().startswith(("INSERT","UPDATE","DELETE")):
            _clear_cache()
        return result
    finally:
        if pool: pool.putconn(conn)
        else: conn.close()

def _cached_query_impl(sql, params=()):
    return query(sql, tuple(params), fetch="all")
try:
    cached_query = st.cache_data(ttl=30, show_spinner=False)(_cached_query_impl)
except Exception:
    cached_query = _cached_query_impl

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
    "CREATE INDEX IF NOT EXISTS idx_enrollments_student ON enrollments(student_id)",
    "CREATE INDEX IF NOT EXISTS idx_submissions_student ON submissions(student_id)",
    "CREATE INDEX IF NOT EXISTS idx_attendance_student ON attendance(student_id)",
    "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
    "CREATE INDEX IF NOT EXISTS idx_items_created ON items(class_id, created_at DESC)",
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

_INIT_DONE=False
def init_db():
    global _INIT_DONE
    if _INIT_DONE: return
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
    _INIT_DONE=True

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

def visible_classes(user, limit=100):
    if user["role"] == "admin":
        return cached_query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id ORDER BY c.id DESC LIMIT ?", (limit,))
    if user["role"] == "teacher":
        return cached_query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id "
                     "WHERE c.teacher_id=? ORDER BY c.id DESC LIMIT ?", (user["id"], limit))
    return cached_query("SELECT c.*, u.name AS teacher_name FROM classes c JOIN users u ON u.id=c.teacher_id "
                 "JOIN enrollments e ON e.class_id=c.id WHERE e.student_id=? ORDER BY c.id DESC LIMIT ?", (user["id"], limit))



def _score_pct(score):
    try:
        txt=str(score or "").strip()
        if "/" in txt:
            a,b=txt.split("/",1); return round(100*float(a)/float(b),1) if float(b) else None
        return float(txt) if txt else None
    except Exception:
        return None

def student_report(student_id):
    rows=cached_query(
      "SELECT i.kind, COUNT(DISTINCT i.id) AS total, COUNT(DISTINCT s.item_id) AS done "
      "FROM items i JOIN enrollments e ON e.class_id=i.class_id AND e.student_id=? "
      "LEFT JOIN submissions s ON s.item_id=i.id AND s.student_id=? GROUP BY i.kind",
      (student_id, student_id))
    by_kind={r["kind"]:{"total":int(r["total"] or 0),"done":int(r["done"] or 0)} for r in rows}
    subs=cached_query("SELECT i.title,i.kind,s.score,s.created_at FROM submissions s JOIN items i ON i.id=s.item_id "
                      "WHERE s.student_id=? ORDER BY s.id DESC LIMIT 100",(student_id,))
    pcts=[p for p in (_score_pct(r.get("score")) for r in subs) if p is not None]
    att=cached_query("SELECT COUNT(*) AS n FROM attendance WHERE student_id=?",(student_id,))
    return {"by_kind":by_kind,
            "assignments_total":by_kind.get("assignment",{}).get("total",0),
            "assignments_done":by_kind.get("assignment",{}).get("done",0),
            "quizzes_total":by_kind.get("quiz",{}).get("total",0),
            "quizzes_done":by_kind.get("quiz",{}).get("done",0),
            "avg_score":round(sum(pcts)/len(pcts),1) if pcts else None,
            "attendance":int(att[0]["n"]) if att else 0,
            "recent":[{"title":r["title"],"kind":r["kind"],"score":r.get("score"),"pct":_score_pct(r.get("score"))} for r in subs]}

def teacher_report(limit=100):
    rows=cached_query(
      "SELECT u.id,u.name,u.subject, COUNT(DISTINCT c.id) AS classes, "
      "COUNT(DISTINCT e.student_id) AS students, COUNT(DISTINCT i.id) AS lessons, "
      "COUNT(DISTINCT CASE WHEN i.kind IN ('video','live') THEN i.id END) AS video_live, "
      "COUNT(DISTINCT s.id) AS submissions FROM users u "
      "LEFT JOIN classes c ON c.teacher_id=u.id LEFT JOIN enrollments e ON e.class_id=c.id "
      "LEFT JOIN items i ON i.class_id=c.id LEFT JOIN submissions s ON s.item_id=i.id "
      "WHERE u.role='teacher' GROUP BY u.id,u.name,u.subject ORDER BY lessons DESC, students DESC LIMIT ?",(limit,))
    return [{**r,"classes":int(r["classes"] or 0),"students":int(r["students"] or 0),
             "lessons":int(r["lessons"] or 0),"video_live":int(r["video_live"] or 0),
             "submissions":int(r["submissions"] or 0)} for r in rows]

# ---------------------------------------------------------------- محتوى الموقع
SITE = {
 "ar": {"about":"عن المنصة","features_t":"مميزات المنصة","how":"كيف تبدأ؟","doors":"بوابات الدخول",
  "hero":"منصة تعليمية متكاملة لخدمة طلاب العلم حول العالم",
  "hero_sub":"فصول افتراضية، واجبات واختبارات، دروس فيديو وأنشطة تفاعلية، بأربع لغات ومن أي جهاز.",
  "start":"ابدأ التعلم الآن","assoc1":"جمعية التعلم الإلكتروني","assoc2":"جمعية الدعوة والتعليم للغات الأفريقية",
  "assoc1_d":"إنتاج المحتوى التعليمي الرقمي وتيسير الوصول إلى تعليم نوعي للجميع.",
  "assoc2_d":"تعليم العلوم الشرعية واللغة العربية للناطقين باللغات الأفريقية وغيرها.",
  "feats":[("🏫","فصول افتراضية","فصول منظمة لكل معلم وطلابه مع رابط دعوة سهل."),
           ("📝","واجبات واختبارات","تسليم الواجبات واختبارات مصححة تلقائيًا مع الدرجات."),
           ("🎥","حصص مباشرة","دخول حصص الزوم وتسجيل الحضور من داخل المنصة."),
           ("▶️","دروس فيديو","دروس مرئية يشاهدها الطالب في أي وقت ومن أي جهاز."),
           ("🧩","أنشطة تفاعلية","بطاقات وأنشطة تفاعلية تثبت المعلومة بطريقة ممتعة."),
           ("🌐","أربع لغات","العربية والإنجليزية والفرنسية والبرتغالية لخدمة طلاب أفريقيا والعالم.")],
  "steps":[("١","سجل حسابك","الطالب يسجل من رابط دعوة معلمه بالاسم والجوال والجنسية فقط."),
           ("٢","ادخل فصلك","ينضم الطالب تلقائيًا إلى فصل معلمه ويظهر له كل المحتوى."),
           ("٣","تعلم وتابع","احضر الحصص، شاهد الدروس، سلم الواجبات وتابع درجاتك.")],
  "door_student":"بوابة الطالب","door_teacher":"بوابة المعلم","door_admin":"بوابة المدير",
  "door_student_d":"دخول الطالب إلى فصوله وواجباته واختباراته ودروسه.",
  "door_teacher_d":"إدارة الفصول والواجبات والاختبارات والحصص والدرجات.",
  "door_admin_d":"إدارة المعلمين والفصول والإشراف الكامل على المنصة.",
  "footer":"منصة التعلم والدعوة — جمعية التعلم الإلكتروني وجمعية الدعوة والتعليم للغات الأفريقية",
  "role_login":"تسجيل دخول","new_student":"طالب جديد؟ سجل من رابط دعوة معلمك"},
 "en": {"about":"About","features_t":"Platform features","how":"How to start?","doors":"Login portals",
  "hero":"A complete learning platform serving students of knowledge worldwide",
  "hero_sub":"Virtual classes, assignments and quizzes, video lessons and interactive activities, in four languages on any device.",
  "start":"Start learning now","assoc1":"E-Learning Association","assoc2":"Da'wah and Education for African Languages Association",
  "assoc1_d":"Producing digital learning content and making quality education accessible to all.",
  "assoc2_d":"Teaching Islamic sciences and Arabic to speakers of African and other languages.",
  "feats":[("🏫","Virtual classes","Organised classes for every teacher and students with an easy invite link."),
           ("📝","Assignments & quizzes","Submit assignments and auto-graded quizzes with scores."),
           ("🎥","Live classes","Join Zoom classes and record attendance inside the platform."),
           ("▶️","Video lessons","Video lessons students can watch anytime on any device."),
           ("🧩","Interactive activities","Flashcards and activities that make learning enjoyable."),
           ("🌐","Four languages","Arabic, English, French and Portuguese for students in Africa and worldwide.")],
  "steps":[("1","Register","Students register from their teacher's invite link with name, mobile and nationality only."),
           ("2","Join your class","Students join their teacher's class automatically and see all content."),
           ("3","Learn & follow","Attend classes, watch lessons, submit work and follow your grades.")],
  "door_student":"Student portal","door_teacher":"Teacher portal","door_admin":"Admin portal",
  "door_student_d":"Student access to classes, assignments, quizzes and lessons.",
  "door_teacher_d":"Manage classes, assignments, quizzes, live classes and grades.",
  "door_admin_d":"Manage teachers and classes and supervise the whole platform.",
  "footer":"Learning & Da'wah Platform — E-Learning Association & Da'wah and Education for African Languages Association",
  "role_login":"Log in as","new_student":"New student? Register from your teacher's invite link"},
 "fr": {"about":"À propos","features_t":"Fonctionnalités","how":"Comment commencer ?","doors":"Portails de connexion",
  "hero":"Une plateforme d'apprentissage complète au service des étudiants du monde entier",
  "hero_sub":"Classes virtuelles, devoirs et quiz, leçons vidéo et activités interactives, en quatre langues sur tout appareil.",
  "start":"Commencer maintenant","assoc1":"Association d'E-Learning","assoc2":"Association de Da'wah et d'Éducation pour les Langues Africaines",
  "assoc1_d":"Produire du contenu éducatif numérique et rendre une éducation de qualité accessible à tous.",
  "assoc2_d":"Enseigner les sciences islamiques et l'arabe aux locuteurs des langues africaines et autres.",
  "feats":[("🏫","Classes virtuelles","Des classes organisées pour chaque enseignant avec un lien d'invitation facile."),
           ("📝","Devoirs et quiz","Envoi des devoirs et quiz corrigés automatiquement avec notes."),
           ("🎥","Cours en direct","Rejoindre les cours Zoom et enregistrer la présence."),
           ("▶️","Leçons vidéo","Des vidéos à regarder à tout moment sur tout appareil."),
           ("🧩","Activités interactives","Cartes et activités qui rendent l'apprentissage agréable."),
           ("🌐","Quatre langues","Arabe, anglais, français et portugais pour l'Afrique et le monde.")],
  "steps":[("1","Inscrivez-vous","L'étudiant s'inscrit via le lien de son enseignant : nom, mobile, nationalité."),
           ("2","Rejoignez votre classe","L'étudiant rejoint automatiquement la classe de son enseignant."),
           ("3","Apprenez et suivez","Cours, leçons, devoirs et suivi des notes.")],
  "door_student":"Portail étudiant","door_teacher":"Portail enseignant","door_admin":"Portail administrateur",
  "door_student_d":"Accès étudiant aux classes, devoirs, quiz et leçons.",
  "door_teacher_d":"Gérer classes, devoirs, quiz, cours en direct et notes.",
  "door_admin_d":"Gérer enseignants et classes et superviser la plateforme.",
  "footer":"Plateforme d'Apprentissage et de Da'wah",
  "role_login":"Se connecter comme","new_student":"Nouvel étudiant ? Inscrivez-vous via le lien de votre enseignant"},
 "pt": {"about":"Sobre","features_t":"Recursos da plataforma","how":"Como começar?","doors":"Portais de acesso",
  "hero":"Uma plataforma completa de aprendizagem para estudantes em todo o mundo",
  "hero_sub":"Turmas virtuais, tarefas e testes, aulas em vídeo e atividades interativas, em quatro idiomas em qualquer dispositivo.",
  "start":"Começar agora","assoc1":"Associação de E-Learning","assoc2":"Associação de Da'wah e Educação para Línguas Africanas",
  "assoc1_d":"Produzir conteúdo educacional digital e tornar a educação de qualidade acessível a todos.",
  "assoc2_d":"Ensinar ciências islâmicas e árabe a falantes de línguas africanas e outras.",
  "feats":[("🏫","Turmas virtuais","Turmas organizadas para cada professor com link de convite fácil."),
           ("📝","Tarefas e testes","Envio de tarefas e testes corrigidos automaticamente com notas."),
           ("🎥","Aulas ao vivo","Entrar nas aulas Zoom e registrar presença."),
           ("▶️","Aulas em vídeo","Vídeos para assistir a qualquer hora em qualquer dispositivo."),
           ("🧩","Atividades interativas","Cartões e atividades que tornam a aprendizagem agradável."),
           ("🌐","Quatro idiomas","Árabe, inglês, francês e português para a África e o mundo.")],
  "steps":[("1","Registre-se","O aluno se registra pelo link do professor: nome, celular e nacionalidade."),
           ("2","Entre na sua turma","O aluno entra automaticamente na turma do seu professor."),
           ("3","Aprenda e acompanhe","Aulas, lições, tarefas e acompanhamento das notas.")],
  "door_student":"Portal do aluno","door_teacher":"Portal do professor","door_admin":"Portal do administrador",
  "door_student_d":"Acesso do aluno a turmas, tarefas, testes e aulas.",
  "door_teacher_d":"Gerenciar turmas, tarefas, testes, aulas ao vivo e notas.",
  "door_admin_d":"Gerenciar professores e turmas e supervisionar a plataforma.",
  "footer":"Plataforma de Aprendizagem e Da'wah",
  "role_login":"Entrar como","new_student":"Novo aluno? Registre-se pelo link do seu professor"},
}

def site():
    return SITE[st.session_state.get("lang", "ar")]

def inject_css():
    rtl = st.session_state.get("lang", "ar") == "ar"
    st.markdown(f"""<style>
    [data-testid="stSidebar"] {{display:none}}
    [data-testid="collapsedControl"] {{display:none}}
    .block-container {{padding-top:1rem; max-width:1200px; direction:{'rtl' if rtl else 'ltr'}}}
    .topbar {{background:linear-gradient(90deg,#0b5d4e,#0e7a63); color:#fff; border-radius:14px;
      padding:14px 20px; margin-bottom:10px; display:flex; align-items:center; gap:14px; flex-wrap:wrap}}
    .topbar .logo {{font-size:2.2rem; line-height:1}}
    .topbar .ptitle {{font-size:1.45rem; font-weight:800}}
    .topbar .psub {{font-size:.85rem; opacity:.92}}
    .hero {{background:linear-gradient(135deg,#0b5d4e,#12836a 55%,#c9a227); color:#fff;
      border-radius:20px; padding:44px 30px; text-align:center; margin:14px 0 22px}}
    .hero h1 {{font-size:2.3rem; margin:0 0 12px; color:#fff}}
    .hero p {{font-size:1.12rem; opacity:.96; max-width:820px; margin:0 auto}}
    .card {{background:#f4faf7; border:1px solid #d7e9e1; border-top:5px solid #0e7a63;
      border-radius:16px; padding:22px; height:100%; text-align:center}}
    .card .ic {{font-size:2.1rem}} .card h3 {{color:#0b5d4e; margin:8px 0}}
    .door {{background:#fff; border:2px solid #0e7a63; border-radius:18px; padding:26px 18px;
      text-align:center; height:100%}}
    .door .ic {{font-size:2.8rem}} .door h3 {{color:#0b5d4e}}
    .stepnum {{display:inline-block; background:#c9a227; color:#fff; width:44px; height:44px;
      border-radius:50%; font-size:1.3rem; font-weight:800; line-height:44px}}
    .section-title {{text-align:center; color:#0b5d4e; font-size:1.8rem; font-weight:800; margin:30px 0 16px}}
    .footer {{background:#0b5d4e; color:#fff; border-radius:14px; padding:20px; text-align:center; margin-top:34px}}
    div.stButton > button {{border-radius:12px; font-weight:700}}
    </style>""", unsafe_allow_html=True)

def topbar():
    x, w = t(), site()
    st.markdown(f'<div class="topbar"><div class="logo">🎓</div><div>'
                f'<div class="ptitle">{x["platform"]}</div><div class="psub">{x["assoc"]}</div></div></div>',
                unsafe_allow_html=True)
    cols = st.columns([1, 1, 1, 1, 1.4, 1.2])
    if cols[0].button("🏠 " + x["home"], use_container_width=True, key="nav_home"):
        go("dashboard" if st.session_state.user else "home")
    if cols[1].button(w["about"], use_container_width=True, key="nav_about"):
        go("home", section="about")
    if cols[2].button(w["features_t"], use_container_width=True, key="nav_features"):
        go("home", section="features")
    if cols[3].button(w["how"], use_container_width=True, key="nav_how"):
        go("home", section="how")
    lang = cols[4].selectbox("🌐", list(LANGS), index=list(LANGS).index(st.session_state.lang),
                             format_func=lambda k: LANGS[k]["lang_name"], key="lang_select_v2",
                             label_visibility="collapsed")
    if lang != st.session_state.lang:
        st.session_state.lang = lang; st.rerun()
    if st.session_state.user:
        if cols[5].button("🚪 " + x["logout"], use_container_width=True, key="nav_logout"):
            st.session_state.user = None; go("home")
    else:
        if cols[5].button("🔐 " + x["login"], use_container_width=True, type="primary", key="nav_login"):
            go("login")

def footer():
    st.markdown(f'<div class="footer">🎓 {site()["footer"]}</div>', unsafe_allow_html=True)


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
    x, w = t(), site()
    st.markdown(f'<div class="hero"><h1>{w["hero"]}</h1><p>{w["hero_sub"]}</p></div>',
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1, 1])
    if c1.button("🚀 " + w["start"], use_container_width=True, type="primary", key="hero_start"):
        go("login")
    if c2.button("📝 " + x["register"], use_container_width=True, key="hero_register"):
        go("register")
    if c3.button("🔐 " + x["login"], use_container_width=True, key="hero_login"):
        go("login")
    # عن الجمعيتين
    st.markdown(f'<div class="section-title">{w["about"]}</div>', unsafe_allow_html=True)
    a1, a2 = st.columns(2)
    a1.markdown(f'<div class="card"><div class="ic">💻</div><h3>{w["assoc1"]}</h3><p>{w["assoc1_d"]}</p></div>',
                unsafe_allow_html=True)
    a2.markdown(f'<div class="card"><div class="ic">🌍</div><h3>{w["assoc2"]}</h3><p>{w["assoc2_d"]}</p></div>',
                unsafe_allow_html=True)
    # المميزات
    st.markdown(f'<div class="section-title">{w["features_t"]}</div>', unsafe_allow_html=True)
    for row in (w["feats"][:3], w["feats"][3:]):
        cols = st.columns(3)
        for col, (icon, title, desc) in zip(cols, row):
            col.markdown(f'<div class="card"><div class="ic">{icon}</div><h3>{title}</h3><p>{desc}</p></div>',
                         unsafe_allow_html=True)
        st.write("")
    # كيف تبدأ
    st.markdown(f'<div class="section-title">{w["how"]}</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, (num, title, desc) in zip(cols, w["steps"]):
        col.markdown(f'<div class="card"><span class="stepnum">{num}</span><h3>{title}</h3><p>{desc}</p></div>',
                     unsafe_allow_html=True)
    # بوابات الدخول
    st.markdown(f'<div class="section-title">{w["doors"]}</div>', unsafe_allow_html=True)
    doors = [("🧑‍🎓", w["door_student"], w["door_student_d"], "student"),
             ("👩‍🏫", w["door_teacher"], w["door_teacher_d"], "teacher"),
             ("👨‍💼", w["door_admin"], w["door_admin_d"], "admin")]
    cols = st.columns(3)
    for col, (icon, title, desc, role) in zip(cols, doors):
        with col:
            st.markdown(f'<div class="door"><div class="ic">{icon}</div><h3>{title}</h3><p>{desc}</p></div>',
                        unsafe_allow_html=True)
            if st.button("🔐 " + x["login"], use_container_width=True, type="primary", key=f"door_{role}"):
                go("login", login_role=role)
    st.write("")
    if st.button("📝 " + w["new_student"], use_container_width=True, key="landing_register"):
        go("register")
    # نشاط تفاعلي تجريبي
    st.divider()
    st.subheader("🔬 " + x["interactive"])
    st.write("ما أكبر كوكب في النظام الشمسي؟" if st.session_state.lang == "ar"
             else "What is the largest planet in the Solar System?")
    choice = st.radio("", ["الأرض", "المشتري", "المريخ", "الزهرة"], key="science_q")
    if st.button(x["submit"], key="science_submit"):
        st.success("أحسنت! إجابة صحيحة ✅" if choice == "المشتري" else "إجابة غير صحيحة، حاول مرة أخرى")

def login_view():
    x = t(); back_button("home")
    role = st.session_state.get("login_role")
    title = site()["role_login"] + " " + x[role] if role in ("student", "teacher", "admin") else x["login"]
    st.header("🔐 " + title)
    with st.form("login_form"):
        login = st.text_input(x["username"])
        password = st.text_input(x["password"], type="password")
        if st.form_submit_button(x["login"], type="primary"):
            user = authenticate(login, password)
            if user:
                st.session_state.user = user
                go("dashboard")
            st.error("بيانات الدخول غير صحيحة")
    if st.button("📝 " + site()["new_student"], key="login_register"):
        go("register")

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


def show_student_report(student_id):
    x=t(); r=student_report(student_id)
    st.subheader("📊 "+x["report"])
    c=st.columns(4)
    c[0].metric(x["assignments"], f"{r['assignments_done']}/{r['assignments_total']}")
    c[1].metric(x["quizzes"], f"{r['quizzes_done']}/{r['quizzes_total']}")
    c[2].metric(x["avg_score"], f"{r['avg_score']}%" if r["avg_score"] is not None else "—")
    c[3].metric(x["attendance"], r["attendance"])
    chart={x[KIND_LABELS[k]]:[v["done"],v["total"]] for k,v in r["by_kind"].items() if k in KIND_LABELS}
    if chart:
        st.bar_chart(chart)
    pcts=[x_["pct"] for x_ in reversed(r["recent"]) if x_["pct"] is not None]
    if pcts:
        st.line_chart({x["score"]:pcts})
    for row in r["recent"][:20]:
        st.write(f"- {row['title']} — {x['score']}: {row['score'] or '—'}")

def show_teacher_report():
    x=t(); rows=teacher_report()
    st.subheader("📊 "+x["teacher_report"])
    if not rows:
        st.info("—"); return
    st.bar_chart({r["name"]:[r["lessons"],r["students"],r["classes"]] for r in rows})
    for r in rows:
        st.write(f"**{r['name']}** — {x['classes']}: {r['classes']} | {x['students']}: {r['students']} | "
                 f"{x['lessons']}: {r['lessons']} | 🎥 {r['video_live']} | {x['grades']}: {r['submissions']}")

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
    if user["role"] == "student":
        st.divider(); show_student_report(user["id"])
    if user["role"] == "admin":
        st.divider(); show_teacher_report()
    if user["role"] in ("admin", "teacher"):
        st.divider(); st.subheader("➕ " + x["create_class"])
        teachers = cached_query("SELECT id,name FROM users WHERE role='teacher' ORDER BY name LIMIT 200")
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
        for row in cached_query("SELECT name,mobile,subject,association FROM users WHERE role='teacher' ORDER BY name LIMIT 200"):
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
        students = cached_query("SELECT u.id,u.name,u.mobile,u.nationality FROM enrollments e JOIN users u ON u.id=e.student_id "
                         "WHERE e.class_id=? ORDER BY u.name LIMIT 300", (cls["id"],))
        with st.expander(f"🧑‍🎓 {x['students']} ({len(students)})"):
            for s in students:
                st.write(f"- {s['name']} — {s['nationality'] or ''}")
    tabs = st.tabs([x[KIND_LABELS[k]] for k in KIND_LABELS])
    for tab, kind in zip(tabs, KIND_LABELS):
        with tab:
            items = cached_query("SELECT * FROM items WHERE class_id=? AND kind=? ORDER BY id DESC LIMIT 50", (cls["id"], kind))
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
        st.divider()
        studs=cached_query("SELECT u.id,u.name FROM enrollments e JOIN users u ON u.id=e.student_id WHERE e.class_id=? ORDER BY u.name LIMIT 300",(cls["id"],))
        if studs:
            picked=st.selectbox(x["report"], studs, format_func=lambda r:r["name"], key=f"rep_student_{cls['id']}")
            show_student_report(picked["id"])
        st.subheader("📊 " + x["grades"])
        rows = cached_query("SELECT s.*, i.title, u.name AS student_name FROM submissions s "
                     "JOIN items i ON i.id=s.item_id JOIN users u ON u.id=s.student_id "
                     "WHERE i.class_id=? ORDER BY s.id DESC LIMIT 100", (cls["id"],))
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
    if st.session_state.lang not in LANGS:
        st.session_state.lang = "ar"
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
    inject_css()
    topbar()
    view = st.session_state.view
    if st.session_state.user and view in ("home", "login", "register"):
        view = "dashboard"
    if not st.session_state.user and view in ("dashboard", "class"):
        view = "login"
    {"home": landing, "login": login_view, "register": register_view,
     "dashboard": dashboard, "class": class_view}.get(view, landing)()
    footer()

if __name__ == "__main__":
    main()
