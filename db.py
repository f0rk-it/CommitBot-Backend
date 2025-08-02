import os
import supabase
from datetime import date
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

client = supabase.create_client(SUPABASE_URL, SUPABASE_KEY)

def get_user_status(user_id):
    response = client.table('posts_status').select('*').eq('user_id', user_id).execute()
    data = response.data
    if data:
        return data[0]
    else:
        return None

def update_user_status(user_id, has_posted):
    today = str(date.today())
    existing = get_user_status(user_id)
    if existing:
        client.table('posts_status').update({
            'last_post_date': today,
            'has_posted_today': has_posted
        }).eq('user_id', user_id).execute()
    else:
        client.table('posts_status').insert({
            'user_id': user_id,
            'last_post_date': today,
            'has_posted_today': has_posted
        }).execute()

def reset_all_users():
    today = str(date.today())
    client.table('posts_status').update({
        'last_post_date': today,
        'has_posted_today': False
    }).execute()
