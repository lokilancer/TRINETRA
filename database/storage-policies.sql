-- Create a PRIVATE bucket named trinetra-private via the Storage API/Dashboard.
-- Object names must use: <auth-user-uuid>/<transfer-id>/<filename>
-- Never make this bucket public.

create policy "trinetra_private_upload_own_prefix"
on storage.objects for insert to authenticated
with check (
    bucket_id = 'trinetra-private'
    and (storage.foldername(name))[1] = (select auth.uid()::text)
);

create policy "trinetra_private_read_own_prefix"
on storage.objects for select to authenticated
using (
    bucket_id = 'trinetra-private'
    and (storage.foldername(name))[1] = (select auth.uid()::text)
);

create policy "trinetra_private_update_own_prefix"
on storage.objects for update to authenticated
using (
    bucket_id = 'trinetra-private'
    and (storage.foldername(name))[1] = (select auth.uid()::text)
)
with check (
    bucket_id = 'trinetra-private'
    and (storage.foldername(name))[1] = (select auth.uid()::text)
);

create policy "trinetra_private_delete_own_prefix"
on storage.objects for delete to authenticated
using (
    bucket_id = 'trinetra-private'
    and (storage.foldername(name))[1] = (select auth.uid()::text)
);
