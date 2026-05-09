"""seed_data

Revision ID: 36b76e1abcbd
Revises: 3611a6f14a44
Create Date: 2026-03-23 21:00:17.607842

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy import text
import bcrypt
from datetime import datetime


# revision identifiers, used by Alembic.
revision: str = '36b76e1abcbd'
down_revision: Union[str, None] = '3611a6f14a44'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    conn = op.get_bind()
    
    print("📝 Начинаем заполнение базы данных...")
    
    # ==================== 1. АДМИНИСТРАТОР ====================
    admin_exists = conn.execute(text("SELECT 1 FROM users WHERE username = 'admin'")).scalar()
    if not admin_exists:
        admin_password = "admin123"
        admin_hashed = bcrypt.hashpw(admin_password.encode('utf-8'), bcrypt.gensalt())
        
        # Используем ВЕРХНИЙ РЕГИСТР для ENUM
        op.execute(
            text(f"""
                INSERT INTO users (username, hashed_password, role, status, created_at)
                VALUES ('admin', '{admin_hashed.decode('utf-8')}', 'ADMIN', 'ACTIVE', NOW())
            """)
        )
        print("  ✓ Администратор создан (admin / admin123)")
        
        admin_id = conn.execute(text("SELECT id FROM users WHERE username = 'admin'")).scalar()
        op.execute(
            text(f"""
                INSERT INTO devices (user_id, mac_address, is_allowed, created_at)
                VALUES ({admin_id}, 'admin_device', true, NOW())
            """)
        )
        print("  ✓ Устройство администратора добавлено (admin_device)")
    else:
        print("  ⚠ Администратор уже существует, пропускаем")
    
    # ==================== 2. АНАЛИТИК 1 (с устройством) ====================
    analyst1_exists = conn.execute(text("SELECT 1 FROM users WHERE username = 'analyst'")).scalar()
    if not analyst1_exists:
        analyst1_password = "analyst123"
        analyst1_hashed = bcrypt.hashpw(analyst1_password.encode('utf-8'), bcrypt.gensalt())
        
        # Используем ВЕРХНИЙ РЕГИСТР
        op.execute(
            text(f"""
                INSERT INTO users (username, hashed_password, role, status, created_at)
                VALUES ('analyst', '{analyst1_hashed.decode('utf-8')}', 'ANALYST', 'ACTIVE', NOW())
            """)
        )
        print("  ✓ Аналитик 1 создан (analyst / analyst123) - активен")
        
        analyst1_id = conn.execute(text("SELECT id FROM users WHERE username = 'analyst'")).scalar()
        op.execute(
            text(f"""
                INSERT INTO devices (user_id, mac_address, is_allowed, created_at)
                VALUES ({analyst1_id}, 'AA:BB:CC:DD:EE:FF', true, NOW())
            """)
        )
        print("  ✓ Устройство аналитика 1 добавлено (AA:BB:CC:DD:EE:FF)")
    else:
        print("  ⚠ Аналитик 1 уже существует, пропускаем")
    
    # ==================== 3. АНАЛИТИК 2 (без устройства) ====================
    analyst2_exists = conn.execute(text("SELECT 1 FROM users WHERE username = 'analyst2'")).scalar()
    if not analyst2_exists:
        analyst2_password = "analyst123"
        analyst2_hashed = bcrypt.hashpw(analyst2_password.encode('utf-8'), bcrypt.gensalt())
        
        # Используем ВЕРХНИЙ РЕГИСТР (статус PENDING)
        op.execute(
            text(f"""
                INSERT INTO users (username, hashed_password, role, status, created_at)
                VALUES ('analyst2', '{analyst2_hashed.decode('utf-8')}', 'ANALYST', 'PENDING', NOW())
            """)
        )
        print("  ✓ Аналитик 2 создан (analyst2 / analyst123) - ожидает подтверждения, без устройства")
    else:
        print("  ⚠ Аналитик 2 уже существует, пропускаем")
    
    # ==================== 4. АНАЛИТИК 3 (заблокированный) ====================
    analyst3_exists = conn.execute(text("SELECT 1 FROM users WHERE username = 'analyst3'")).scalar()
    if not analyst3_exists:
        analyst3_password = "analyst123"
        analyst3_hashed = bcrypt.hashpw(analyst3_password.encode('utf-8'), bcrypt.gensalt())
        
        # Используем ВЕРХНИЙ РЕГИСТР (статус BLOCKED)
        op.execute(
            text(f"""
                INSERT INTO users (username, hashed_password, role, status, created_at)
                VALUES ('analyst3', '{analyst3_hashed.decode('utf-8')}', 'ANALYST', 'BLOCKED', NOW())
            """)
        )
        print("  ✓ Аналитик 3 создан (analyst3 / analyst123) - заблокирован")
        
        analyst3_id = conn.execute(text("SELECT id FROM users WHERE username = 'analyst3'")).scalar()
        op.execute(
            text(f"""
                INSERT INTO devices (user_id, mac_address, is_allowed, created_at)
                VALUES ({analyst3_id}, 'CC:DD:EE:FF:AA:BB', true, NOW())
            """)
        )
        print("  ✓ Устройство аналитика 3 добавлено (CC:DD:EE:FF:AA:BB)")
    else:
        print("  ⚠ Аналитик 3 уже существует, пропускаем")
    
    # ==================== 5. ВЕРСИИ ПО ====================
    versions_count = conn.execute(text("SELECT COUNT(*) FROM software_versions")).scalar()
    if versions_count == 0:
        op.execute(text("""
            INSERT INTO software_versions (version, is_current, release_date, created_at)
            VALUES ('0.9.0', false, NOW(), NOW())
        """))
        op.execute(text("""
            INSERT INTO software_versions (version, is_current, release_date, created_at)
            VALUES ('1.0.0', true, NOW(), NOW())
        """))
        op.execute(text("""
            INSERT INTO software_versions (version, is_current, release_date, created_at)
            VALUES ('1.1.0', false, NOW(), NOW())
        """))
        print("  ✓ Версии ПО добавлены: 0.9.0, 1.0.0 (текущая), 1.1.0")
    else:
        print("  ⚠ Версии ПО уже существуют, пропускаем")
    
    # ==================== 6. ЛОГИ (опционально) ====================
    logs_count = conn.execute(text("SELECT COUNT(*) FROM action_logs")).scalar()
    if logs_count == 0:
        admin_id = conn.execute(text("SELECT id FROM users WHERE username = 'admin'")).scalar()
        analyst1_id = conn.execute(text("SELECT id FROM users WHERE username = 'analyst'")).scalar()
        
        op.execute(
            text(f"""
                INSERT INTO action_logs (user_id, action_type, details, ip_address, created_at)
                VALUES ({admin_id}, 'LOGIN', '{{"method": "admin_login"}}', '127.0.0.1', NOW())
            """)
        )
        op.execute(
            text(f"""
                INSERT INTO action_logs (user_id, action_type, details, ip_address, created_at)
                VALUES ({analyst1_id}, 'DEVICE_REGISTERED', '{{"mac": "AA:BB:CC:DD:EE:FF"}}', '192.168.1.100', NOW())
            """)
        )
        op.execute(
            text(f"""
                INSERT INTO action_logs (user_id, action_type, details, ip_address, created_at)
                VALUES ({admin_id}, 'USER_STATUS_CHANGE', '{{"new_status": "ACTIVE"}}', '127.0.0.1', NOW())
            """)
        )
        print("  ✓ Добавлены тестовые логи")
    else:
        print("  ⚠ Логи уже существуют, пропускаем")
    
    print("\n✅ Заполнение базы данных завершено!")