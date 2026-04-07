# OpenEnv: Email Triage Task

A real-world OpenEnv simulation environment for AI agents focused on prioritizing, categorizing, and responding to emails. Conforms strictly to the OpenEnv specification (`reset`, `step`, `state` methods, typed inputs, `openenv.yaml`).

## Environment Description

In this environment, an agent manages an inbox filled with varying levels of priority emails (spam, personal, customer support, and system alerts). The agent needs to determine the correct target folder for each email based on its content, selectively respond to customer support inquiries, and identify urgent emails such as system outages. 

This is not a toy game; it accurately reflects the tasks of a Tier 1 support agent or an executive inbox management assistant.

## Action & Observation Spaces

### Action Space (`Pydantic: Action`)
- `action_type`: "move", "reply", "mark_urgent", or "submit"
- `email_id`: Target email identifier
- `folder`: Target destination folder when moving ('Spam', 'Support', 'Personal', 'Archive')
- `reply_content`: The string content when replying.

### Observation Space (`Pydantic: Observation`)
- `inbox_emails`: List of remaining emails in the inbox.
- `folders_summary`: A mapped count of emails populated in the destination folders.
- `last_action_status`: Human-readable feedback on the success/failure of the previous action.
- `task_description`: The instructions for the current configuration.

## Tasks and Difficulty
1. **Easy**: Move 3 easy-to-distinguish emails to proper folders.
2. **Medium**: Move 5 emails and reply to one customer support ticket.
3. **Hard**: Move 8 emails, reply to customer support, reply to a system alarm, and explicitly mark an angry VIP email as 'urgent'.

Scores are graded [0.0 - 1.0] giving partial credits for right categorization and response.

## Setup Instructions

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run baseline inference:**
   Our baseline utilizes `gpt-4o-mini` from OpenAI API to step through all the easy, medium, and hard tasks.
   Ensure `OPENAI_API_KEY` is exported.
   ```bash
   export OPENAI_API_KEY=your-api-key
   python inference.py
   ```

## Hugging Face Spaces Deployment

This repository is ready to be deployed natively as an OpenEnv Hugging Face Space. 
- Ensure you set `OPENAI_API_KEY` in the Spaces Secrets.
- Build and run using Docker locally:
```bash
docker build -t openenv_email_triage .
docker run -e OPENAI_API_KEY=$OPENAI_API_KEY openenv_email_triage
```
