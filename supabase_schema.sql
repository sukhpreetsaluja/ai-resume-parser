-- Supabase migration for production deployment
-- Enable pgvector extension for vector similarity search
create extension if not exists vector;

-- Create resumes table with vector embeddings
create table if not exists resumes (
    id uuid default gen_random_uuid() primary key,
    filename text not null,
    raw_text text not null,
    parsed_data jsonb not null,
    embedding vector(3072) not null,  -- gemini-embedding-001 produces 3072-dimensional vectors
    created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Index for faster lookups by creation date
create index if not exists resumes_created_at_idx on resumes (created_at desc);

-- Vector similarity index (HNSW is faster for large datasets)
create index if not exists resumes_embedding_idx on resumes
using hnsw (embedding vector_cosine_ops);

-- Enable Row Level Security (RLS)
alter table resumes enable row level security;

-- Policy: Allow all operations for authenticated users
-- Adjust this based on your authentication setup
create policy "Allow all operations for authenticated users" on resumes
    for all
    using (auth.role() = 'authenticated')
    with check (auth.role() = 'authenticated');

-- Policy: Allow anonymous read access (optional, remove if not needed)
create policy "Allow anonymous read access" on resumes
    for select
    using (true);

-- Function to search resumes by similarity to a query embedding
create or replace function match_resumes(
    query_embedding vector(3072),
    match_threshold float default 0.5,
    match_count int default 10
)
returns table (
    id uuid,
    filename text,
    parsed_data jsonb,
    similarity float
)
language sql stable
as $$
    select
        resumes.id,
        resumes.filename,
        resumes.parsed_data,
        1 - (resumes.embedding <=> query_embedding) as similarity
    from resumes
    where 1 - (resumes.embedding <=> query_embedding) > match_threshold
    order by resumes.embedding <=> query_embedding
    limit match_count;
$$;
