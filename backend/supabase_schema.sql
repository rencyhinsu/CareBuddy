-- ============================================================================
-- CareBuddy — Supabase PostgreSQL Schema
-- Run this script in: Supabase Dashboard -> SQL Editor -> New Query -> Run
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ----------------------------------------------------------------------------
-- 1. Users
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(320) UNIQUE,
    phone VARCHAR(32) UNIQUE,
    full_name VARCHAR(120),
    password_hash VARCHAR(255),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_users_email ON public.users (email);
CREATE INDEX IF NOT EXISTS ix_users_phone ON public.users (phone);

-- ----------------------------------------------------------------------------
-- 2. OTP Codes (for optional passwordless OTP auth)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.otp_codes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    identifier VARCHAR(320) NOT NULL,
    channel VARCHAR(16) NOT NULL,
    purpose VARCHAR(32) NOT NULL DEFAULT 'login',
    otp_hash VARCHAR(128) NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    expires_at TIMESTAMPTZ NOT NULL,
    consumed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_otp_codes_identifier ON public.otp_codes (identifier);
CREATE INDEX IF NOT EXISTS ix_otp_codes_identifier_expires
    ON public.otp_codes (identifier, expires_at);

-- ----------------------------------------------------------------------------
-- 3. Refresh Token Sessions
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.refresh_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.users (id) ON DELETE CASCADE,
    token_hash VARCHAR(128) NOT NULL UNIQUE,
    user_agent VARCHAR(255),
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_refresh_sessions_user_id ON public.refresh_sessions (user_id);
CREATE INDEX IF NOT EXISTS ix_refresh_sessions_token_hash ON public.refresh_sessions (token_hash);
CREATE INDEX IF NOT EXISTS ix_refresh_sessions_user_active
    ON public.refresh_sessions (user_id, revoked_at);

-- ----------------------------------------------------------------------------
-- 4. Families (Care Circles)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.families (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(120) NOT NULL,
    created_by UUID NOT NULL REFERENCES public.users (id) ON DELETE RESTRICT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ----------------------------------------------------------------------------
-- 5. Family Members (Role-Based Access)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.family_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    family_id UUID NOT NULL REFERENCES public.families (id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES public.users (id) ON DELETE CASCADE,
    role VARCHAR(24) NOT NULL DEFAULT 'member',
    status VARCHAR(24) NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_family_member_user UNIQUE (family_id, user_id)
);

CREATE INDEX IF NOT EXISTS ix_family_members_family_id ON public.family_members (family_id);
CREATE INDEX IF NOT EXISTS ix_family_members_user_id ON public.family_members (user_id);

-- ----------------------------------------------------------------------------
-- 6. Care Profiles (Self + Dependents)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.care_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    family_id UUID NOT NULL REFERENCES public.families (id) ON DELETE CASCADE,
    linked_user_id UUID REFERENCES public.users (id) ON DELETE SET NULL,
    full_name VARCHAR(120) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(24),
    blood_group VARCHAR(12),
    relationship_label VARCHAR(40) NOT NULL DEFAULT 'Self',
    avatar_url TEXT,
    allergies_summary TEXT,
    chronic_conditions TEXT,
    deleted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_care_profiles_family_id ON public.care_profiles (family_id);
CREATE INDEX IF NOT EXISTS ix_care_profiles_linked_user_id ON public.care_profiles (linked_user_id);

-- ----------------------------------------------------------------------------
-- 7. Automatic updated_at Trigger
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;
CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_families_updated_at ON public.families;
CREATE TRIGGER trg_families_updated_at
    BEFORE UPDATE ON public.families
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_family_members_updated_at ON public.family_members;
CREATE TRIGGER trg_family_members_updated_at
    BEFORE UPDATE ON public.family_members
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_care_profiles_updated_at ON public.care_profiles;
CREATE TRIGGER trg_care_profiles_updated_at
    BEFORE UPDATE ON public.care_profiles
    FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- ----------------------------------------------------------------------------
-- 8. Alembic Version Sync (so alembic recognizes this schema is up to date)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS public.alembic_version (
    version_num VARCHAR(32) NOT NULL PRIMARY KEY
);

INSERT INTO public.alembic_version (version_num)
VALUES ('0003_add_care_profile_avatar_url')
ON CONFLICT (version_num) DO NOTHING;

-- ----------------------------------------------------------------------------
-- 9. Row-Level Security & Least-Privilege Data API Lockdown
-- All access goes through FastAPI; deny direct Supabase anon/authenticated REST access.
-- ----------------------------------------------------------------------------
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.otp_codes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.refresh_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.families ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.family_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.care_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.alembic_version ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
