"""
Simple script to list all projects in Azure Speech Services account
No external dependencies required (except dotenv)
"""

import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()


def list_projects():
    """List all projects in Azure Speech account"""

    subscription_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION', 'eastus')

    if not subscription_key:
        print("✗ Error: AZURE_SPEECH_KEY environment variable not set")
        return

    print("=" * 80)
    print("Azure Speech Services - Projects List")
    print(f"Region: {region}")
    print("=" * 80)
    print()

    # API endpoint
    base_url = f"https://{region}.api.cognitive.microsoft.com/customvoice"
    api_version = "2024-02-01-preview"
    url = f"{base_url}/projects?api-version={api_version}"

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/json'
    }

    try:
        # Get projects
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            result = response.json()
            projects = result.get('value', [])

            if not projects:
                print("No projects found in your account.")
                return

            print(f"Found {len(projects)} project(s):\n")

            for i, project in enumerate(projects, 1):
                print(f"{i}. {project.get('displayName', 'Unnamed')}")
                print(f"   Project ID: {project.get('id')}")
                print(f"   Kind: {project.get('kind', 'N/A')}")
                print(f"   Status: {project.get('status', 'N/A')}")
                print(f"   Created: {project.get('createdDateTime', 'N/A')}")
                if project.get('description'):
                    print(f"   Description: {project.get('description')}")
                print()

            # Filter Personal Voice projects
            pv_projects = [p for p in projects if p.get('kind') == 'PersonalVoice']

            if pv_projects:
                print("=" * 80)
                print(f"Personal Voice Projects: {len(pv_projects)}")
                print("=" * 80)
                print()

                for project in pv_projects:
                    print(f"📁 {project.get('displayName')}")
                    print(f"   ID: {project.get('id')}")
                    print(f"   Status: {project.get('status')}")
                    print()

        else:
            print(f"✗ Error: Failed to retrieve projects")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text}")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()


def list_personal_voices():
    """List all personal voices"""

    subscription_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION', 'eastus')

    if not subscription_key:
        return

    base_url = f"https://{region}.api.cognitive.microsoft.com/customvoice"
    api_version = "2024-02-01-preview"
    url = f"{base_url}/personalvoices?api-version={api_version}"

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/json'
    }

    try:
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            result = response.json()
            voices = result.get('value', [])

            if voices:
                print("=" * 80)
                print(f"Personal Voices: {len(voices)}")
                print("=" * 80)
                print()

                for i, voice in enumerate(voices, 1):
                    print(f"{i}. Voice ID: {voice.get('id')}")
                    print(f"   Speaker Profile ID: {voice.get('speakerProfileId')}")
                    print(f"   Status: {voice.get('status')}")
                    print(f"   Project ID: {voice.get('projectId')}")
                    print()

                # Show speaker profile IDs for use in synthesis
                print("=" * 80)
                print("🔑 Speaker Profile IDs (use these for speech synthesis)")
                print("=" * 80)
                for voice in voices:
                    if voice.get('status') == 'Succeeded' and voice.get('speakerProfileId'):
                        print(f"  {voice.get('speakerProfileId')}")
                print()

    except Exception as e:
        print(f"Note: Could not retrieve personal voices: {e}")


if __name__ == "__main__":
    list_projects()
    print()
    list_personal_voices()
