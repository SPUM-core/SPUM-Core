"""PostgreSQL 健康检查脚本 — 青囊项目用
用法: python check-db.py
检查: 连接 / 关键表存在 / 种子用户数据 / 行数统计
"""
import os, sys, psycopg2, psycopg2.extras

# 从 backend/.env 加载 DATABASE_URL
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "backend", ".env")
    if os.path.isfile(env_path):
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip())

load_env()
URL = os.environ.get("DATABASE_URL", "")
if not URL:
    print("❌ DATABASE_URL not found in .env")
    sys.exit(1)

# .env 里可能是 SQLAlchemy 格式 postgresql+psycopg2:// —— psycopg2 直接连要剥掉
import re
URL = re.sub(r"^postgresql\+\w+://", "postgresql://", URL)

print(f"🔌 Connecting to PostgreSQL...")
print(f"   {URL.split('@')[-1] if '@' in URL else URL}")

try:
    conn = psycopg2.connect(URL)
    cur = conn.cursor()
except Exception as e:
    print(f"❌ Connection failed: {e}")
    sys.exit(1)

print("✅ Connected!\n")

# ── 关键表存在 ──────────────────────────────────────────
tables = ["users", "cases", "inquiry_sessions", "observations", "treatment_plans"]
for t in tables:
    cur.execute(f"SELECT EXISTS(SELECT FROM information_schema.tables WHERE table_name='{t}')")
    exists = cur.fetchone()[0]
    flag = "✅" if exists else "❌"
    print(f"  {flag} table {t}")

print()

# ── 行数统计 ────────────────────────────────────────────
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    count = cur.fetchone()[0]
    print(f"   {t:<25} {count:>6} rows")

print()

# ── 种子用户 ────────────────────────────────────────────
cur.execute("SELECT id, qingnang_id, nickname, is_onboarded, phone FROM users ORDER BY id")
users = cur.fetchall()
print("👤 Users:")
for u in users[:10]:  # 只打前 10 个
    print(f"   id={u[0]}  qn_id={u[1] or '-':<14}  {(u[2] or '<anon>'):<14}  onboarded={u[3]}  phone={u[4]}")
if len(users) > 10:
    print(f"   ... and {len(users)-10} more")

cur.close()
conn.close()
print("\n✅ All checks done.")
