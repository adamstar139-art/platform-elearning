-- منصة التعلم والدعوة — مخطط قاعدة بيانات Supabase (PostgreSQL)
-- شغّله مرة واحدة في Supabase: SQL Editor ← New query ← الصق هذا الملف ← Run
-- آمن لإعادة التشغيل (IF NOT EXISTS).

create table if not exists public.users (
  id bigint generated always as identity primary key,
  role text not null check (role in ('admin','teacher','student')),
  name text not null,
  login text not null unique,
  password_hash text not null,
  mobile text,
  nationality text,
  subject text,
  association text,
  created_at timestamptz not null default now()
);

create table if not exists public.classes (
  id bigint generated always as identity primary key,
  name text not null,
  teacher_id bigint not null references public.users(id) on delete cascade,
  invite_code text not null unique,
  association text,
  created_at timestamptz not null default now()
);

create table if not exists public.enrollments (
  student_id bigint not null references public.users(id) on delete cascade,
  class_id bigint not null references public.classes(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (student_id, class_id)
);

create table if not exists public.items (
  id bigint generated always as identity primary key,
  class_id bigint not null references public.classes(id) on delete cascade,
  kind text not null check (kind in ('assignment','quiz','live','video','interactive')),
  title text not null,
  body text,
  url text,
  extra text,
  due text,
  created_at timestamptz not null default now()
);

create table if not exists public.submissions (
  id bigint generated always as identity primary key,
  item_id bigint not null references public.items(id) on delete cascade,
  student_id bigint not null references public.users(id) on delete cascade,
  answer text,
  score text,
  feedback text,
  created_at timestamptz not null default now()
);

create table if not exists public.attendance (
  id bigint generated always as identity primary key,
  item_id bigint not null references public.items(id) on delete cascade,
  student_id bigint not null references public.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  unique (item_id, student_id)
);

create index if not exists idx_classes_teacher on public.classes(teacher_id);
create index if not exists idx_items_class on public.items(class_id, kind);
create index if not exists idx_submissions_item on public.submissions(item_id);
create index if not exists idx_enrollments_class on public.enrollments(class_id);

-- حماية: لا وصول عام عبر anon/authenticated؛ التطبيق يتصل مباشرة بسر الاتصال فقط.
alter table public.users enable row level security;
alter table public.classes enable row level security;
alter table public.enrollments enable row level security;
alter table public.items enable row level security;
alter table public.submissions enable row level security;
alter table public.attendance enable row level security;
