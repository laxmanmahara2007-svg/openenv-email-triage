from models import Action, Observation, Reward, Email
from task import get_easy_task, get_medium_task, get_hard_task, Grader, TaskConfig
from typing import Dict, List, Tuple, Any
import copy

class EmailTriageEnv:
    def __init__(self, default_level: str = "easy"):
        self.default_level = default_level
        self.task: TaskConfig = None
        self.inbox: List[Email] = []
        self.folders: Dict[str, List[Email]] = {
            "Spam": [], "Support": [], "Personal": [], "Archive": []
        }
        self.replies: Dict[str, str] = {}
        self.urgent_flags: List[str] = []
        self.last_action_status: str = "Environment initialized."
        
    def reset(self, level: str = None) -> Observation:
        level = level or self.default_level
        if level == "easy":
            self.task = get_easy_task()
        elif level == "medium":
            self.task = get_medium_task()
        elif level == "hard":
            self.task = get_hard_task()
        else:
            raise ValueError("Level must be easy, medium, or hard")
            
        self.inbox = copy.deepcopy(self.task.initial_emails)
        self.folders = { "Spam": [], "Support": [], "Personal": [], "Archive": [] }
        self.replies = {}
        self.urgent_flags = []
        self.last_action_status = f"Reset environment to task level: {level}"
        
        return self._get_obs()
        
    def _get_obs(self) -> Observation:
        folders_summary = {name: len(items) for name, items in self.folders.items()}
        return Observation(
            inbox_emails=self.inbox,
            folders_summary=folders_summary,
            last_action_status=self.last_action_status,
            task_description=self.task.description if self.task else ""
        )
        
    def _find_email(self, email_id: str) -> Email:
        for email in self.inbox:
            if email.id == email_id:
                return email
        return None
        
    def step(self, action: Action) -> Tuple[Observation, Reward, bool, dict]:
        done = False
        info = {}
        
        if action.action_type == "move":
            email = self._find_email(action.email_id)
            if not email:
                self.last_action_status = f"Error: Email {action.email_id} not found in Inbox."
            elif action.folder not in self.folders:
                self.last_action_status = f"Error: Folder {action.folder} does not exist."
            else:
                self.inbox.remove(email)
                self.folders[action.folder].append(email)
                self.last_action_status = f"Moved email {action.email_id} to {action.folder}."
                
        elif action.action_type == "reply":
            if action.email_id:
                self.replies[action.email_id] = action.reply_content or ""
                self.last_action_status = f"Replied to email {action.email_id}."
            else:
                self.last_action_status = "Error: target email_id not provided."
            
        elif action.action_type == "mark_urgent":
            if action.email_id and action.email_id not in self.urgent_flags:
                self.urgent_flags.append(action.email_id)
                self.last_action_status = f"Marked email {action.email_id} as urgent."
            else:
                self.last_action_status = f"Error or already marked urgent: email {action.email_id}."
            
        elif action.action_type == "submit":
            self.last_action_status = "Task submitted."
            done = True
            
        else:
            self.last_action_status = f"Error: Unknown action type {action.action_type}."
            
        score, metrics = Grader.grade(self.task, self.folders, self.replies, self.urgent_flags)
        reward = Reward(score=score, metrics=metrics)
        
        obs = self._get_obs()
        return obs, reward, done, info
        
    def state(self) -> Dict[str, Any]:
        return {
            "inbox": [e.model_dump() for e in self.inbox],
            "folders": {k: [e.model_dump() for e in v] for k,v in self.folders.items()},
            "replies": self.replies,
            "urgent_flags": self.urgent_flags,
            "task_description": self.task.description if self.task else "",
            "last_action_status": self.last_action_status
        }
