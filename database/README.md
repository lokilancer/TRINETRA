# Database setup notes

The SQL files in this folder are review drafts, not applied migrations.

1. Install the Supabase CLI and initialize the project in your local checkout.
2. Run: supabase migration new trinetra_foundation
3. Review schema.sql and copy the approved SQL into the generated migration.
4. Create a PRIVATE bucket named trinetra-private using the Storage API or Dashboard.
5. Review storage-policies.sql and apply it after the bucket exists.
6. Add pgTAP allow/deny tests for anonymous users, the owner and another user.
7. Run supabase test db and review Supabase security issues before deployment.

Do not put a Supabase secret/service-role key in the frontend. The browser uses
only the publishable key and authenticated user session. Server credentials
stay in protected backend environment variables.
