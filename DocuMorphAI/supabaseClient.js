// supabaseClient.js
import { createClient } from 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm'

export const supabase = createClient(
    'https://rdinibasxtdlbfwyvlnv.supabase.co',      // Replace with your project URL
    'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJkaW5pYmFzeHRkbGJmd3l2bG52Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDcyMzY3MTgsImV4cCI6MjA2MjgxMjcxOH0.Inc4xyuVBpWmnNLxuMVzD15--VdjqNQLpM6Z5d6OGzs'                     // Replace with your anon public key
);
