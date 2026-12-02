import os
import sqlite3
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "students.db")


def get_db_connection():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_code TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            major TEXT NOT NULL,
            level TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def get_host_info():
    hostname = os.uname().nodename if hasattr(os, "uname") else os.environ.get("COMPUTERNAME", "local-host")
    pod_ip = os.environ.get("POD_IP", "127.0.0.1")
    return hostname, pod_ip


BASE_STYLE = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Tajawal:wght@400;500;700&display=swap" rel="stylesheet">
<style>
    :root {
        --bg-white: #ffffff;
        --bg-light: #f8fafc;
        --bg-soft: #f1f5f9;
        --ink-dark: #0f172a;
        --ink-body: #334155;
        --ink-muted: #64748b;
        --brand-green: #15803d;
        --brand-green-dark: #166534;
        --brand-navy: #102a43;
        --brand-violet: #4f46e5;
        --brand-gold: #b48a1e;
        --line-light: #e2e8f0;
        --line-strong: #cbd5e1;
        --shadow-soft: 0 10px 30px rgba(15, 23, 42, 0.06);
        --shadow-card: 0 14px 32px rgba(15, 23, 42, 0.07);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
        margin: 0;
        font-family: 'Cairo', 'Tajawal', sans-serif;
        background-color: var(--bg-white);
        color: var(--ink-dark);
        line-height: 1.7;
        overflow-x: hidden;
    }
    a { color: inherit; text-decoration: none; }
    .container {
        width: 100%;
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 20px;
    }
    .text-gradient {
        background: linear-gradient(90deg, var(--brand-navy) 0%, var(--brand-green) 55%, var(--brand-gold) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .navbar {
        position: sticky;
        top: 0;
        z-index: 1000;
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(12px);
        border-bottom: 1px solid var(--line-light);
    }
    .nav-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 12px 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        flex-wrap: wrap;
    }
    .nav-logo {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .logo-badge {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        background: linear-gradient(135deg, var(--brand-green), var(--brand-navy));
        color: #fff;
        font-weight: 800;
        font-size: 1rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .logo-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: var(--ink-dark);
    }
    .logo-sub {
        font-size: 0.76rem;
        color: var(--ink-muted);
        display: block;
    }
    .nav-links {
        list-style: none;
        margin: 0;
        padding: 0;
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
    }
    .nav-link {
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 0.88rem;
        font-weight: 700;
        color: var(--ink-body);
        transition: all 0.2s ease;
    }
    .nav-link:hover, .nav-link.active {
        color: var(--brand-green);
        background: #f0fdf4;
    }
    .btn-gold {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 10px 20px;
        border-radius: 10px;
        border: 1px solid var(--brand-green);
        background: linear-gradient(135deg, var(--brand-green), var(--brand-green-dark));
        color: #ffffff;
        font-weight: 700;
        font-size: 0.92rem;
        cursor: pointer;
        box-shadow: 0 6px 16px rgba(21, 128, 61, 0.2);
        transition: all 0.22s ease;
    }
    .btn-gold:hover {
        filter: brightness(1.06);
        transform: translateY(-1px);
    }
    .btn-outline {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 10px 18px;
        border-radius: 10px;
        border: 1px solid var(--line-strong);
        background: var(--bg-white);
        color: var(--ink-dark);
        font-weight: 700;
        font-size: 0.9rem;
        cursor: pointer;
        transition: all 0.22s ease;
    }
    .btn-outline:hover {
        border-color: var(--brand-green);
        color: var(--brand-green);
        background: #f0fdf4;
    }
    .btn-primary {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 10px 18px;
        border-radius: 10px;
        border: 1px solid var(--brand-navy);
        background: var(--brand-navy);
        color: #ffffff;
        font-weight: 700;
        font-size: 0.9rem;
        cursor: pointer;
        transition: all 0.22s ease;
    }
    .btn-primary:hover { background: #1b3f63; }
    .btn-danger {
        padding: 7px 14px;
        border-radius: 8px;
        border: none;
        background: #dc2626;
        color: #fff;
        font-weight: 700;
        font-size: 0.84rem;
        cursor: pointer;
    }
    .btn-danger:hover { background: #b91c1c; }
    .nav-progress {
        height: 2px;
        width: 100%;
        background: linear-gradient(90deg, var(--brand-green), var(--brand-navy), var(--brand-gold));
        opacity: 0.7;
    }
    .hero {
        position: relative;
        min-height: 76vh;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 64px 20px 44px;
        overflow: hidden;
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        border-bottom: 1px solid var(--line-light);
    }
    .hero-bg { position: absolute; inset: 0; z-index: 0; }
    .hero-bg canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
    .hero-gradient-overlay {
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at 75% 35%, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.74) 100%);
        pointer-events: none;
    }
    .hero-content {
        position: relative;
        z-index: 2;
        max-width: 1120px;
        margin: 0 auto;
        width: 100%;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 7px 16px;
        border-radius: 999px;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        font-size: 0.85rem;
        font-weight: 700;
        color: var(--brand-green-dark);
        margin-bottom: 16px;
    }
    .badge-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--brand-green);
    }
    .hero-title {
        margin: 0 0 16px;
        font-weight: 800;
        line-height: 1.25;
        font-size: clamp(2rem, 4vw, 3.1rem);
        color: var(--ink-dark);
    }
    .hero-sub {
        font-size: clamp(1.1rem, 1.9vw, 1.5rem);
        color: var(--brand-navy);
        font-weight: 700;
        margin-bottom: 14px;
    }
    .hero-desc {
        max-width: 740px;
        color: var(--ink-body);
        font-size: 1rem;
        margin-bottom: 26px;
    }
    .hero-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 14px;
        align-items: center;
        margin-bottom: 26px;
    }
    .hero-portals {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
        gap: 16px;
        max-width: 860px;
    }
    .portal-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 15px 18px;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.96);
        border: 1px solid var(--line-light);
        box-shadow: var(--shadow-soft);
        transition: all 0.22s ease;
    }
    .portal-card:hover {
        border-color: var(--brand-green);
        transform: translateY(-2px);
    }
    .portal-label { font-weight: 800; font-size: 0.96rem; color: var(--ink-dark); display: block; }
    .portal-sub { font-size: 0.8rem; color: var(--ink-muted); }
    .marquee-strip {
        background: var(--brand-navy);
        color: #f8fafc;
        padding: 11px 0;
        overflow: hidden;
    }
    .marquee-track {
        display: flex;
        gap: 24px;
        width: max-content;
        white-space: nowrap;
        font-size: 0.88rem;
        font-weight: 700;
        animation: marqueeMove 28s linear infinite;
    }
    .marquee-track .sep { color: #4ade80; margin: 0 8px; }
    @keyframes marqueeMove {
        0% { transform: translateX(0); }
        100% { transform: translateX(50%); }
    }
    .section-block {
        padding: 68px 0;
        position: relative;
        overflow: hidden;
    }
    .section-block.light { background: var(--bg-light); border-top: 1px solid var(--line-light); border-bottom: 1px solid var(--line-light); }
    .section-block.white { background: var(--bg-white); }
    .pitch-bg-layer {
        position: absolute;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        background: radial-gradient(circle at 12% 18%, rgba(21, 128, 61, 0.07), transparent 42%),
                    radial-gradient(circle at 88% 82%, rgba(16, 42, 67, 0.07), transparent 45%),
                    var(--bg-light);
    }
    .section-block > .container { position: relative; z-index: 2; }
    .section-tag {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 999px;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: var(--brand-green-dark);
        font-size: 0.82rem;
        font-weight: 800;
        margin-bottom: 10px;
    }
    .section-title {
        margin: 0 0 8px;
        font-size: clamp(1.5rem, 2.7vw, 2.1rem);
        font-weight: 800;
        color: var(--ink-dark);
    }
    .section-subtitle {
        margin: 0 0 28px;
        color: var(--ink-body);
        font-size: 0.95rem;
    }
    .grid-cards {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
        gap: 20px;
    }
    .info-card {
        background: var(--bg-white);
        border: 1px solid var(--line-light);
        border-radius: 16px;
        padding: 22px;
        box-shadow: var(--shadow-card);
        transition: transform 0.22s ease, border-color 0.22s ease;
    }
    .info-card:hover { transform: translateY(-3px); border-color: var(--brand-green); }
    .info-card h3 { margin: 0 0 8px; font-size: 1.08rem; font-weight: 800; color: var(--brand-navy); }
    .info-card p { margin: 0; font-size: 0.9rem; color: var(--ink-body); }
    .steps-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 14px;
    }
    .step-box {
        background: var(--bg-white);
        border: 1px solid var(--line-light);
        border-top: 3px solid var(--brand-green);
        border-radius: 12px;
        padding: 16px;
        box-shadow: var(--shadow-soft);
    }
    .step-num { font-size: 0.8rem; font-weight: 800; color: var(--brand-green); margin-bottom: 4px; }
    .step-title { font-size: 0.95rem; font-weight: 800; color: var(--ink-dark); }
    /* Students Workspace */
    .meta-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        justify-content: space-between;
        align-items: center;
        background: var(--bg-light);
        border: 1px solid var(--line-light);
        border-radius: 14px;
        padding: 14px 18px;
        margin-bottom: 22px;
        font-size: 0.88rem;
    }
    .panel-box {
        background: var(--bg-white);
        border: 1px solid var(--line-light);
        border-radius: 16px;
        padding: 22px;
        box-shadow: var(--shadow-card);
        margin-bottom: 22px;
    }
    .panel-box h3 { margin: 0 0 14px; font-size: 1.1rem; font-weight: 800; color: var(--brand-navy); }
    .form-row {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 12px;
        align-items: center;
    }
    .search-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        align-items: center;
    }
    input[type="text"] {
        width: 100%;
        padding: 10px 13px;
        border-radius: 10px;
        border: 1px solid var(--line-strong);
        font-family: inherit;
        font-size: 0.9rem;
        color: var(--ink-dark);
        background: var(--bg-light);
    }
    .search-row input[type="text"] { flex: 1; min-width: 220px; width: auto; }
    input[type="text"]:focus {
        outline: none;
        border-color: var(--brand-green);
        background: #fff;
    }
    .alert-banner {
        padding: 12px 16px;
        border-radius: 10px;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: var(--brand-green-dark);
        font-weight: 700;
        font-size: 0.92rem;
        margin-bottom: 18px;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
        font-size: 0.9rem;
    }
    th, td {
        border: 1px solid var(--line-light);
        padding: 11px 13px;
        text-align: right;
    }
    th {
        background: var(--bg-soft);
        color: var(--brand-navy);
        font-weight: 800;
    }
    tr:nth-child(even) td { background: #fcfcfd; }
    footer {
        background: var(--bg-light);
        border-top: 1px solid var(--line-light);
        padding: 24px 20px;
        text-align: center;
        color: var(--ink-muted);
        font-size: 0.86rem;
    }
</style>
"""

CONSTELLATION_SCRIPT = """
<script>
(function() {
    const canvas = document.getElementById('hero-constellation');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let width = 0, height = 0, particles = [];

    function resize() {
        width = canvas.width = canvas.offsetWidth || window.innerWidth;
        height = canvas.height = canvas.offsetHeight || 520;
        const count = Math.min(48, Math.max(20, Math.floor((width * height) / 26000)));
        particles = Array.from({ length: count }, () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.45,
            vy: (Math.random() - 0.5) * 0.45,
            r: Math.random() * 2.2 + 1.5
        }));
    }

    function draw() {
        ctx.clearRect(0, 0, width, height);
        for (let i = 0; i < particles.length; i++) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            if (p.x < 0 || p.x > width) p.vx *= -1;
            if (p.y < 0 || p.y > height) p.vy *= -1;

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(21, 128, 61, 0.35)';
            ctx.fill();

            for (let j = i + 1; j < particles.length; j++) {
                const q = particles[j];
                const dx = p.x - q.x, dy = p.y - q.y;
                const dist = Math.hypot(dx, dy);
                if (dist < 120) {
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(q.x, q.y);
                    ctx.strokeStyle = `rgba(16, 42, 67, ${(1 - dist / 120) * 0.12})`;
                    ctx.lineWidth = 1;
                    ctx.stroke();
                }
            }
        }
        requestAnimationFrame(draw);
    }

    window.addEventListener('resize', resize);
    resize();
    draw();
})();
</script>
"""

INDEX_HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>نظام إدارة الطلاب – Docker و Kubernetes</title>
    """ + BASE_STYLE + """
</head>
<body>
    <nav class="navbar">
        <div class="nav-container">
            <a class="nav-logo" href="{{ url_for('index') }}">
                <div class="logo-badge">K8S</div>
                <div>
                    <span class="logo-title">نظام إدارة الطلاب السحابي</span>
                    <span class="logo-sub">Flask + SQLite + Docker + Kubernetes</span>
                </div>
            </a>
            <ul class="nav-links">
                <li><a class="nav-link active" href="{{ url_for('index') }}">الرئيسية</a></li>
                <li><a class="nav-link" href="#features">الوظائف</a></li>
                <li><a class="nav-link" href="#architecture">المعمارية</a></li>
                <li><a class="nav-link" href="#steps">خطوات التنفيذ</a></li>
            </ul>
            <div>
                <a class="btn-gold" href="{{ url_for('students_portal') }}">دخول إلى النظام</a>
            </div>
        </div>
        <div class="nav-progress"></div>
    </nav>

    <header class="hero">
        <div class="hero-bg">
            <canvas id="hero-constellation"></canvas>
            <div class="hero-gradient-overlay"></div>
        </div>
        <div class="hero-content">
            <div class="hero-badge">
                <span class="badge-dot"></span>
                <span>الحوسبة السحابية – مشروع عملي (1) | إشراف د. أمين مبارك الأمين</span>
            </div>
            <h1 class="hero-title">
                <span class="text-gradient">Student Management System</span>
            </h1>
            <div class="hero-sub">تطبيق ويب لإدارة الطلاب مدمج بقاعدة بيانات ومُغلّف بالحاويات ومُنسّق عبر Kubernetes</div>
            <p class="hero-desc">
                واجهة سحابية مبسطة لإدارة بيانات الطلاب (إضافة، عرض، بحث، وحذف) مصممة للعمل داخل حاويات Docker
                والتوسع والتعافي الذاتي عبر Kubernetes Pods وService.
            </p>
            <div class="hero-actions">
                <a class="btn-gold" href="{{ url_for('students_portal') }}">دخول إلى إدارة الطلاب</a>
                <a class="btn-outline" href="#architecture">استعراض المعمارية</a>
            </div>

            <div class="hero-portals">
                <a class="portal-card" href="{{ url_for('students_portal') }}#add-section">
                    <div>
                        <span class="portal-label">إضافة وعرض الطلاب</span>
                        <span class="portal-sub">تسجيل طالب جديد واستعراض السجلات</span>
                    </div>
                    <span class="btn-primary">فتح</span>
                </a>
                <a class="portal-card" href="{{ url_for('students_portal') }}#search-section">
                    <div>
                        <span class="portal-label">البحث والحذف</span>
                        <span class="portal-sub">بحث سريع وتحديث قاعدة البيانات</span>
                    </div>
                    <span class="btn-outline">انتقال</span>
                </a>
            </div>
        </div>
    </header>

    <div class="marquee-strip">
        <div class="marquee-track">
            <span>إضافة طالب</span><span class="sep">•</span>
            <span>عرض الطلاب</span><span class="sep">•</span>
            <span>البحث عن طالب</span><span class="sep">•</span>
            <span>حذف طالب</span><span class="sep">•</span>
            <span>Flask &amp; Database</span><span class="sep">•</span>
            <span>Docker Image &amp; Container</span><span class="sep">•</span>
            <span>Kubernetes Deployment &amp; Service</span><span class="sep">•</span>
            <span>Scaling &amp; Self-Healing</span><span class="sep">•</span>
            <span>إضافة طالب</span><span class="sep">•</span>
            <span>عرض الطلاب</span><span class="sep">•</span>
            <span>البحث عن طالب</span><span class="sep">•</span>
            <span>حذف طالب</span><span class="sep">•</span>
            <span>Flask &amp; Database</span><span class="sep">•</span>
            <span>Docker Image &amp; Container</span><span class="sep">•</span>
            <span>Kubernetes Deployment &amp; Service</span><span class="sep">•</span>
            <span>Scaling &amp; Self-Healing</span>
        </div>
    </div>

    <section id="features" class="section-block white">
        <div class="container">
            <span class="section-tag">الوظائف الأساسية</span>
            <h2 class="section-title">العمليات الأربع لنظام إدارة الطلاب</h2>
            <p class="section-subtitle">تشغيل مباشر على قاعدة بيانات مترابطة مع واجهة ويب واضحة وسهلة الاختبار.</p>
            <div class="grid-cards">
                <div class="info-card">
                    <h3>1. إضافة طالب</h3>
                    <p>إدخال الرقم الجامعي، الاسم الكامل، التخصص، والمستوى الدراسي وحفظ السجل في قاعدة البيانات.</p>
                </div>
                <div class="info-card">
                    <h3>2. عرض الطلاب</h3>
                    <p>استعراض كافة الطلاب المسجلين في جدول منظم مع إظهار العقدة/الحاوية المستضيفة الحالية.</p>
                </div>
                <div class="info-card">
                    <h3>3. البحث عن طالب</h3>
                    <p>تصفية النتائج فوراً حسب الرقم الجامعي أو الاسم أو التخصص أو المستوى.</p>
                </div>
                <div class="info-card">
                    <h3>4. حذف طالب</h3>
                    <p>إزالة سجل الطالب من قاعدة البيانات عند الحاجة مع تحديث القائمة مباشرة.</p>
                </div>
            </div>
        </div>
    </section>

    <section id="architecture" class="section-block light">
        <div class="pitch-bg-layer"></div>
        <div class="container">
            <span class="section-tag">معمارية النظام</span>
            <h2 class="section-title">Users &rarr; Kubernetes Service &rarr; Flask Pods &rarr; Database</h2>
            <p class="section-subtitle">تتكامل مكونات التطبيق والحاويات وKubernetes لضمان سهولة النشر واستمرارية الخدمة.</p>
            <div class="grid-cards">
                <div class="info-card">
                    <h3>Users &amp; Kubernetes Service</h3>
                    <p>تستقبل الخدمة الطلبات من المستخدمين وتوجهها إلى الـ Pods العاملة لتطبيق Flask بشكل متوازن.</p>
                </div>
                <div class="info-card">
                    <h3>Flask Application Pods</h3>
                    <p>كل Pod يشغّل حاوية Docker المبنية من التطبيق، ويدعم التوسع (Scaling) والتعافي الذاتي (Self-Healing).</p>
                </div>
                <div class="info-card">
                    <h3>Database Layer</h3>
                    <p>تخزين بيانات الطلاب بشكل مستمر ليبقى سجل الطلاب محفوظاً عبر العمليات المختلفة.</p>
                </div>
            </div>
        </div>
    </section>

    <section id="steps" class="section-block white">
        <div class="container">
            <span class="section-tag">خارطة التنفيذ</span>
            <h2 class="section-title">خطوات التنفيذ العشر للمشروع</h2>
            <p class="section-subtitle">ننفذ الخطوات بالترتيب من بناء التطبيق وقاعدة البيانات حتى حاويات Docker وعنقود Kubernetes.</p>
            <div class="steps-grid">
                <div class="step-box"><div class="step-num">الخطوة 1</div><div class="step-title">بناء التطبيق باستخدام Flask</div></div>
                <div class="step-box"><div class="step-num">الخطوة 2</div><div class="step-title">إنشاء قاعدة بيانات</div></div>
                <div class="step-box"><div class="step-num">الخطوة 3</div><div class="step-title">إنشاء Dockerfile</div></div>
                <div class="step-box"><div class="step-num">الخطوة 4</div><div class="step-title">بناء Docker Image</div></div>
                <div class="step-box"><div class="step-num">الخطوة 5</div><div class="step-title">تشغيل التطبيق باستخدام Docker</div></div>
                <div class="step-box"><div class="step-num">الخطوة 6</div><div class="step-title">إنشاء Kubernetes Deployment</div></div>
                <div class="step-box"><div class="step-num">الخطوة 7</div><div class="step-title">إنشاء Kubernetes Service</div></div>
                <div class="step-box"><div class="step-num">الخطوة 8</div><div class="step-title">تشغيل عدة Pods</div></div>
                <div class="step-box"><div class="step-num">الخطوة 9</div><div class="step-title">اختبار Scaling</div></div>
                <div class="step-box"><div class="step-num">الخطوة 10</div><div class="step-title">اختبار Self-Healing</div></div>
            </div>
        </div>
    </section>

    <footer>
        نظام إدارة الطلاب السحابي (Student Management System) – مشروع عملي (1) في الحوسبة السحابية
    </footer>
    """ + CONSTELLATION_SCRIPT + """
</body>
</html>
"""

