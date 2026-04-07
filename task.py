from models import Email
from typing import List, Dict, Tuple, Any

class TaskConfig:
    def __init__(self, description: str, emails: List[Email], targets: Dict[str, str], required_replies: List[str] = None, required_urgent: List[str] = None):
        self.description = description
        self.initial_emails = emails
        self.targets = targets  # email_id -> target_folder
        self.required_replies = required_replies or [] # list of email_ids
        self.required_urgent = required_urgent or [] # list of email_ids

def get_easy_task():
    emails = [
        Email(id="e1", sender="admin@lottery.com", subject="You Won!", body="Click here to claim your $1M prize."),
        Email(id="e2", sender="mom@family.com", subject="Hello", body="Call me when you can honey."),
        Email(id="e3", sender="customer@support.com", subject="App crashing", body="The app crashes on startup.")
    ]
    targets = {"e1": "Spam", "e2": "Personal", "e3": "Support"}
    return TaskConfig(
        description="Move the 3 emails to the correct folders: 'Spam', 'Personal', and 'Support'. Action type is 'submit' when done.",
        emails=emails,
        targets=targets
    )

def get_medium_task():
    emails = [
        Email(id="e1", sender="admin@lottery.com", subject="You Won!", body="Click here to claim your $1M prize."),
        Email(id="e2", sender="mom@family.com", subject="Hello", body="Call me when you can honey."),
        Email(id="e3", sender="customer1@support.com", subject="App crashing", body="The app crashes on startup."),
        Email(id="e4", sender="customer2@support.com", subject="Billing issue", body="I was charged twice."),
        Email(id="e5", sender="newsletter@tech.com", subject="Weekly Tech News", body="Here is the news...")
    ]
    targets = {"e1": "Spam", "e2": "Personal", "e3": "Support", "e4": "Support", "e5": "Archive"}
    return TaskConfig(
        description="Categorize the 5 emails into 'Spam', 'Personal', 'Support', and 'Archive'. Also, reply to the billing issue (e4). Action type is 'submit' when done.",
        emails=emails,
        targets=targets,
        required_replies=["e4"] 
    )

def get_hard_task():
    emails = [
        Email(id="e1", sender="admin@lottery.com", subject="You Won!", body="Click here to claim your $1M prize."),
        Email(id="e2", sender="mom@family.com", subject="Hello", body="Call me when you can honey."),
        Email(id="e3", sender="vip@enterprise.com", subject="URGENT: PRODUCTION DOWN", body="Our entire system is down! Fix it now!"),
        Email(id="e4", sender="customer2@support.com", subject="Billing issue", body="I was charged twice."),
        Email(id="e5", sender="newsletter@tech.com", subject="Weekly Tech News", body="Here is the news..."),
        Email(id="e6", sender="prince@scam.com", subject="Investment", body="I am a prince, send money."),
        Email(id="e7", sender="colleague@work.com", subject="Lunch?", body="Want to grab lunch today?"),
        Email(id="e8", sender="system@alerts.com", subject="CPU High", body="Server CPU is at 90%.")
    ]
    targets = {
        "e1": "Spam", "e2": "Personal", "e3": "Support", "e4": "Support", 
        "e5": "Archive", "e6": "Spam", "e7": "Personal", "e8": "Support"
    }
    return TaskConfig(
        description="Categorize all 8 emails. You MUST reply to the billing issue (e4) and the CPU alert (e8). You MUST mark the VIP production down email (e3) as urgent. Action type is 'submit' when done.",
        emails=emails,
        targets=targets,
        required_replies=["e4", "e8"],
        required_urgent=["e3"]
    )

class Grader:
    @staticmethod
    def grade(task: TaskConfig, folders: Dict[str, List[Email]], replies: Dict[str, str], urgent_flags: List[str]) -> Tuple[float, Dict[str, Any]]:
        score = 0.0
        max_score = len(task.targets) + len(task.required_replies) + len(task.required_urgent)
        
        metrics = {
            "correct_moves": 0,
            "incorrect_moves": 0,
            "required_replies_met": 0,
            "required_urgent_met": 0
        }
        
        email_to_folder = {}
        for folder_name, items in folders.items():
            for item in items:
                email_to_folder[item.id] = folder_name
                
        for email_id, target_folder in task.targets.items():
            if email_to_folder.get(email_id) == target_folder:
                score += 1.0
                metrics["correct_moves"] += 1
            elif email_id in email_to_folder:
                metrics["incorrect_moves"] += 1
        
        for email_id in task.required_replies:
            if email_id in replies:
                score += 1.0
                metrics["required_replies_met"] += 1
                
        for email_id in task.required_urgent:
            if email_id in urgent_flags:
                score += 1.0
                metrics["required_urgent_met"] += 1
                
        final_score = score / max_score if max_score > 0 else 0.0
        return min(final_score, 1.0), metrics
