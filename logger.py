import os
import csv
from datetime import datetime

def log_caht(session_id: str, user_query: str, bot_response: str,is_crisis: bool):
    """Log the chat interaction to a CSV file."""
    log_file = "chat_logs.csv"
    file_exists = os.path.isfile(log_file)

    with open(log_file, mode='a', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            # Write header if file does not exist
            writer.writerow(["timestamp", "session_id", "user_query", "bot_response", "crisis_flag"])
        
        timestamp = datetime.now().isoformat()
        writer.writerow([timestamp, session_id, user_query, bot_response, is_crisis])