STUDENTS_HTML = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>إدارة الطلاب – Student Management System</title>
    """ + BASE_STYLE + """
</head>
<body>
    <nav class="navbar">
        <div class="nav-container">
            <a class="nav-logo" href="{{ url_for('index') }}">
                <div class="logo-badge">K8S</div>
                <div>
                    <span class="logo-title">إدارة الطلاب السحابية</span>
                    <span class="logo-sub">إضافة • عرض • بحث • حذف</span>
                </div>
            </a>
            <ul class="nav-links">
                <li><a class="nav-link" href="{{ url_for('index') }}">الصفحة الرئيسية</a></li>
                <li><a class="nav-link active" href="{{ url_for('students_portal') }}">لوحة الطلاب</a></li>
            </ul>
            <div>
                <a class="btn-outline" href="{{ url_for('index') }}">العودة للرئيسية</a>
            </div>
        </div>
        <div class="nav-progress"></div>
    </nav>

    <section class="section-block light" style="padding-top: 38px; padding-bottom: 64px;">
        <div class="container">
            <span class="section-tag">لوحة العمليات</span>
            <h1 class="section-title">إدارة سجل الطلاب</h1>
            <p class="section-subtitle">أضف طالباً جديداً، ابحث في السجلات، أو احذف سجلاً محدداً مباشرة في قاعدة البيانات.</p>

            <div class="meta-strip">
                <div><strong>المضيف / Pod الحالي:</strong> <span style="color: var(--brand-green-dark); font-weight: 800;">{{ hostname }}</span></div>
                <div><strong>عنوان الشبكة:</strong> <span>{{ pod_ip }}</span></div>
                <div><strong>إجمالي الطلاب الظاهرين:</strong> <strong>{{ students|length }}</strong></div>
            </div>

            {% if message %}
                <div class="alert-banner">{{ message }}</div>
            {% endif %}

            <div id="add-section" class="panel-box">
                <h3>إضافة طالب جديد</h3>
                <form method="POST" action="{{ url_for('add_student') }}">
                    <div class="form-row">
                        <input type="text" name="student_code" placeholder="الرقم الجامعي (مثال: STU-101)" required>
                        <input type="text" name="full_name" placeholder="اسم الطالب الكامل" required>
                        <input type="text" name="major" placeholder="التخصص (مثال: AI)" required>
                        <input type="text" name="level" placeholder="المستوى (مثال: المستوى الأول)" required>
                        <button class="btn-gold" type="submit">إضافة طالب</button>
                    </div>
                </form>
            </div>

            <div id="search-section" class="panel-box">
                <h3>البحث عن طالب</h3>
                <form method="GET" action="{{ url_for('students_portal') }}" class="search-row">
                    <input type="text" name="q" value="{{ query }}" placeholder="ابحث بالاسم أو الرقم الجامعي أو التخصص أو المستوى...">
                    <button class="btn-primary" type="submit">بحث</button>
                    {% if query %}
                        <a class="btn-outline" href="{{ url_for('students_portal') }}">عرض الكل</a>
                    {% endif %}
                </form>
            </div>

            <div class="panel-box">
                <h3>قائمة الطلاب</h3>
                <table>
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>الرقم الجامعي</th>
                            <th>اسم الطالب</th>
                            <th>التخصص</th>
                            <th>المستوى</th>
                            <th>إجراء</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for s in students %}
                        <tr>
                            <td>{{ s['id'] }}</td>
                            <td><strong>{{ s['student_code'] }}</strong></td>
                            <td>{{ s['full_name'] }}</td>
                            <td>{{ s['major'] }}</td>
                            <td>{{ s['level'] }}</td>
                            <td>
                                <form method="POST" action="{{ url_for('delete_student', student_id=s['id']) }}" style="display:inline;" onsubmit="return confirm('تأكيد حذف بيانات الطالب؟');">
                                    <button class="btn-danger" type="submit">حذف</button>
                                </form>
                            </td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="6" style="text-align:center; color: var(--ink-muted);">لا توجد سجلات طلاب مطابقة حالياً.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <footer>
        نظام إدارة الطلاب السحابي (Student Management System) – Flask + SQLite + Docker + Kubernetes
    </footer>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    init_db()
    return render_template_string(INDEX_HTML)


