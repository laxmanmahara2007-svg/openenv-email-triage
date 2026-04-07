from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal

class Email(BaseModel):
    id: str
    sender: str
    subject: str
    body: str

class Action(BaseModel):
    action_type: Literal["move", "reply", "mark_urgent", "submit"] = Field(
        ..., description="The type of action to perform. 'submit' finishes the task."
    )
    email_id: Optional[str] = Field(None, description="The target email ID.")
    folder: Optional[str] = Field(None, description="The target folder (if type='move'). Options: 'Spam', 'Support', 'Personal', 'Archive'")
    reply_content: Optional[str] = Field(None, description="The reply text (if type='reply')")

class Observation(BaseModel):
    inbox_emails: List[Email] = Field(description="Emails currently in the INBOX.")
    folders_summary: Dict[str, int] = Field(description="Count of emails in each destination folder.")
    last_action_status: str = Field(description="Feedback on the previous action.")
    task_description: str = Field(description="The instructions for the current task.")

class Reward(BaseModel):
    score: float = Field(0.0, description="Float [0.0, 1.0] representing current partial progress.")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Dictionary indicating progress on specific task goals.")
