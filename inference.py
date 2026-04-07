import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from env import EmailTriageEnv
from models import Action
import time

load_dotenv()

def run_baseline(level="easy"):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    if not os.getenv("OPENAI_API_KEY"):
        print("OPENAI_API_KEY not set. Cannot run baseline.")
        return
        
    env = EmailTriageEnv()
    obs = env.reset(level)
    print(f"\n{'='*50}")
    print(f"--- Starting {level.upper()} Task ---")
    print(f"Goal: {obs.task_description}")
    print(f"{'='*50}\n")
    
    done = False
    max_steps = 15
    step_count = 0
    final_reward = None
    
    messages = [
        {
            "role": "system", 
            "content": (
                "You are an AI inbox manager. Read the observation, and decide "
                "on the next action to take. Always respond in pure JSON matching the Action schema. "
                "The schema includes 'action_type' [move, reply, mark_urgent, submit], 'email_id', 'folder', 'reply_content'."
            )
        }
    ]
    
    while not done and step_count < max_steps:
        # Pass the observation to the model
        obs_dict = obs.model_dump()
        obs_str = json.dumps(obs_dict, indent=2)
        messages.append({
            "role": "user", 
            "content": f"Current Observation:\n{obs_str}\n\nWhat is your next action? Respond in JSON."
        })
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={ "type": "json_object" },
                messages=messages,
                temperature=0.0
            )
            
            action_json = response.choices[0].message.content
            messages.append({"role": "assistant", "content": action_json})
            
            action_dict = json.loads(action_json)
            
            # Unbox if the model returns it nested
            if "action_type" not in action_dict and list(action_dict.keys()):
                first_key = list(action_dict.keys())[0]
                if isinstance(action_dict[first_key], dict):
                    action_dict = action_dict[first_key]
            
            action = Action(**action_dict)
            print(f"Step {step_count+1}: {action.action_type} -> Email {action.email_id} (Folder: {action.folder})")
            
        except Exception as e:
            print(f"Error parsing action: {e}. Defaulting to 'submit'. Raw: {action_json if 'action_json' in locals() else 'None'}")
            action = Action(action_type="submit")
            
        obs, reward, done, info = env.step(action)
        final_reward = reward
        step_count += 1
        
        # Give immediate feedback to the agent
        messages.append({
            "role": "user", 
            "content": f"Feedback: {env.last_action_status}. Reward Score: {reward.score:.2f}. Done: {done}"
        })
        
    print(f"\n>>> Finished {level.upper()} Task")
    print(f">>> Final Score: {final_reward.score:.2f} / 1.00")
    print(f">>> Final Metrics: {final_reward.metrics}\n")

if __name__ == "__main__":
    if "OPENAI_API_KEY" not in os.environ:
        print("Please set your OPENAI_API_KEY environment variable.")
    else:
        for level in ["easy", "medium", "hard"]:
            run_baseline(level)
            time.sleep(1) # Sleep slightly to avoid strict rate limits