@app.route("/students", methods=["GET"])
def students_portal():
    init_db()
    query = request.args.get("q", "").strip()
    msg = request.args.get("msg", "").strip()
    conn = get_db_connection()

    if query:
        like_pattern = f"%{query}%"
        students = conn.execute(
            """
            SELECT * FROM students
            WHERE student_code LIKE ? OR full_name LIKE ? OR major LIKE ? OR level LIKE ?
            ORDER BY id DESC
            """,
            (like_pattern, like_pattern, like_pattern, like_pattern),
        ).fetchall()
    else:
        students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()

    conn.close()
    hostname, pod_ip = get_host_info()
    return render_template_string(
        STUDENTS_HTML,
        students=students,
        query=query,
        message=msg,
        hostname=hostname,
        pod_ip=pod_ip,
    )


@app.route("/add", methods=["POST"])
def add_student():
    init_db()
    student_code = request.form.get("student_code", "").strip()
    full_name = request.form.get("full_name", "").strip()
    major = request.form.get("major", "").strip()
    level = request.form.get("level", "").strip()

    if student_code and full_name and major and level:
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO students (student_code, full_name, major, level) VALUES (?, ?, ?, ?)",
                (student_code, full_name, major, level),
            )
            conn.commit()
            msg = "تمت إضافة الطالب بنجاح."
        except sqlite3.IntegrityError:
            msg = "الرقم الجامعي مسجل مسبقاً."
        finally:
            conn.close()
    else:
        msg = "يرجى تعبئة جميع الحقول."

    return redirect(url_for("students_portal", msg=msg))


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    init_db()
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("students_portal", msg="تم حذف الطالب بنجاح."))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)