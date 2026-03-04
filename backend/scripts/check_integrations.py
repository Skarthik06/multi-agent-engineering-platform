import os
import sys

# Add backend to path to import services
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))
except ImportError:
    print("python-dotenv not found, assuming env vars are set.")

from app.services.github_service import GitHubService
from app.services.jira_service import JiraService

def check_github():
    print("\n--- Checking GitHub Integration ---")
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("❌ GITHUB_TOKEN is missing in .env")
        return
        
    s = GitHubService()
    try:
        user = s.g.get_user()
        print(f"✅ GitHub Connection Successful! Logged in as: {user.login}")
        print(f"   Token Scopes: {s.g.oauth_scopes}")
    except Exception as e:
        print(f"❌ GitHub Connection Failed: {e}")

def check_jira():
    print("\n--- Checking Jira Integration ---")
    server = os.getenv("JIRA_SERVER")
    email = os.getenv("JIRA_EMAIL")
    token = os.getenv("JIRA_API_TOKEN")
    
    if not server or not email or not token:
        print("❌ Jira credentials missing in .env (Need JIRA_SERVER, JIRA_EMAIL, JIRA_API_TOKEN)")
        return
        
    s = JiraService()
    try:
        myself = s.jira.myself()
        print(f"✅ Jira Connection Successful! Logged in as: {myself['displayName']} ({myself['emailAddress']})")
        print(f"   Server: {server}")
    except Exception as e:
        print(f"❌ Jira Connection Failed: {e}")

def check_slack():
    print("\n--- Checking Slack Integration ---")
    token = os.getenv("SLACK_BOT_TOKEN")
    channel = os.getenv("SLACK_CHANNEL_ID")
    
    if not token or not channel:
        print("❌ Slack credentials missing in .env (Need SLACK_BOT_TOKEN, SLACK_CHANNEL_ID)")
        return
        
    try:
        from slack_sdk import WebClient
        client = WebClient(token=token)
        resp = client.auth_test()
        print(f"✅ Slack Connection Successful! Bot User: {resp['user']} (Team: {resp['team']})")
        
        # Check channel access
        try:
            # try to get info about channel
            client.conversations_info(channel=channel)
            print(f"✅ Slack Channel '{channel}' is accessible.")
        except Exception as e:
            print(f"⚠️  Slack Bot connected, but cannot access channel {channel}. Invite the bot to the channel!")
            print(f"   Error: {e}")
            
    except ImportError:
        print("❌ slack_sdk not installed.")
    except Exception as e:
        print(f"❌ Slack Connection Failed: {e}") 

if __name__ == "__main__":
    t = os.getenv("GITHUB_TOKEN")
    if not t:
        print(f"Loading .env from {os.path.abspath(os.path.join(os.path.dirname(__file__), '../../.env'))}")
    
    check_github()
    check_jira()
    check_slack()
    print("\n-----------------------------------")
    print("If checks passed, you are ready for Phase 2!")
