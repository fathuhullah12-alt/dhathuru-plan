-- Dhathuru Plan: shared trips. The table is closed; phones only reach it through these functions.
create table if not exists public.dhathuru_trips(
  code text primary key,
  key_hash text not null,
  rev bigint not null default 1,
  data jsonb not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists dhathuru_trips_created on public.dhathuru_trips(created_at);
alter table public.dhathuru_trips enable row level security;
revoke all on public.dhathuru_trips from public, anon, authenticated;

create or replace function public.dhathuru_create(p_data jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c text := replace(gen_random_uuid()::text,'-',''); k text := replace(gen_random_uuid()::text,'-','');
begin
  if p_data is null or jsonb_typeof(p_data) <> 'object' or octet_length(p_data::text) > 1500000 then raise exception 'bad trip'; end if;
  -- the link is open to everyone, so limit how fast new trips can be made
  if (select count(*) from public.dhathuru_trips where created_at > now() - interval '1 hour') >= 100 then raise exception 'busy'; end if;
  insert into public.dhathuru_trips(code,key_hash,data) values (c, encode(sha256(convert_to(k,'UTF8')),'hex'), p_data);
  return jsonb_build_object('code',c,'key',k,'rev',1);
end $$;

create or replace function public.dhathuru_get(p_code text, p_rev bigint default 0) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce((select case when rev = p_rev then jsonb_build_object('rev',rev) else jsonb_build_object('rev',rev,'data',data) end
    from public.dhathuru_trips where code = p_code), '{"gone":true}'::jsonb)
$$;

-- Saves only on top of the version the phone last saw. Otherwise it returns the newer one, and the phone joins both.
create or replace function public.dhathuru_save(p_code text, p_rev bigint, p_data jsonb, p_key text default '') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare t public.dhathuru_trips; d jsonb := p_data; own text[] := array['host','custom','locked','kind','from','bring','sh'];
begin
  if p_data is null or jsonb_typeof(p_data) <> 'object' or octet_length(p_data::text) > 1500000 then raise exception 'bad trip'; end if;
  select * into t from public.dhathuru_trips where code = p_code for update;
  if not found then return '{"gone":true}'; end if;
  if t.rev <> p_rev then return jsonb_build_object('ok',false,'rev',t.rev,'data',t.data); end if;
  if t.key_hash <> encode(sha256(convert_to(coalesce(p_key,''),'UTF8')),'hex') then
    d := (d - own) || coalesce((select jsonb_object_agg(key,value) from jsonb_each(t.data) where key = any(own)),'{}');
  end if;
  update public.dhathuru_trips set data = d, rev = rev + 1, updated_at = now() where code = p_code;
  return jsonb_build_object('ok',true,'rev',t.rev + 1);
end $$;

create or replace function public.dhathuru_delete(p_code text, p_key text) returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  delete from public.dhathuru_trips where code = p_code and key_hash = encode(sha256(convert_to(coalesce(p_key,''),'UTF8')),'hex');
  return jsonb_build_object('ok',found);
end $$;

revoke all on function public.dhathuru_create(jsonb), public.dhathuru_get(text,bigint), public.dhathuru_save(text,bigint,jsonb,text), public.dhathuru_delete(text,text) from public;
grant execute on function public.dhathuru_create(jsonb), public.dhathuru_get(text,bigint), public.dhathuru_save(text,bigint,jsonb,text), public.dhathuru_delete(text,text) to anon, authenticated;
