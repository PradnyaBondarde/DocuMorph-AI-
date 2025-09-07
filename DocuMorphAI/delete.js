const axios = require('axios');

// ✅ Replace with your project details
const SUPABASE_URL = 'https://rdinibasxtdlbfwyvlnv.supabase.co';
const SERVICE_ROLE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJkaW5pYmFzeHRkbGJmd3l2bG52Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc0NzIzNjcxOCwiZXhwIjoyMDYyODEyNzE4fQ.6n9ITCr258cG4U7QWvLOTsb09pP8s2lZEicBAthZ2Vs'; // DO NOT expose this publicly
const USER_ID_TO_DELETE = '598a0bb0-12ea-4748-b137-0406109a9a4a'; // Replace with the actual user ID

async function deleteUser(userId) {
  try {
    const res = await axios.delete(`${SUPABASE_URL}/auth/v1/admin/users/${userId}`, {
      headers: {
        Authorization: `Bearer ${SERVICE_ROLE_KEY}`,
        apikey: SERVICE_ROLE_KEY,
      }
    });

    if (res.status === 204) {
      console.log('✅ User deleted successfully');
    } else {
      console.log(`⚠️ Unexpected response: ${res.status}`, res.data);
    }
  } catch (err) {
    console.error('❌ Failed to delete user:', err.response?.data || err.message);
  }
}

deleteUser(USER_ID_TO_DELETE);