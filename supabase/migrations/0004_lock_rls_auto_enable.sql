-- Supabase can add rls_auto_enable(), an event trigger function that switches on row level security for every new table.
-- It runs as its owner, and nobody needs to call it directly, so the public API roles lose the right to execute it.
-- Fixes the security advisor warnings "Public / Signed-In Users Can Execute SECURITY DEFINER Function".
-- Databases without the function (a plain Postgres in CI, for example) are left unchanged.
DO $$
BEGIN
  IF to_regprocedure('public.rls_auto_enable()') IS NOT NULL THEN
    REVOKE EXECUTE ON FUNCTION public.rls_auto_enable() FROM PUBLIC, anon, authenticated;
  END IF;
END $$;
