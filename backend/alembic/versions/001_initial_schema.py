"""initial schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-06-30 10:47:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import Text, Float, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func

revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=256), nullable=False),
        sa.Column("industry", sa.String(length=128), nullable=True),
        sa.Column("location", sa.String(length=256), nullable=True),
        sa.Column("contact_email", sa.String(length=256), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=func.now(), onupdate=func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_index(op.f("ix_companies_id"), "companies", ["id"], unique=False)
    op.create_index(op.f("ix_companies_name"), "companies", ["name"], unique=True)
    op.create_index(op.f("ix_companies_industry"), "companies", ["industry"], unique=False)
    op.create_index(op.f("ix_companies_location"), "companies", ["location"], unique=False)
    op.create_index(op.f("ix_companies_contact_email"), "companies", ["contact_email"], unique=False)

    op.create_table(
        "machines",
        sa.Column("id", sa.String(length=128), nullable=False),
        sa.Column("company_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(length=256), nullable=False),
        sa.Column("equipment_type", sa.String(length=128), nullable=True),
        sa.Column("manufacturer", sa.String(length=128), nullable=True),
        sa.Column("model", sa.String(length=128), nullable=True),
        sa.Column("serial_number", sa.String(length=128), nullable=True),
        sa.Column("location", sa.String(length=256), nullable=True),
        sa.Column("operating_conditions", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("health_score", sa.Float(), nullable=True),
        sa.Column("failure_probability", sa.Float(), nullable=True),
        sa.Column("rul", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=func.now(), onupdate=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_machines_id"), "machines", ["id"], unique=False)
    op.create_index(op.f("ix_machines_name"), "machines", ["name"], unique=False)
    op.create_index(op.f("ix_machines_company_id"), "machines", ["company_id"], unique=False)
    op.create_index(op.f("ix_machines_equipment_type"), "machines", ["equipment_type"], unique=False)
    op.create_index(op.f("ix_machines_serial_number"), "machines", ["serial_number"], unique=False)
    op.create_index(op.f("ix_machines_status"), "machines", ["status"], unique=False)

    op.create_table(
        "uploads",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("machine_id", sa.String(length=128), nullable=False),
        sa.Column("filename", sa.String(length=512), nullable=False),
        sa.Column("original_path", sa.String(length=1024), nullable=True),
        sa.Column("mime_type", sa.String(length=128), nullable=True),
        sa.Column("size_bytes", sa.Integer(), nullable=True),
        sa.Column("category", sa.String(length=64), nullable=False, server_default="manual"),
        sa.Column("chunk_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("uploaded_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_uploads_id"), "uploads", ["id"], unique=False)
    op.create_index(op.f("ix_uploads_machine_id"), "uploads", ["machine_id"], unique=False)
    op.create_index(op.f("ix_uploads_filename"), "uploads", ["filename"], unique=False)
    op.create_index(op.f("ix_uploads_category"), "uploads", ["category"], unique=False)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=256), nullable=False),
        sa.Column("full_name", sa.String(length=256), nullable=True),
        sa.Column("role", sa.String(length=64), nullable=False, server_default="technician"),
        sa.Column("hashed_password", sa.String(length=256), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "diagnoses",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("machine_id", sa.String(length=128), nullable=True),
        sa.Column("query", sa.Text(), nullable=False),
        sa.Column("diagnosis", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("evidence", sa.JSON(), nullable=True),
        sa.Column("agent_votes", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="completed"),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_diagnoses_id"), "diagnoses", ["id"], unique=False)
    op.create_index(op.f("ix_diagnoses_machine_id"), "diagnoses", ["machine_id"], unique=False)
    op.create_index(op.f("ix_diagnoses_severity"), "diagnoses", ["severity"], unique=False)
    op.create_index(op.f("ix_diagnoses_created_at"), "diagnoses", ["created_at"], unique=False)

    op.create_table(
        "diagnosis_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("diagnosis_id", sa.Integer(), nullable=False),
        sa.Column("agent_name", sa.String(length=128), nullable=False),
        sa.Column("result", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["diagnosis_id"], ["diagnoses.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_diagnosis_events_id"), "diagnosis_events", ["id"], unique=False)
    op.create_index(op.f("ix_diagnosis_events_diagnosis_id"), "diagnosis_events", ["diagnosis_id"], unique=False)
    op.create_index(op.f("ix_diagnosis_events_agent_name"), "diagnosis_events", ["agent_name"], unique=False)

    op.create_table(
        "maintenance_records",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("machine_id", sa.String(length=128), nullable=False),
        sa.Column("maintenance_type", sa.String(length=64), nullable=False),
        sa.Column("priority", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="Scheduled"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("repair_steps", sa.JSON(), nullable=True),
        sa.Column("spare_parts", sa.JSON(), nullable=True),
        sa.Column("estimated_downtime", sa.String(length=64), nullable=True),
        sa.Column("scheduled_date", sa.String(length=32), nullable=True),
        sa.Column("completed_date", sa.String(length=32), nullable=True),
        sa.Column("assigned_technician", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=func.now(), onupdate=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_maintenance_records_id"), "maintenance_records", ["id"], unique=False)
    op.create_index(op.f("ix_maintenance_records_machine_id"), "maintenance_records", ["machine_id"], unique=False)
    op.create_index(op.f("ix_maintenance_records_status"), "maintenance_records", ["status"], unique=False)
    op.create_index(op.f("ix_maintenance_records_maintenance_type"), "maintenance_records", ["maintenance_type"], unique=False)

    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("diagnosis_id", sa.Integer(), nullable=True),
        sa.Column("machine_id", sa.String(length=128), nullable=True),
        sa.Column("filename", sa.String(length=512), nullable=False),
        sa.Column("title", sa.String(length=256), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["diagnosis_id"], ["diagnoses.id"], ),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_reports_id"), "reports", ["id"], unique=False)
    op.create_index(op.f("ix_reports_diagnosis_id"), "reports", ["diagnosis_id"], unique=False)
    op.create_index(op.f("ix_reports_machine_id"), "reports", ["machine_id"], unique=False)
    op.create_index(op.f("ix_reports_filename"), "reports", ["filename"], unique=False)

    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.String(length=256), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("machine_id", sa.String(length=128), nullable=True),
        sa.Column("token", sa.String(length=512), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ),
        sa.ForeignKeyConstraint(["machine_id"], ["machines.id"], ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
    )
    op.create_index(op.f("ix_auth_sessions_id"), "auth_sessions", ["id"], unique=False)
    op.create_index(op.f("ix_auth_sessions_user_id"), "auth_sessions", ["user_id"], unique=False)
    op.create_index(op.f("ix_auth_sessions_machine_id"), "auth_sessions", ["machine_id"], unique=False)
    op.create_index(op.f("ix_auth_sessions_token"), "auth_sessions", ["token"], unique=False)
    op.create_index(op.f("ix_auth_sessions_expires_at"), "auth_sessions", ["expires_at"], unique=False)


def downgrade() -> None:
    op.drop_table("auth_sessions")
    op.drop_table("reports")
    op.drop_table("maintenance_records")
    op.drop_table("diagnosis_events")
    op.drop_table("diagnoses")
    op.drop_table("users")
    op.drop_table("uploads")
    op.drop_table("machines")
    op.drop_table("companies")
